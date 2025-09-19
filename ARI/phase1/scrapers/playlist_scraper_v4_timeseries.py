#!/usr/bin/env python3
"""
Spotify Playlist Scraper V4 - Time-Series Support
Tracks playlist changes over time with snapshot-based approach
"""

import os
import sys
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
import argparse
from typing import List, Dict, Optional, Tuple
import re
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

# Import vision credit extractor
from scrapers.spotify_credit_extractor_vision import get_spotify_credits_vision

# Import our proven ChromeDriverManager
from core.utils.chrome_driver_manager import ChromeDriverManager

# Import our improved credit aggregator
from phase2.extractors.fixed_production_credit_aggregator import get_production_credits

# Import artist normalization system
from phase1.scrapers.normalize_artist_data import ArtistDataNormalizer

# Import centralized database configuration
from core.config.database_config import DATABASE_PATH

LOGGER.setLevel(logging.WARNING)

# Load environment variables
load_dotenv()

# API configuration
SPOTIFY_CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID')
SPOTIFY_CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET')
GENIUS_ACCESS_TOKEN = os.getenv('GENIUS_ACCESS_TOKEN')

# Initialize Spotify client
sp = spotipy.Spotify(auth_manager=SpotifyClientCredentials(
    client_id=SPOTIFY_CLIENT_ID, 
    client_secret=SPOTIFY_CLIENT_SECRET
))

# Database configuration
DB_NAME = DATABASE_PATH

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TimeSeriesDatabaseManager:
    """Handle all database operations with time-series support"""
    
    def __init__(self, db_name: str = DB_NAME):
        self.db_name = db_name
    
    def create_connection(self, max_attempts=3, delay=1):
        """Create database connection with retry logic"""
        attempt = 0
        while attempt < max_attempts:
            try:
                conn = sqlite3.connect(self.db_name, timeout=20)
                conn.execute("PRAGMA foreign_keys = ON")
                return conn
            except sqlite3.Error as e:
                logger.error(f"Database connection attempt {attempt + 1} failed: {e}")
                attempt += 1
                time.sleep(delay)
        logger.error("Failed to create database connection after multiple attempts.")
        return None
    
    def create_scrape_session(self, session_name: str, notes: str = None, conn=None) -> int:
        """Create a new scrape session and return its ID"""
        should_close = conn is None
        if conn is None:
            conn = self.create_connection()
            if not conn:
                raise Exception("Failed to create database connection")
        
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO scrape_sessions (
                    session_name, scrape_date, scrape_timestamp, notes
                ) VALUES (?, ?, ?, ?)
            """, (session_name, datetime.now().date(), datetime.now(), notes))
            
            session_id = cursor.lastrowid
            conn.commit()
            logger.info(f"✅ Created scrape session: {session_name} (ID: {session_id})")
            return session_id
            
        except sqlite3.Error as e:
            logger.error(f"Error creating scrape session: {e}")
            conn.rollback()
            raise e
        finally:
            if should_close:
                conn.close()
    
    def update_scrape_session_stats(self, session_id: int, total_playlists: int, total_songs: int, conn=None):
        """Update scrape session with final statistics"""
        should_close = conn is None
        if conn is None:
            conn = self.create_connection()
            if not conn:
                return False
        
        try:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE scrape_sessions 
                SET total_playlists = ?, total_songs = ?
                WHERE id = ?
            """, (total_playlists, total_songs, session_id))
            conn.commit()
            return True
        except sqlite3.Error as e:
            logger.error(f"Error updating scrape session stats: {e}")
            return False
        finally:
            if should_close:
                conn.close()
    
    def get_or_create_songwriter(self, name: str, conn) -> int:
        """Get existing songwriter or create new one"""
        cursor = conn.cursor()
        
        # Normalize name for matching
        normalized_name = name.lower().strip()
        
        # Check if songwriter exists
        cursor.execute("SELECT id FROM songwriters WHERE normalized_name = ?", (normalized_name,))
        result = cursor.fetchone()
        
        if result:
            return result[0]
        else:
            # Create new songwriter
            cursor.execute("""
                INSERT INTO songwriters (name, normalized_name) 
                VALUES (?, ?)
            """, (name, normalized_name))
            return cursor.lastrowid
    
    def insert_song_metadata_only(self, song_data: Dict, conn) -> Tuple[bool, int]:
        """Insert song metadata without credits (fast)"""
        try:
            cursor = conn.cursor()
            
            # Check if song already exists by Spotify ID
            cursor.execute("SELECT id FROM songs WHERE spotify_id = ?", (song_data['spotify_id'],))
            existing_song = cursor.fetchone()
            
            if existing_song:
                logger.debug(f"Song '{song_data['title']}' already exists in database")
                return True, existing_song[0]
            
            # Insert song without credits
            cursor.execute("""
                INSERT INTO songs (
                    spotify_id, title, artist_name, duration_ms, 
                    popularity, explicit, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                song_data['spotify_id'],
                song_data['title'],
                song_data['artist_name'],
                song_data.get('duration_ms'),
                song_data.get('popularity'),
                song_data.get('explicit', False),
                datetime.now()
            ))
            
            song_id = cursor.lastrowid
            conn.commit()
            logger.debug(f"Successfully inserted song metadata: {song_data['title']}")
            return True, song_id
            
        except sqlite3.Error as e:
            logger.error(f"Error inserting song metadata '{song_data['title']}': {e}")
            conn.rollback()
            return False, str(e)
    
    def add_song_credits(self, song_id: int, credits: Dict, conn) -> bool:
        """Add credits to existing song"""
        try:
            cursor = conn.cursor()
            
            # Insert writers
            if 'writers' in credits and credits['writers'] != 'Information not available':
                writers = [w.strip() for w in credits['writers'].split(',') if w.strip()]
                for writer in writers:
                    songwriter_id = self.get_or_create_songwriter(writer, conn)
                    cursor.execute("""
                        INSERT OR IGNORE INTO song_credits 
                        (song_id, songwriter_id, credit_type, source, created_at)
                        VALUES (?, ?, ?, ?, ?)
                    """, (song_id, songwriter_id, 'writer', credits.get('source', 'genius'), datetime.now()))
            
            # Insert producers  
            if 'producers' in credits and credits['producers'] != 'Information not available':
                producers = [p.strip() for p in credits['producers'].split(',') if p.strip()]
                for producer in producers:
                    songwriter_id = self.get_or_create_songwriter(producer, conn)
                    cursor.execute("""
                        INSERT OR IGNORE INTO song_credits 
                        (song_id, songwriter_id, credit_type, source, created_at)
                        VALUES (?, ?, ?, ?, ?)
                    """, (song_id, songwriter_id, 'producer', credits.get('source', 'genius'), datetime.now()))
            
            conn.commit()
            return True
            
        except sqlite3.Error as e:
            logger.error(f"Error adding credits for song_id {song_id}: {e}")
            conn.rollback()
            return False
    
    def get_or_create_playlist(self, playlist_info: Dict, conn) -> int:
        """Get existing playlist or create new one (base playlist record)"""
        cursor = conn.cursor()
        
        # Check if playlist exists
        cursor.execute("SELECT id FROM playlists WHERE spotify_id = ?", (playlist_info['spotify_id'],))
        result = cursor.fetchone()
        
        if result:
            return result[0]
        else:
            # Create new playlist
            cursor.execute("""
                INSERT INTO playlists (
                    spotify_id, name, description, owner_id, owner_name,
                    follower_count, track_count, public, collaborative,
                    spotify_url, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                playlist_info['spotify_id'],
                playlist_info['name'],
                playlist_info.get('description'),
                playlist_info.get('owner_id'),
                playlist_info.get('owner_name'),
                playlist_info.get('follower_count'),
                playlist_info.get('track_count'),
                playlist_info.get('public', True),
                playlist_info.get('collaborative', False),
                playlist_info.get('spotify_url'),
                datetime.now()
            ))
            return cursor.lastrowid
    
    def create_playlist_snapshot(self, playlist_id: int, session_id: int, playlist_info: Dict, conn) -> int:
        """Create a snapshot of the playlist for this scrape session"""
        cursor = conn.cursor()
        
        # Check if snapshot already exists for this session
        cursor.execute("""
            SELECT id FROM playlist_snapshots 
            WHERE playlist_id = ? AND scrape_session_id = ?
        """, (playlist_id, session_id))
        
        existing = cursor.fetchone()
        if existing:
            logger.debug(f"Snapshot already exists for playlist {playlist_id} in session {session_id}")
            return existing[0]
        
        # Create new snapshot
        cursor.execute("""
            INSERT INTO playlist_snapshots (
                playlist_id, scrape_session_id, snapshot_date,
                name, description, follower_count, track_count,
                owner_id, owner_name, public, collaborative
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            playlist_id,
            session_id,
            datetime.now().date(),
            playlist_info['name'],
            playlist_info.get('description'),
            playlist_info.get('follower_count'),
            playlist_info.get('track_count'),
            playlist_info.get('owner_id'),
            playlist_info.get('owner_name'),
            playlist_info.get('public', True),
            playlist_info.get('collaborative', False)
        ))
        
        snapshot_id = cursor.lastrowid
        logger.debug(f"Created playlist snapshot {snapshot_id} for playlist {playlist_id}")
        return snapshot_id
    
    def associate_song_with_snapshot(self, snapshot_id: int, song_id: int, position: int, conn) -> bool:
        """Link song to playlist snapshot with position"""
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO playlist_songs_history 
                (playlist_snapshot_id, song_id, position, scrape_date, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (snapshot_id, song_id, position, datetime.now().date(), datetime.now()))
            conn.commit()
            return True
        except sqlite3.Error as e:
            logger.error(f"Error associating song with snapshot: {e}")
            return False
    
    def get_songs_without_credits(self, conn) -> List[Tuple[int, str, str]]:
        """Get all songs that don't have any credits yet"""
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.id, s.title, s.artist_name 
            FROM songs s 
            LEFT JOIN song_credits sc ON s.id = sc.song_id 
            WHERE sc.song_id IS NULL
            ORDER BY s.created_at DESC
        """)
        return cursor.fetchall()

# Import the credit searchers from the previous version
class GeniusSearcher:
    """Enhanced Genius API search with smart matching"""
    
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.base_url = "https://api.genius.com"
    
    def clean_title_for_search(self, title: str) -> str:
        """Clean title for better search results"""
        suffixes_to_remove = [
            r'\s*-\s*Remastered.*$',
            r'\s*\(Remastered.*?\)',
            r'\s*-\s*.*?Remaster.*$',
            r'\s*-\s*.*?Version.*$',
            r'\s*\(.*?Version.*?\)',
            r'\s*-\s*From\s+".*?".*$',
            r'\s*\(From\s+".*?".*?\)',
            r'\s*-\s*featured\s+in.*$',
            r'\s*\(featured\s+in.*?\)',
            r'\s*-\s*From\s+the.*$',
            r'\s*\(From\s+the.*?\)',
            r'\s*-\s*.*?Radio.*$',
            r'\s*\(.*?Radio.*?\)',
            r'\s*-\s*.*?Mix.*$',
            r'\s*\(.*?Mix.*?\)'
        ]
        
        cleaned = title
        for pattern in suffixes_to_remove:
            cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE)
        
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        return cleaned
    
    def generate_search_queries(self, title: str, artist: str) -> List[str]:
        """Generate multiple search query variations"""
        clean_title = self.clean_title_for_search(title)
        queries = []
        
        main_artist = artist.split(",")[0].split("&")[0].strip()
        
        queries.append(f"{clean_title} {main_artist}")
        queries.append(clean_title)
        queries.append(f"{clean_title} {artist}")
        
        if " feat." in clean_title.lower() or " ft." in clean_title.lower():
            no_feat_title = re.sub(r'\s+\(?(feat\.|ft\.)\s+[^)]*\)?', '', clean_title, flags=re.IGNORECASE).strip()
            queries.append(f"{no_feat_title} {main_artist}")
            
            collab_version = re.sub(r'\s+(feat\.|ft\.)\s+', ' (feat. ', clean_title, flags=re.IGNORECASE)
            if not collab_version.endswith(')'):
                collab_version += ')'
            queries.append(f"{collab_version} {main_artist}")
        
        simplified_title = re.sub(r'[^\w\s]', '', clean_title).strip()
        if simplified_title != clean_title:
            queries.append(f"{simplified_title} {main_artist}")
        
        seen = set()
        unique_queries = []
        for query in queries:
            if query not in seen:
                seen.add(query)
                unique_queries.append(query)
        
        return unique_queries
    
    def _is_good_match(self, genius_title: str, genius_artist: str, original_title: str, original_artist: str) -> bool:
        """Check if Genius result is a good match"""
        genius_title_norm = self.clean_title_for_search(genius_title).lower()
        original_title_norm = self.clean_title_for_search(original_title).lower()
        genius_artist_norm = genius_artist.lower()
        
        main_artist = original_artist.split(",")[0].split("&")[0].strip().lower()
        
        genius_title_no_feat = re.sub(r'\s*\(?(feat\.|ft\.)\s+[^)]*\)?', '', genius_title_norm, flags=re.IGNORECASE).strip()
        original_title_no_feat = re.sub(r'\s*\(?(feat\.|ft\.)\s+[^)]*\)?', '', original_title_norm, flags=re.IGNORECASE).strip()
        
        title_similarity = fuzz.ratio(genius_title_norm, original_title_norm)
        title_similarity_no_feat = fuzz.ratio(genius_title_no_feat, original_title_no_feat)
        
        best_title_similarity = max(title_similarity, title_similarity_no_feat)
        
        artist_match = (
            main_artist in genius_artist_norm or 
            genius_artist_norm in main_artist or
            fuzz.ratio(genius_artist_norm, main_artist) >= 70
        )
        
        title_threshold = 70
        match_result = best_title_similarity >= title_threshold and artist_match
        
        return match_result
    
    def search_song(self, title: str, artist: str, max_retries: int = 3) -> Optional[Dict]:
        """Search for song on Genius with multiple query attempts"""
        queries = self.generate_search_queries(title, artist)
        
        for i, query in enumerate(queries):
            for attempt in range(max_retries):
                try:
                    url = f"{self.base_url}/search?q={query}"
                    headers = {"Authorization": f"Bearer {self.access_token}"}
                    
                    response = requests.get(url, headers=headers, timeout=10)
                    response.raise_for_status()
                    data = response.json()
                    
                    if data['response']['hits']:
                        for j, hit in enumerate(data['response']['hits'][:5]):
                            genius_song = hit['result']
                            genius_title = genius_song['title']
                            genius_artist = genius_song['primary_artist']['name']
                            
                            if self._is_good_match(genius_title, genius_artist, title, artist):
                                return self.get_song_details(genius_song['id'])
                    
                    break
                    
                except RequestException as e:
                    if attempt == max_retries - 1:
                        logger.error(f"All attempts failed for query: {query}")
                    else:
                        time.sleep(2 ** attempt)
        
        return None
    
    def get_song_details(self, song_id: int) -> Optional[Dict]:
        """Get detailed song information from Genius"""
        try:
            url = f"{self.base_url}/songs/{song_id}"
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            song_details = response.json()['response']['song']
            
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
                'writers': ', '.join(set(writer_names)) if writer_names else 'Information not available',
                'source': 'genius'
            }
            
        except Exception as e:
            logger.error(f"Error getting song details for ID {song_id}: {e}")
            return None

class SpotifySearcher:
    """🎯 IMPROVED Search and scrape song credits from Spotify using ChromeDriverManager"""
    
    def __init__(self):
        self.chrome_manager = ChromeDriverManager(use_project_profile=True)
        self.driver = None
    
    def get_driver(self):
        """Get or create the driver instance using ChromeDriverManager"""
        if self.driver is None:
            self.driver = self.chrome_manager.get_driver()
        return self.driver
    
    def search_song_credits(self, title: str, artist: str) -> Optional[Dict]:
        """Search for song credits on Spotify using the persistent browser session"""
        logger.info(f"🔍 Searching Spotify credits for: {title} by {artist}")
        
        driver = self.get_driver()
        if not driver:
            logger.error("❌ No browser driver available")
            return None
        
        try:
            # Search for the song
            search_query = f"{title} {artist}".replace(" ", "%20")
            search_url = f"https://open.spotify.com/search/{search_query}"
            
            logger.debug(f"🔍 Searching: {search_url}")
            driver.get(search_url)
            time.sleep(2)  # Reduced wait time since we're reusing session
            
            # Look for first track result
            track_link = None
            track_selectors = [
                "a[data-testid='internal-track-link']",
                "a[href*='/track/']",
                "[data-testid='tracklist-row'] a",
                ".track-row a[href*='/track/']",
                "div[data-testid='track-container'] a",
            ]
            
            for selector in track_selectors:
                try:
                    elements = WebDriverWait(driver, 5).until(
                        EC.presence_of_all_elements_located((By.CSS_SELECTOR, selector))
                    )
                    if elements:
                        track_link = elements[0].get_attribute('href')
                        logger.debug(f"✅ Found track with selector: {selector}")
                        break
                except TimeoutException:
                    continue
            
            if not track_link:
                logger.warning("❌ No track found in search results")
                return None
            
            # Navigate to track page
            logger.debug(f"🎵 Opening track: {track_link}")
            driver.get(track_link)
            time.sleep(2)
            
            # Look for "Show credits" button - handle dropdown menu properly
            try:
                # Step 1: Find and click the 3-dot menu button
                logger.debug("🔍 Looking for 3-dot menu button...")
                more_button = None
                
                # Try the most common selectors first
                more_selectors = [
                    "button[data-testid='more-button']",
                    "button[aria-label='More']",
                    "button[aria-label*='More']",
                ]
                
                for selector in more_selectors:
                    try:
                        more_button = WebDriverWait(driver, 3).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                        )
                        logger.debug(f"✅ Found more button: {selector}")
                        break
                    except TimeoutException:
                        logger.debug(f"❌ More button not found: {selector}")
                        continue
                
                if more_button:
                    # Click the more button
                    logger.debug("🔍 Clicking more button...")
                    driver.execute_script("arguments[0].click();", more_button)
                    time.sleep(1)
                    
                    # Step 2: Wait for dropdown and find credits option
                    logger.debug("🔍 Looking for credits option in dropdown...")
                    
                    # Wait for dropdown menu to appear
                    try:
                        dropdown_menu = WebDriverWait(driver, 3).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, "[role='menu'], [data-testid='context-menu'], .contextmenu"))
                        )
                        logger.debug("✅ Dropdown menu appeared")
                    except TimeoutException:
                        logger.debug("❌ Dropdown menu didn't appear")
                        dropdown_menu = None
                    
                    # Look for credits option - try multiple approaches
                    credits_clicked = False
                    
                    # Approach 1: Look for exact text
                    credits_options = [
                        "View credits",
                        "Show credits",
                        "Credits", 
                        "Song credits",
                    ]
                    
                    for credits_text in credits_options:
                        try:
                            credits_element = WebDriverWait(driver, 2).until(
                                EC.element_to_be_clickable((By.XPATH, f"//*[contains(text(), '{credits_text}')]"))
                            )
                            logger.debug(f"✅ Found credits option: '{credits_text}'")
                            driver.execute_script("arguments[0].click();", credits_element)
                            logger.debug(f"✅ Clicked credits option: '{credits_text}'")
                            credits_clicked = True
                            break
                        except TimeoutException:
                            logger.debug(f"❌ Credits option not found: '{credits_text}'")
                            continue
                    
                    # Approach 2: If text search failed, try CSS selectors
                    if not credits_clicked:
                        css_selectors = [
                            "[data-testid*='credits']",
                            "[aria-label*='credits']",
                            "li:contains('Credits')",
                            "div:contains('Credits')"
                        ]
                        
                        for selector in css_selectors:
                            try:
                                credits_element = WebDriverWait(driver, 2).until(
                                    EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                                )
                                logger.debug(f"✅ Found credits with CSS: {selector}")
                                driver.execute_script("arguments[0].click();", credits_element)
                                logger.debug(f"✅ Clicked credits with CSS: {selector}")
                                credits_clicked = True
                                break
                            except TimeoutException:
                                continue
                    
                    # Approach 3: Debug what's actually in the dropdown
                    if not credits_clicked:
                        logger.debug("❌ Credits option not found, debugging dropdown content...")
                        try:
                            # Get all clickable elements in the dropdown area
                            clickable_elements = driver.find_elements(By.CSS_SELECTOR, "[role='menu'] *, [data-testid='context-menu'] *, .contextmenu *")
                            logger.debug(f"Found {len(clickable_elements)} elements in dropdown area")
                            
                            for i, elem in enumerate(clickable_elements[:10]):  # Check first 10
                                try:
                                    text = elem.text.strip()
                                    if text and 'credit' in text.lower():
                                        logger.debug(f"Found potential credits element {i}: '{text}'")
                                        driver.execute_script("arguments[0].click();", elem)
                                        logger.debug(f"✅ Clicked potential credits element: '{text}'")
                                        credits_clicked = True
                                        break
                                except Exception as e:
                                    continue
                        except Exception as e:
                            logger.debug(f"Dropdown debugging failed: {e}")
                    
                    if credits_clicked:
                        logger.debug("✅ Credits page should be loading...")
                        time.sleep(3)  # Wait for credits page to load
                    else:
                        logger.debug("❌ Could not find or click credits option")
                        
                else:
                    logger.debug("❌ Could not find more button")
                    
            except Exception as e:
                logger.debug(f"❌ Error with dropdown interaction: {e}")
            
            # Wait a bit more for any page changes
            time.sleep(2)
            
            # Extract credits
            def extract_credits(section_name):
                """Extract credits with multiple approaches"""
                logger.debug(f"🔍 Looking for {section_name} credits...")
                
                # Try multiple patterns for credit extraction
                patterns = [
                    # Standard Spotify credit patterns
                    f"//dt[contains(text(), '{section_name}')]/following-sibling::dd//text()",
                    f"//div[contains(text(), '{section_name}')]/following-sibling::div//text()",
                    f"//span[contains(text(), '{section_name}')]/parent::*/following-sibling::*//text()",
                    f"//h3[contains(text(), '{section_name}')]/following-sibling::*//text()",
                    f"//p[contains(text(), '{section_name}')]/following-sibling::*//text()",
                    
                    # Alternative patterns
                    f"//*[contains(text(), '{section_name}')]/following::*//a//text()",
                    f"//*[contains(text(), '{section_name}')]/following::*//span//text()",
                    f"//*[contains(text(), '{section_name}')]/parent::*/following-sibling::*//text()",
                    
                    # Generic credit patterns
                    "//div[@data-testid='credit-item']//text()",
                    "//div[contains(@class, 'credit')]//text()",
                    "//*[contains(@class, 'writer')]//text()",
                    "//*[contains(@class, 'producer')]//text()",
                ]
                
                for pattern in patterns:
                    try:
                        elements = driver.find_elements(By.XPATH, pattern)
                        credits = []
                        
                        for elem in elements:
                            text = elem.text.strip() if hasattr(elem, 'text') else str(elem).strip()
                            if text and len(text) > 1 and text.lower() not in ['show all', 'more', 'credits', section_name.lower()]:
                                credits.append(text)
                        
                        if credits:
                            logger.debug(f"✅ Found {section_name} with pattern {pattern}: {credits}")
                            return credits
                            
                    except Exception as e:
                        logger.debug(f"Pattern failed: {pattern} - {e}")
                        continue
                
                # Debug: Let's see what's actually on the page
                try:
                    page_text = driver.find_element(By.TAG_NAME, "body").text
                    if section_name.lower() in page_text.lower():
                        logger.debug(f"🔍 Found '{section_name}' in page text, but couldn't extract properly")
                        logger.debug(f"Page snippet: {page_text[:500]}...")
                    else:
                        logger.debug(f"❌ '{section_name}' not found in page text at all")
                except Exception as e:
                    logger.debug(f"Could not get page text for debugging: {e}")
                
                return []
            
            # Try to extract writers and producers
            writers = extract_credits("Written by")
            if not writers:
                writers = extract_credits("Writer")
                if not writers:
                    writers = extract_credits("Songwriter")
            
            producers = extract_credits("Produced by")
            if not producers:
                producers = extract_credits("Producer")
                if not producers:
                    producers = extract_credits("Produced")
            
            # Return results
            if writers or producers:
                result = {
                    'writers': ', '.join(writers) if writers else 'Information not available',
                    'producers': ', '.join(producers) if producers else 'Information not available',
                    'source': 'spotify'
                }
                logger.info(f"✅ Found Spotify credits: {len(writers)} writers, {len(producers)} producers")
                return result
            else:
                logger.warning("❌ No credits found on Spotify page")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error scraping Spotify: {str(e)}")
            return None
    
    def close(self):
        """Close the browser driver using ChromeDriverManager"""
        try:
            if self.chrome_manager:
                self.chrome_manager.close()
                logger.info("✅ Chrome driver closed via ChromeDriverManager")
        except Exception as e:
            logger.error(f"Error closing driver: {e}")
    
    def __del__(self):
        """Ensure driver is closed when object is destroyed"""
        self.close()

class TimeSeriesPlaylistScraper:
    """Time-series playlist scraper with snapshot support"""
    
    def __init__(self):
        self.db_manager = TimeSeriesDatabaseManager()
        # Note: Credit extraction now handled by improved aggregator
    
    def get_playlist_info(self, playlist_id: str) -> Optional[Dict]:
        """Get playlist metadata from Spotify"""
        try:
            playlist = sp.playlist(playlist_id)
            return {
                'spotify_id': playlist['id'],
                'name': playlist['name'],
                'description': playlist['description'],
                'owner_id': playlist['owner']['id'],
                'owner_name': playlist['owner']['display_name'],
                'follower_count': playlist['followers']['total'],
                'track_count': playlist['tracks']['total'],
                'public': playlist['public'],
                'collaborative': playlist['collaborative'],
                'spotify_url': playlist['external_urls']['spotify']
            }
        except Exception as e:
            logger.error(f"Error getting playlist info: {e}")
            return None
    
    def get_playlist_tracks(self, playlist_id: str, limit: int = 100) -> List[Dict]:
        """Get tracks from Spotify playlist"""
        tracks = []
        results = sp.playlist_tracks(playlist_id, limit=50)
        position = 1
        
        while results and len(tracks) < limit:
            for item in results['items']:
                if len(tracks) >= limit:
                    break
                    
                track = item['track']
                if track:  # Skip null tracks
                    track_info = {
                        'spotify_id': track['id'],
                        'title': track['name'],
                        'artist_name': ', '.join([artist['name'] for artist in track['artists']]),
                        'duration_ms': track['duration_ms'],
                        'popularity': track['popularity'],
                        'explicit': track['explicit'],
                        'position': position
                    }
                    tracks.append(track_info)
                    position += 1
            
            if results['next'] and len(tracks) < limit:
                results = sp.next(results)
            else:
                break
        
        return tracks
    
    def scrape_playlists_timeseries(self, playlist_urls: List[str], session_name: str) -> Dict:
        """Scrape playlists with time-series support"""
        logger.info(f"🚀 Starting time-series scrape: {session_name}")
        
        conn = self.db_manager.create_connection()
        if not conn:
            logger.error("Failed to connect to database")
            return {}
        
        # Create scrape session
        session_id = self.db_manager.create_scrape_session(
            session_name, 
            f"Scraping {len(playlist_urls)} playlists",
            conn
        )
        
        stats = {
            'session_id': session_id,
            'session_name': session_name,
            'playlists_processed': 0,
            'songs_added': 0,
            'songs_existing': 0,
            'snapshots_created': 0,
            'errors': []
        }
        
        try:
            for url in playlist_urls:
                try:
                    # Extract playlist ID
                    playlist_id = url.split("/")[-1].split("?")[0]
                    
                    # Get playlist info
                    playlist_info = self.get_playlist_info(playlist_id)
                    if not playlist_info:
                        stats['errors'].append(f"Failed to get info for {url}")
                        continue
                    
                    logger.info(f"📋 Processing: {playlist_info['name']} ({playlist_info['track_count']} tracks)")
                    
                    # Create/get base playlist record
                    playlist_db_id = self.db_manager.get_or_create_playlist(playlist_info, conn)
                    
                    # Create snapshot for this scrape session
                    snapshot_id = self.db_manager.create_playlist_snapshot(
                        playlist_db_id, session_id, playlist_info, conn
                    )
                    stats['snapshots_created'] += 1
                    
                    # Get tracks
                    tracks = self.get_playlist_tracks(playlist_id, limit=100)
                    
                    # Process tracks
                    for track in tracks:
                        success, song_id = self.db_manager.insert_song_metadata_only(track, conn)
                        
                        if success:
                            # Associate with snapshot (not the base playlist)
                            self.db_manager.associate_song_with_snapshot(
                                snapshot_id, song_id, track['position'], conn
                            )
                            
                            if isinstance(song_id, int):
                                stats['songs_added'] += 1
                            else:
                                stats['songs_existing'] += 1
                    
                    stats['playlists_processed'] += 1
                    logger.info(f"✅ Completed: {playlist_info['name']}")
                    
                    # Short delay between playlists
                    time.sleep(2)
                    
                except Exception as e:
                    error_msg = f"Error processing playlist {url}: {str(e)}"
                    logger.error(error_msg)
                    stats['errors'].append(error_msg)
            
            # Update session stats
            total_songs = stats['songs_added'] + stats['songs_existing']
            self.db_manager.update_scrape_session_stats(
                session_id, stats['playlists_processed'], total_songs, conn
            )
        
        finally:
            conn.close()
        
        logger.info(f"🎯 Time-series scrape complete: {stats['playlists_processed']} playlists, {stats['snapshots_created']} snapshots")
        return stats
    
    def enrich_credits_for_new_songs(self) -> Dict:
        """Add credits to songs that don't have them yet"""
        logger.info("🎵 Starting credit enrichment for new songs")
        
        conn = self.db_manager.create_connection()
        if not conn:
            return {}
        
        stats = {
            'songs_processed': 0,
            'credits_added': 0,
            'credits_failed': 0,
            'errors': []
        }
        
        try:
            # Get songs without credits
            songs_without_credits = self.db_manager.get_songs_without_credits(conn)
            logger.info(f"🔍 Found {len(songs_without_credits)} songs without credits")
            
            if not songs_without_credits:
                logger.info("✅ No songs need credit enrichment")
                return stats
            
            for song_id, title, artist in songs_without_credits:
                try:
                    logger.info(f"🎵 Enriching: {title} by {artist}")
                    
                    # Use improved production credit aggregator
                    credits = get_production_credits(title, artist, use_vision=True, debug=False)
                    
                    # Add credits if found
                    if credits and (credits.get('writers') != 'Information not available' or credits.get('producers') != 'Information not available'):
                        success = self.db_manager.add_song_credits(song_id, credits, conn)
                        if success:
                            stats['credits_added'] += 1
                            logger.info(f"✅ Added credits for: {title} (Source: {credits.get('source', 'unknown')})")
                        else:
                            stats['credits_failed'] += 1
                    else:
                        stats['credits_failed'] += 1
                        logger.warning(f"❌ No credits found for: {title}")
                    
                    stats['songs_processed'] += 1
                    
                    # Progress update
                    if stats['songs_processed'] % 10 == 0:
                        logger.info(f"📊 Progress: {stats['songs_processed']}/{len(songs_without_credits)}")
                    
                    # Rate limiting - reduced since aggregator handles this
                    time.sleep(0.5)
                    
                except Exception as e:
                    error_msg = f"Error enriching {title}: {str(e)}"
                    logger.error(error_msg)
                    stats['errors'].append(error_msg)
        
        finally:
            # Close database connection
            conn.close()
        
        logger.info(f"🎯 Credit enrichment complete: {stats['credits_added']} songs enriched")
        return stats

def main():
    """Main function with command line interface"""
    parser = argparse.ArgumentParser(description='Time-Series Spotify Playlist Scraper')
    parser.add_argument('--file', help='File containing playlist URLs')
    parser.add_argument('--session-name', help='Name for this scrape session', required=True)  
    parser.add_argument('--scrape-only', action='store_true', help='Only scrape playlists (no credit enrichment)')
    parser.add_argument('--credits-only', action='store_true', help='Only enrich credits for existing songs')
    parser.add_argument('--skip-normalization', action='store_true', help='Skip artist normalization after scraping')
    parser.add_argument('--output', help='Output JSON file for results')
    
    args = parser.parse_args()
    
    scraper = TimeSeriesPlaylistScraper()
    
    if args.credits_only:
        # Run only credit enrichment
        stats = scraper.enrich_credits_for_new_songs()
    elif args.file:
        # Read URLs and scrape
        urls = []
        with open(args.file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and line.startswith('https://open.spotify.com/playlist/') and not line.startswith('#'):
                    urls.append(line.split('#')[0].strip())
        
        if not urls:
            logger.error("No active playlist URLs found in file")
            return
        
        # Scrape playlists with time-series support
        scrape_stats = scraper.scrape_playlists_timeseries(urls, args.session_name)
        
        # Automatically normalize artist data after scraping
        if not args.skip_normalization and scrape_stats.get('songs_added', 0) > 0:
            print("\n🔄 Normalizing artist data...")
            try:
                normalizer = ArtistDataNormalizer()
                normalizer.run_complete_normalization()
                print("✅ Artist normalization completed")
                scrape_stats['artist_normalization'] = 'completed'
            except Exception as e:
                print(f"⚠️ Artist normalization failed: {e}")
                scrape_stats['artist_normalization'] = f'failed: {e}'
        else:
            reason = 'skipped (flag)' if args.skip_normalization else 'skipped (no new songs)'
            scrape_stats['artist_normalization'] = reason
        
        if args.scrape_only:
            stats = scrape_stats
        else:
            # Also run credit enrichment
            credit_stats = scraper.enrich_credits_for_new_songs()
            stats = {
                'scrape': scrape_stats,
                'credits': credit_stats
            }
    else:
        # Interactive mode
        print("🎵 Time-Series Spotify Playlist Scraper")
        print("=" * 50)
        
        session_name = input("Enter session name (e.g., 'Week 2 Update'): ").strip()
        if not session_name:
            print("Session name is required")
            return
            
        file_path = input("Enter playlist file path: ").strip()
        
        urls = []
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and line.startswith('https://open.spotify.com/playlist/') and not line.startswith('#'):
                    urls.append(line.split('#')[0].strip())
        
        scrape_stats = scraper.scrape_playlists_timeseries(urls, session_name)
        
        # Automatically normalize artist data after scraping (always run in interactive mode)
        if scrape_stats.get('songs_added', 0) > 0:
            print("\n🔄 Normalizing artist data...")
            try:
                normalizer = ArtistDataNormalizer()
                normalizer.run_complete_normalization()
                print("✅ Artist normalization completed")
                scrape_stats['artist_normalization'] = 'completed'
            except Exception as e:
                print(f"⚠️ Artist normalization failed: {e}")
                scrape_stats['artist_normalization'] = f'failed: {e}'
        else:
            scrape_stats['artist_normalization'] = 'skipped (no new songs)'
        
        credit_stats = scraper.enrich_credits_for_new_songs()
        
        stats = {
            'scrape': scrape_stats,
            'credits': credit_stats
        }
    
    # Save results if requested
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(stats, f, indent=2, default=str)
        print(f"Results saved to {args.output}")

if __name__ == "__main__":
    main() 