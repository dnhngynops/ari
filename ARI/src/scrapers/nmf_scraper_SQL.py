import os
import requests
import time
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from dotenv import load_dotenv
from requests.exceptions import RequestException
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.remote.remote_connection import LOGGER
import logging
import sqlite3
from datetime import datetime, timedelta
from fuzzywuzzy import fuzz
import json


LOGGER.setLevel(logging.WARNING)

# Load environment variables
load_dotenv()

# Spotify API configuration
SPOTIFY_CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID')
SPOTIFY_CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET')

# Genius API access token
GENIUS_ACCESS_TOKEN = os.getenv('GENIUS_ACCESS_TOKEN')

# Initialize Spotify client
sp = spotipy.Spotify(auth_manager=SpotifyClientCredentials(client_id=SPOTIFY_CLIENT_ID, client_secret=SPOTIFY_CLIENT_SECRET))

logging.basicConfig(level=logging.DEBUG)

logging.debug(f"SPOTIFY_CLIENT_ID: {'set' if SPOTIFY_CLIENT_ID else 'not set'}")
logging.debug(f"SPOTIFY_CLIENT_SECRET: {'set' if SPOTIFY_CLIENT_SECRET else 'not set'}")
logging.debug(f"GENIUS_ACCESS_TOKEN: {'set' if GENIUS_ACCESS_TOKEN else 'not set'}")

DB_NAME = "/Users/logandowns/Desktop/Kooj Codes/billboard-airtable-integration/ARI.db"

## Linnk to SQL database ##


def create_connection(max_attempts=3, delay=1):
    attempt = 0
    while attempt < max_attempts:
        try:
            conn = sqlite3.connect(DB_NAME, timeout=20)  # Increase timeout
            print(f"SQLite version: {sqlite3.version}")
            return conn
        except sqlite3.Error as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            attempt += 1
            time.sleep(delay)
    print("Failed to create database connection after multiple attempts.")
    return None

def create_tables():
    conn = create_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute('''CREATE TABLE IF NOT EXISTS Creator
                             (id INTEGER PRIMARY KEY AUTOINCREMENT,
                              name TEXT NOT NULL)''')
            cursor.execute('''CREATE TABLE IF NOT EXISTS Role
                             (id INTEGER PRIMARY KEY AUTOINCREMENT,
                              name TEXT NOT NULL UNIQUE)''')
            cursor.execute('''CREATE TABLE IF NOT EXISTS Song
                             (id INTEGER PRIMARY KEY AUTOINCREMENT,
                              title TEXT NOT NULL,
                              isrc TEXT UNIQUE,
                              spotify_id TEXT)''')
            cursor.execute('''CREATE TABLE IF NOT EXISTS Song_Creator
                             (song_id INTEGER,
                              person_id INTEGER,
                              role_id INTEGER,
                              PRIMARY KEY (song_id, person_id, role_id),
                              FOREIGN KEY (song_id) REFERENCES Song(id),
                              FOREIGN KEY (person_id) REFERENCES Creator(id),
                              FOREIGN KEY (role_id) REFERENCES Role(id))''')
            cursor.execute('''CREATE TABLE IF NOT EXISTS Playlist
                             (id INTEGER PRIMARY KEY AUTOINCREMENT,
                              name TEXT NOT NULL,
                              spotify_id TEXT,
                              scrape_date DATE NOT NULL)''')
            cursor.execute('''CREATE TABLE IF NOT EXISTS Playlist_Song
                             (playlist_id INTEGER,
                              song_id INTEGER,
                              song_order INTEGER,
                              PRIMARY KEY (playlist_id, song_id),
                              FOREIGN KEY (playlist_id) REFERENCES Playlist(id),
                              FOREIGN KEY (song_id) REFERENCES Song(id))''')
            
            # Insert roles
            roles = ['Artist', 'Songwriter', 'Producer']
            for role in roles:
                cursor.execute("SELECT id FROM Role WHERE name = ?", (role,))
                if not cursor.fetchone():
                    cursor.execute("INSERT INTO Role (name) VALUES (?)", (role,))

            conn.commit()
            print("Tables created successfully.")
            return True
        except sqlite3.Error as e:
            print(f"Error creating tables: {e}")
        finally:
            conn.close()
    return False

def verify_tables():
    conn = create_connection()
    if conn:
        try:
            cursor = conn.cursor()
            tables = ["Song", "Person", "Role", "Song_Person", "Playlist", "Playlist_Song"]
            for table in tables:
                print(f"Checking for table: {table}")
                cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
                if not cursor.fetchone():
                    print(f"Table {table} does not exist")
                    return False
            print("All tables verified successfully.")
            return True
        except sqlite3.Error as e:
            print(f"Error verifying tables: {e}")
        finally:
            conn.close()
    return False

## Clear the tables in necessary ##

def clear_tables():
    conn = create_connection()
    if conn:
        try:
            cursor = conn.cursor()
            tables = ["Song", "Person", "Role", "Song_Person", "Playlist", "Playlist_Song"]
            for table in tables:
                cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
                if cursor.fetchone():
                    cursor.execute(f"DELETE FROM {table}")
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error clearing tables: {e}")
        finally:
            conn.close()
    return False

## Get the most recent Friday--- not necessary ##
def get_most_recent_friday():
    today = datetime.now().date()
    days_since_friday = (today.weekday() - 4) % 7
    last_friday = today - timedelta(days=days_since_friday)
    return last_friday

## Insert the song into database ##

def insert_song(song, conn):
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Song (title, isrc, spotify_id)
            VALUES (?, ?, ?)
        """, (song['title'], song['isrc'], song.get('spotify_id', '')))
        song_id = cursor.lastrowid

        roles = {
            'artists': 'Artist',
            'writers': 'Songwriter',
            'producers': 'Producer'
        }

        for role_name, role_display_name in roles.items():
            if role_name in song:
                role_id = get_or_create_role(role_display_name, conn)
                for creator_name in song[role_name].split(', '):
                    creator_id = get_or_create_creator(creator_name, conn)
                    cursor.execute("""
                        INSERT INTO Song_Creator (song_id, person_id, role_id)
                        VALUES (?, ?, ?)
                    """, (song_id, creator_id, role_id))

        conn.commit()
        return True, song_id
    except sqlite3.Error as e:
        return False, str(e)

def get_or_create_role(role_name, conn):
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM Role WHERE name = ?", (role_name,))
    result = cursor.fetchone()
    if result:
        return result[0]
    else:
        cursor.execute("INSERT INTO Role (name) VALUES (?)", (role_name,))
        return cursor.lastrowid

def get_or_create_creator(creator_name, conn):
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM Creator WHERE name = ?", (creator_name,))
    result = cursor.fetchone()
    if result:
        return result[0]
    else:
        cursor.execute("INSERT INTO Creator (name) VALUES (?)", (creator_name,))
        return cursor.lastrowid

## Scrape the Credits from Spotify ##

def scrape_spotify_credits(song_title):
    driver = None
    try:
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)

        driver.get("https://open.spotify.com/search")

        search_box = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, 'input[data-testid="search-input"]'))
        )
        search_box.send_keys(song_title)

        top_result = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, 'div[data-testid="top-result-card"]'))
        )
        top_result.click()

        more_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-testid="more-button"]'))
        )
        more_button.click()

        view_credits_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//button//span[text()="View credits"]'))
        )
        view_credits_button.click()

        songwriters = extract_section_text(driver, "Written by")
        producers = extract_section_text(driver, "Produced by")

        return {
            'producers': ', '.join(producers) if producers else 'Information not available',
            'writers': ', '.join(songwriters) if songwriters else 'Information not available'
        }

    except Exception as e:
        print(f"Error scraping Spotify credits for {song_title}: {str(e)}")
        return None

    finally:
        if driver:
            driver.quit()

## Fill the missing credits from Spotify ##

def fill_missing_credits():
    conn = create_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT Song.id, Song.title, Song.isrc, GROUP_CONCAT(Creator.name, ', ') AS artists,
                       (SELECT GROUP_CONCAT(Creator.name, ', ')
                        FROM Song_Creator
                        JOIN Creator ON Song_Creator.person_id = Creator.id
                        JOIN Role ON Song_Creator.role_id = Role.id
                        WHERE Song_Creator.song_id = Song.id AND Role.name = 'Producer') AS producers,
                       (SELECT GROUP_CONCAT(Creator.name, ', ')
                        FROM Song_Creator
                        JOIN Creator ON Song_Creator.person_id = Creator.id
                        JOIN Role ON Song_Creator.role_id = Role.id
                        WHERE Song_Creator.song_id = Song.id AND Role.name = 'Songwriter') AS writers
                FROM Song
                LEFT JOIN Song_Creator ON Song.id = Song_Creator.song_id
                LEFT JOIN Creator ON Song_Creator.person_id = Creator.id
                LEFT JOIN Role ON Song_Creator.role_id = Role.id
                WHERE Role.name = 'Artist'
                GROUP BY Song.id
            """)
            songs = cursor.fetchall()

            for song_id, song_title, isrc, artists, producers, writers in songs:  # Changed spotify_id to isrc
                if not producers or producers == 'Information not available' or not writers or writers == 'Information not available':
                    spotify_credits = get_spotify_credits(isrc, song_title, artists.split(',')[0].strip())  # Changed track_id to isrc

                    if spotify_credits:
                        if not producers or producers == 'Information not available':
                            for producer in spotify_credits['producers'].split(', '):
                                if producer != 'Information not available':
                                    cursor.execute("INSERT OR IGNORE INTO Creator (name) VALUES (?)", (producer,))
                                    cursor.execute("SELECT id FROM Creator WHERE name = ?", (producer,))
                                    person_id = cursor.fetchone()[0]
                                    cursor.execute("SELECT id FROM Role WHERE name = 'Producer'")
                                    role_id = cursor.fetchone()[0]
                                    cursor.execute("INSERT OR IGNORE INTO Song_Creator (song_id, person_id, role_id) VALUES (?, ?, ?)", 
                                                   (song_id, person_id, role_id))
                        
                        if not writers or writers == 'Information not available':
                            for writer in spotify_credits['writers'].split(', '):
                                if writer != 'Information not available':
                                    cursor.execute("INSERT OR IGNORE INTO Creator (name) VALUES (?)", (writer,))
                                    cursor.execute("SELECT id FROM Creator WHERE name = ?", (writer,))
                                    person_id = cursor.fetchone()[0]
                                    cursor.execute("SELECT id FROM Role WHERE name = 'Songwriter'")
                                    role_id = cursor.fetchone()[0]
                                    cursor.execute("INSERT OR IGNORE INTO Song_Creator (song_id, person_id, role_id) VALUES (?, ?, ?)", 
                                                   (song_id, person_id, role_id))

            conn.commit()
            print("\nFinished filling missing credits.")
        except sqlite3.Error as e:
            print(f"Error filling missing credits: {e}")
        finally:
            conn.close()

## Get the playlist tracks ##

def get_playlist_tracks(playlist_id):
    tracks = []
    results = sp.playlist_tracks(playlist_id)
    position = 1
    while results:
        for item in results['items']:
            track = item['track']
            track_info = {
                'id': track['id'],
                'name': track['name'],
                'artists': [artist['name'] for artist in track['artists']],
                'external_ids': track['external_ids'],
                'position': position
            }
            tracks.append(track_info)
            position += 1
        if results['next']:
            results = sp.next(results)
        else:
            break
    return tracks[:100]  # Keep the limit of 100 tracks

## Split Artist ##

def split_artist(artist):
    if 'Featuring' in artist:
        main_artist, featured_artist = artist.split('Featuring', 1)
        return main_artist.strip(), f"Featuring {featured_artist.strip()}"
    return artist, ""

## Get the credits from Genius ##
def get_genius_credits(song_title, artist, max_retries=3):
    query = f"{song_title} {artist}"
    url = f"https://api.genius.com/search?q={query}"
    headers = {"Authorization": f"Bearer {GENIUS_ACCESS_TOKEN}"}
    
    for attempt in range(max_retries):
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            if data['response']['hits']:
                genius_song = data['response']['hits'][0]['result']
                song_id = genius_song['id']
                song_details_response = requests.get(f"https://api.genius.com/songs/{song_id}", headers=headers, timeout=10)
                song_details_response.raise_for_status()
                song_details = song_details_response.json()['response']['song']
                
                producers = song_details.get('producer_artists', [])
                producer_names = [p['name'] for p in producers]
                
                writers = song_details.get('writer_artists', [])
                writer_names = [w['name'] for w in writers]
                
                custom_performances = song_details.get('custom_performances', [])
                for performance in custom_performances:
                    if 'writer' in performance['label'].lower():
                        writer_names.extend([a['name'] for a in performance['artists']])
                
                return {
                    'producers': ', '.join(set(producer_names)) if producer_names else 'Information not available',
                    'writers': ', '.join(set(writer_names)) if writer_names else 'Information not available'
                }
            else:
                return None
        except RequestException as e:
            print(f"Attempt {attempt + 1} failed for {song_title}: {str(e)}")
            if attempt == max_retries - 1:
                return None
            else:
                time.sleep(2 ** attempt)  # Exponential backoff

def extract_section_text(driver, section_title):
    section = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, f'//p[text()="{section_title}"]/..'))
    )
    names = [elem.text for elem in section.find_elements(By.XPATH, './/a | .//span')]
    return names

def get_spotify_credits(isrc, song_title, artist):  # Changed track_id to isrc
    driver = None
    try:
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)

        driver.get("https://open.spotify.com/search")

        search_box = WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, 'input[data-testid="search-input"]'))
        )
        search_box.send_keys(song_title)

        top_result = WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, 'div[data-testid="top-result-card"]'))
        )
        top_result.click()

        more_button = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-testid="more-button"]'))
        )
        more_button.click()

        view_credits_button = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.XPATH, '//button//span[text()="View credits"]'))
        )
        view_credits_button.click()

        def extract_section_text(section_title):
            section = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, f'//p[text()="{section_title}"]/..'))
            )
            names = [elem.text for elem in section.find_elements(By.XPATH, './/a | .//span')]
            return names

        songwriters = extract_section_text("Written by")
        producers = extract_section_text("Produced by")

        return {
            'producers': ', '.join(producers) if producers else 'Information not available',
            'writers': ', '.join(songwriters) if songwriters else 'Information not available'
        }

    except Exception as e:
        print(f"Error scraping Spotify credits for {song_title}: {str(e)}")
        return None

    finally:
        if driver:
            driver.quit()

def enrich_song_data(song, retry_count=3, delay=1):
    main_artist = song['artists'].split(',')[0].strip()
    
    for attempt in range(retry_count):
        try:
            # Try Genius API
            genius_credits = get_genius_credits(song['title'], main_artist)
            
            if genius_credits and genius_credits.get('writers') != 'Information not available' and genius_credits.get('producers') != 'Information not available':
                logging.info(f"Successfully retrieved credits from Genius for {song['title']}")
                return {
                    'title': song['title'],
                    'artists': song['artists'],
                    'writers': genius_credits.get('writers', 'Information not available'),
                    'producers': genius_credits.get('producers', 'Information not available'),
                    'isrc': song['isrc'],
                    'spotify_id': song.get('spotify_id', '')
                }
            
            # If Genius failed, try Spotify
            logging.info(f"Genius failed for {song['title']}, trying Spotify")
            spotify_credits = get_spotify_credits(song['isrc'], song['title'], main_artist)  # Changed spotify_id to isrc
            
            if spotify_credits and spotify_credits.get('writers') != 'Failed to retrieve from Spotify' and spotify_credits.get('producers') != 'Failed to retrieve from Spotify':
                logging.info(f"Successfully retrieved credits from Spotify for {song['title']}")
                return {
                    'title': song['title'],
                    'artists': song['artists'],
                    'writers': spotify_credits.get('writers', 'Information not available'),
                    'producers': spotify_credits.get('producers', 'Information not available'),
                    'isrc': song['isrc'],
                    'spotify_id': song.get('spotify_id', '')
                }
            
            # If both failed, log the failure and retry
            logging.warning(f"Failed to retrieve credits for {song['title']} (Attempt {attempt + 1}/{retry_count})")
            time.sleep(delay)  # Wait before retrying
        
        except Exception as e:
            logging.error(f"Error retrieving credits for {song['title']}: {str(e)}")
            time.sleep(delay)  # Wait before retrying
    
    # If all attempts failed, return with 'Failed to retrieve' message
    logging.error(f"All attempts to retrieve credits failed for {song['title']}")
    return {
        'title': song['title'],
        'artists': song['artists'],
        'writers': 'Failed to retrieve',
        'producers': 'Failed to retrieve',
        'isrc': song['isrc'],
        'spotify_id': song.get('spotify_id', '')
    }

## Linking songs to playlists ##

def insert_playlist(name, spotify_id, scrape_date):
    conn = create_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO Playlists (name, spotify_id, scrape_date) VALUES (?, ?, ?)",
                           (name, spotify_id, scrape_date))
            playlist_id = cursor.lastrowid
            conn.commit()
            return playlist_id
        except sqlite3.Error as e:
            print(f"Error inserting playlist: {e}")
        finally:
            conn.close()
    return None

def associate_song_with_playlist(song_id, playlist_id, position, conn):
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO Playlist_Song (playlist_id, song_id, song_order)
            VALUES (?, ?, ?)
        """, (playlist_id, song_id, position))
        conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"Error associating song with playlist: {e}")
        return False

def insert_playlist_song(playlist_id, song_id, song_order, conn):
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Playlist_Song (playlist_id, song_id, song_order)
            VALUES (?, ?, ?)
        """, (playlist_id, song_id, song_order))
        conn.commit()
    except sqlite3.Error as e:
        print(f"Error inserting playlist-song relationship: {e}")
        conn.rollback()

# Set logging level to reduce debug output
logging.getLogger('urllib3').setLevel(logging.WARNING)
logging.getLogger('spotipy').setLevel(logging.WARNING)

def get_playlist_url():
    while True:
        playlist_url = input("Enter the Spotify playlist URL you want to scrape: ")
        if "https://open.spotify.com/playlist/" in playlist_url:
            return playlist_url
        else:
            print("Invalid playlist URL. Please enter a valid Spotify playlist URL.")

def main():
    print("Starting Spotify Playlist script...")
    
    print(f"SPOTIFY_CLIENT_ID: {os.getenv('SPOTIFY_CLIENT_ID')}")
    print(f"SPOTIFY_CLIENT_SECRET: {os.getenv('SPOTIFY_CLIENT_SECRET')}")
    
    conn = create_connection()
    if not conn:
        print("Failed to create database connection. Exiting.")
        return

    if not create_tables():
        print("Failed to create necessary tables. Exiting.")
        return

    playlist_url = get_playlist_url()
    playlist_id = playlist_url.split("/")[-1]
    
    tracks = get_playlist_tracks(playlist_id)
    total_tracks = len(tracks)
    print(f"Found {total_tracks} tracks in the provided playlist.")
    
    # Add this debug print
    print("First track structure:")
    print(json.dumps(tracks[0], indent=2))

    successful_inserts = 0
    failed_inserts = 0
    errors = {}

    playlist_name = sp.playlist(playlist_id)['name']
    last_friday = get_most_recent_friday()
    playlist_db_id = insert_or_get_playlist(playlist_name, playlist_id, last_friday, conn)
    if not playlist_db_id:
        print(f"Failed to insert or get playlist with ID: {playlist_id}. Skipping.")
        return

    print(f"Processing songs for playlist: {playlist_name}")
    for index, track in enumerate(tracks, start=1):
        song = {
            'title': track['name'],
            'artists': ', '.join(track['artists']),
            'isrc': track['external_ids'].get('isrc', ''),
            'spotify_id': track['id'],
            'position': track['position']
        }
        
        existing_song_id = check_song_exists(song['isrc'], conn)
        if existing_song_id:
            associate_song_with_playlist(existing_song_id, playlist_db_id, song['position'], conn)
            successful_inserts += 1
        else:
            enriched_song = enrich_song_data(song)
            success, result = insert_song(enriched_song, conn)
            if success:
                song_id = result
                associate_song_with_playlist(song_id, playlist_db_id, song['position'], conn)
                successful_inserts += 1
            else:
                failed_inserts += 1
                errors[song['title']] = result
        
        if index % 20 == 0 or index == total_tracks:
            print(f"Processed {index}/{total_tracks} songs. Success: {successful_inserts}, Failed: {failed_inserts}")

    print(f"\nPlaylist '{playlist_name}' processing completed.")
    print(f"Total tracks processed: {total_tracks}")
    print(f"Successfully inserted or associated: {successful_inserts} songs")
    print(f"Failed to insert or associate: {failed_inserts} songs")
    
    if errors:
        print("\nErrors encountered:")
        for title, error in list(errors.items())[:5]:
            print(f"- {title}: {error}")
        if len(errors) > 5:
            print(f"...and {len(errors) - 5} more errors.")
        print("\nMost common error:", max(set(errors.values()), key=list(errors.values()).count))
    else:
        print("\nNo errors encountered during processing of this playlist.")

    print("\nFilling missing credits for all playlists...")
    fill_missing_credits()

    conn.close()
    print("\nScript completed for all playlists.")

def check_song_exists(isrc, conn):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM Song WHERE isrc = ?", (isrc,))
        result = cursor.fetchone()
        return result[0] if result else None
    except sqlite3.Error as e:
        print(f"Error checking if song exists: {e}")
        return None
    
# Update the insert_or_get_playlist function
def insert_or_get_playlist(name, spotify_id, scrape_date, conn, max_retries=3, retry_delay=1):
    for attempt in range(max_retries):
        try:
            cursor = conn.cursor()
            
            if "New Music Friday" in name:
                last_friday = get_most_recent_friday()
                cursor.execute("""
                    SELECT id FROM Playlist 
                    WHERE name LIKE 'New Music Friday%' 
                    AND scrape_date = ?
                """, (last_friday,))
                existing_playlist = cursor.fetchone()
                
                if existing_playlist:
                    return existing_playlist[0]
                else:
                    new_name = f"New Music Friday - {last_friday}"
                    cursor.execute("""
                        INSERT INTO Playlist (name, spotify_id, scrape_date) 
                        VALUES (?, ?, ?)
                    """, (new_name, spotify_id, last_friday))
                    playlist_id = cursor.lastrowid
                    conn.commit()
                    return playlist_id
            else:
                # Handle non-New Music Friday playlists as before
                cursor.execute("SELECT id FROM Playlist WHERE spotify_id = ?", (spotify_id,))
                existing_playlist = cursor.fetchone()
                if existing_playlist:
                    return existing_playlist[0]
                else:
                    cursor.execute("""
                        INSERT INTO Playlist (name, spotify_id, scrape_date) 
                        VALUES (?, ?, ?)
                    """, (name, spotify_id, scrape_date))
                    playlist_id = cursor.lastrowid
                    conn.commit()
                    return playlist_id
        except sqlite3.Error as e:
            if attempt < max_retries - 1 and "database is locked" in str(e):
                print(f"Database is locked. Retrying in {retry_delay} second(s)...")
                time.sleep(retry_delay)
            else:
                print(f"Error inserting or getting playlist: {e}")
                break
    return None

def get_song_position(song_id, conn):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM Song WHERE id = ?", (song_id,))
        result = cursor.fetchone()
        return result[0] if result else None
    except sqlite3.Error as e:
        print(f"Error getting song position: {e}")
        return None

if __name__ == "__main__":
    main()

