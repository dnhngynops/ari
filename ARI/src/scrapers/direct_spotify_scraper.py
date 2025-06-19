#!/usr/bin/env python3
"""
Direct Spotify Credit Scraper
Uses existing track IDs to access credits directly, bypassing search/login issues
"""

import sqlite3
import time
import re
import logging
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from typing import Dict, Optional, List, Tuple

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DB_NAME = "music_industry.db"

class DirectSpotifyCreditscraper:
    """Scrape credits directly from Spotify track pages using existing track IDs"""
    
    def __init__(self):
        self.driver = None
        self.setup_driver()
    
    def setup_driver(self):
        """Setup Chrome driver for web scraping"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36")
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.set_page_load_timeout(30)
        logger.info("✅ Chrome driver initialized")
    
    def extract_credits_from_page(self, page_text: str) -> Dict[str, List[str]]:
        """Extract credits from Spotify page text using regex patterns"""
        credits = {'writers': [], 'producers': []}
        
        try:
            # Look for "Written by" followed by names
            writers_patterns = [
                r'Written by\s*([^\n\r]+)',
                r'Written by:\s*([^\n\r]+)',
                r'Writer[s]?\s*:?\s*([^\n\r]+)',
                r'Songwriter[s]?\s*:?\s*([^\n\r]+)'
            ]
            
            for pattern in writers_patterns:
                match = re.search(pattern, page_text, re.IGNORECASE)
                if match:
                    writers_text = match.group(1).strip()
                    # Split by common separators and clean
                    writers = [w.strip() for w in re.split(r'[,;&]', writers_text) if w.strip()]
                    if writers:
                        credits['writers'] = writers
                        logger.info(f"✅ Found writers via regex: {writers}")
                        break
            
            # Look for "Produced by" followed by names  
            producers_patterns = [
                r'Produced by\s*([^\n\r]+)',
                r'Produced by:\s*([^\n\r]+)',
                r'Producer[s]?\s*:?\s*([^\n\r]+)'
            ]
            
            for pattern in producers_patterns:
                match = re.search(pattern, page_text, re.IGNORECASE)
                if match:
                    producers_text = match.group(1).strip()
                    # Split by common separators and clean
                    producers = [p.strip() for p in re.split(r'[,;&]', producers_text) if p.strip()]
                    if producers:
                        credits['producers'] = producers
                        logger.info(f"✅ Found producers via regex: {producers}")
                        break
                        
        except Exception as e:
            logger.error(f"Error extracting credits: {e}")
        
        return credits
    
    def get_credits_for_track(self, spotify_id: str, title: str, artist: str) -> Optional[Dict]:
        """Get credits for a specific Spotify track ID"""
        if not self.driver:
            self.setup_driver()
        
        try:
            # Direct track URL
            track_url = f"https://open.spotify.com/track/{spotify_id}"
            logger.info(f"🔍 Accessing: {track_url}")
            
            self.driver.get(track_url)
            time.sleep(3)  # Wait for page load
            
            # Get page content
            page_text = self.driver.find_element(By.TAG_NAME, "body").text
            
            # Check if we have a valid page (not login screen)
            if "Sign up" in page_text and "Sign in" in page_text and len(page_text) < 2000:
                logger.warning(f"⚠️ Login required or limited access for: {title}")
                return None
            
            # Extract credits
            credits = self.extract_credits_from_page(page_text)
            
            if credits['writers'] or credits['producers']:
                result = {
                    'writers': ', '.join(credits['writers']) if credits['writers'] else 'Information not available',
                    'producers': ', '.join(credits['producers']) if credits['producers'] else 'Information not available',
                    'source': 'spotify_direct'
                }
                logger.info(f"✅ Found credits for '{title}': {len(credits['writers'])} writers, {len(credits['producers'])} producers")
                return result
            else:
                logger.warning(f"❌ No credits found for: {title}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error getting credits for {title}: {e}")
            return None
    
    def cleanup(self):
        """Close the driver"""
        if self.driver:
            self.driver.quit()
            self.driver = None
            logger.info("🔧 Chrome driver closed")

class DatabaseManager:
    """Handle database operations for credit updates"""
    
    def __init__(self, db_name: str = DB_NAME):
        self.db_name = db_name
    
    def create_connection(self):
        """Create database connection"""
        try:
            conn = sqlite3.connect(self.db_name)
            conn.execute("PRAGMA foreign_keys = ON")
            return conn
        except sqlite3.Error as e:
            logger.error(f"Database connection failed: {e}")
            return None
    
    def get_songs_without_credits_with_spotify_ids(self, limit: int = 50) -> List[Tuple]:
        """Get songs without credits that have Spotify IDs"""
        conn = self.create_connection()
        if not conn:
            return []
        
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT s.id, s.spotify_id, s.title, s.artist_name 
                FROM songs s 
                LEFT JOIN song_credits sc ON s.id = sc.song_id 
                WHERE sc.song_id IS NULL 
                AND s.spotify_id IS NOT NULL 
                AND s.spotify_id != ''
                ORDER BY s.popularity DESC
                LIMIT ?
            """, (limit,))
            
            return cursor.fetchall()
        finally:
            conn.close()
    
    def get_or_create_songwriter(self, name: str, conn) -> int:
        """Get existing songwriter or create new one"""
        cursor = conn.cursor()
        
        normalized_name = name.lower().strip()
        
        cursor.execute("SELECT id FROM songwriters WHERE normalized_name = ?", (normalized_name,))
        result = cursor.fetchone()
        
        if result:
            return result[0]
        else:
            cursor.execute("INSERT INTO songwriters (name, normalized_name) VALUES (?, ?)", 
                         (name, normalized_name))
            return cursor.lastrowid
    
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
                        (song_id, songwriter_id, credit_type, source) 
                        VALUES (?, ?, 'writer', ?)
                    """, (song_id, songwriter_id, credits.get('source', 'spotify_direct')))
            
            # Insert producers
            if 'producers' in credits and credits['producers'] != 'Information not available':
                producers = [p.strip() for p in credits['producers'].split(',') if p.strip()]
                for producer in producers:
                    songwriter_id = self.get_or_create_songwriter(producer, conn)
                    cursor.execute("""
                        INSERT OR IGNORE INTO song_credits 
                        (song_id, songwriter_id, credit_type, source) 
                        VALUES (?, ?, 'producer', ?)
                    """, (song_id, songwriter_id, credits.get('source', 'spotify_direct')))
            
            conn.commit()
            return True
            
        except sqlite3.Error as e:
            logger.error(f"Error adding credits for song_id {song_id}: {e}")
            conn.rollback()
            return False

def test_single_song():
    """Test on a single song first"""
    scraper = DirectSpotifyCreditscraper()
    
    # Test on "DON'T WANNA GO HOME" by Adrien Nunez
    spotify_id = "3ZuIruaanYV4SRdVM9cLUM"
    title = "DON'T WANNA GO HOME"
    artist = "Adrien Nunez"
    
    print(f"🧪 Testing direct Spotify access for: {title} by {artist}")
    print(f"Spotify ID: {spotify_id}")
    
    credits = scraper.get_credits_for_track(spotify_id, title, artist)
    
    if credits:
        print("✅ SUCCESS! Found credits:")
        print(f"   Writers: {credits.get('writers', 'N/A')}")
        print(f"   Producers: {credits.get('producers', 'N/A')}")
        print(f"   Source: {credits.get('source', 'N/A')}")
    else:
        print("❌ FAILED: No credits found")
    
    scraper.cleanup()
    return credits

def main():
    """Main function to process songs without credits"""
    print("🎵 Direct Spotify Credit Scraper")
    print("=" * 50)
    
    # First test on a single song
    print("Testing on single song first...")
    test_result = test_single_song()
    
    if not test_result:
        print("❌ Test failed - stopping here")
        return
    
    print("\n✅ Test successful! Proceeding with batch processing...")
    
    scraper = DirectSpotifyCreditscraper()
    db_manager = DatabaseManager()
    
    # Get songs without credits
    songs = db_manager.get_songs_without_credits_with_spotify_ids(20)  # Start with 20
    print(f"🔍 Found {len(songs)} songs without credits that have Spotify IDs")
    
    if not songs:
        print("No songs to process")
        return
    
    conn = db_manager.create_connection()
    if not conn:
        print("Failed to connect to database")
        return
    
    stats = {'processed': 0, 'successful': 0, 'failed': 0}
    
    try:
        for song_id, spotify_id, title, artist in songs:
            try:
                print(f"\n🎵 Processing: {title} by {artist}")
                
                credits = scraper.get_credits_for_track(spotify_id, title, artist)
                
                if credits:
                    success = db_manager.add_song_credits(song_id, credits, conn)
                    if success:
                        stats['successful'] += 1
                        print(f"✅ Added credits to database")
                    else:
                        stats['failed'] += 1
                        print(f"❌ Failed to add to database")
                else:
                    stats['failed'] += 1
                
                stats['processed'] += 1
                
                # Small delay to be respectful
                time.sleep(2)
                
            except Exception as e:
                logger.error(f"Error processing {title}: {e}")
                stats['failed'] += 1
    
    finally:
        conn.close()
        scraper.cleanup()
    
    print(f"\n📊 Final Results:")
    print(f"   Processed: {stats['processed']}")
    print(f"   Successful: {stats['successful']}")
    print(f"   Failed: {stats['failed']}")

if __name__ == "__main__":
    main() 