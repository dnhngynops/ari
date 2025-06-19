#!/usr/bin/env python3
"""
Fixed Production Credit Aggregator
Improved Chrome profile handling for logged-in Spotify access
"""

import os
import sys
import time
import logging
import re
import psutil  # For process management
from typing import Dict, List, Optional
from collections import Counter
from pathlib import Path

# Import our new ChromeDriverManager
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from ..utils.chrome_driver_manager import ChromeDriverManager
from ..scrapers.spotify_credit_extractor_vision import get_spotify_credits_vision
from fuzzywuzzy import fuzz
import requests
from requests.exceptions import RequestException

# Also import Selenium for the existing code that uses it
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

logger = logging.getLogger(__name__)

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

class ImprovedSpotifySearcher:
    """🎯 IMPROVED Spotify searcher using ChromeDriverManager for consistent behavior"""
    
    def __init__(self):
        self.chrome_manager = ChromeDriverManager(use_project_profile=True)
        self.driver = None
    
    def get_driver(self):
        """Get or create the driver instance using ChromeDriverManager"""
        if self.driver is None:
            self.driver = self.chrome_manager.get_driver()
        return self.driver
    
    def check_spotify_login(self, driver):
        """Check if logged into Spotify - using ChromeDriverManager's method"""
        return self.chrome_manager.check_spotify_login(driver)
    
    def search_song_credits(self, title: str, artist: str) -> Optional[Dict]:
        """Search for song credits on Spotify"""
        logger.info(f"🔍 Searching Spotify credits for: {title} by {artist}")
        
        driver = self.get_driver()
        if not driver:
            logger.error("❌ No browser driver available")
            return {'source': 'spotify', 'error': 'No driver available'}
        
        try:
            # Search for the song
            search_query = f"{title} {artist}".replace(" ", "%20")
            search_url = f"https://open.spotify.com/search/{search_query}"
            
            logger.debug(f"🔍 Searching: {search_url}")
            driver.get(search_url)
            time.sleep(4)
            
            # Look for first track result
            track_link = None
            track_selectors = [
                "a[data-testid='internal-track-link']",
                "a[href*='/track/']",
                "[data-testid='tracklist-row'] a",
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
                return {'source': 'spotify', 'error': 'No track found in search results'}
            
            # Navigate to track page
            logger.debug(f"🎵 Opening track: {track_link}")
            driver.get(track_link)
            time.sleep(4)
            
            # Look for "View credits" button
            try:
                logger.debug("🔍 Looking for 'more' button...")
                more_button = None
                
                more_selectors = [
                    "button[data-testid='more-button']",
                    "button[aria-label='More']",
                    "button[aria-label*='More']",
                ]
                
                for selector in more_selectors:
                    try:
                        more_button = WebDriverWait(driver, 5).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                        )
                        logger.debug(f"✅ Found more button: {selector}")
                        break
                    except TimeoutException:
                        continue
                
                if more_button:
                    # Click the more button
                    logger.debug("🔍 Clicking more button...")
                    driver.execute_script("arguments[0].click();", more_button)
                    time.sleep(3)
                    
                    # Look for credits option
                    credits_clicked = False
                    credits_options = [
                        "View credits",
                        "Show credits", 
                        "Credits",
                        "Song credits",
                    ]
                    
                    for credits_text in credits_options:
                        try:
                            credits_element = WebDriverWait(driver, 3).until(
                                EC.element_to_be_clickable((By.XPATH, f"//*[contains(text(), '{credits_text}')]"))
                            )
                            logger.debug(f"✅ Found credits option: '{credits_text}'")
                            driver.execute_script("arguments[0].click();", credits_element)
                            logger.debug(f"✅ Clicked credits option: '{credits_text}'")
                            credits_clicked = True
                            break
                        except TimeoutException:
                            continue
                    
                    if credits_clicked:
                        logger.debug("✅ Credits page should be loading...")
                        time.sleep(5)  # Wait for credits page to load
                    else:
                        logger.debug("❌ Could not find or click credits option")
                        return {'source': 'spotify', 'error': 'Credits require login'}
                        
                else:
                    logger.debug("❌ Could not find more button")
                    return {'source': 'spotify', 'error': 'Could not find more button'}
                    
            except Exception as e:
                logger.debug(f"❌ Error with dropdown interaction: {e}")
                return {'source': 'spotify', 'error': f'Dropdown interaction failed: {e}'}
            
            # Extract credits
            def extract_credits(section_name):
                logger.debug(f"🔍 Looking for {section_name} credits...")
                
                patterns = [
                    f"//dt[contains(text(), '{section_name}')]/following-sibling::dd//a/text()",
                    f"//div[contains(text(), '{section_name}')]/following-sibling::div//a/text()", 
                    f"//span[contains(text(), '{section_name}')]/parent::*/following-sibling::*//a/text()",
                    f"//h3[contains(text(), '{section_name}')]/following-sibling::*//a/text()",
                    f"//*[contains(text(), '{section_name}')]/following::*//a/text()",
                    # Also try getting plain text (not just links)
                    f"//dt[contains(text(), '{section_name}')]/following-sibling::dd//text()",
                    f"//div[contains(text(), '{section_name}')]/following-sibling::div//text()",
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
                            logger.debug(f"✅ Found {section_name} with pattern: {credits}")
                            return credits
                            
                    except Exception as e:
                        continue
                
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
                return {'source': 'spotify', 'error': 'No credits found on page'}
                
        except Exception as e:
            logger.error(f"❌ Error scraping Spotify: {str(e)}")
            return {'source': 'spotify', 'error': str(e)}
    
    def close(self):
        """Clean up resources"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("✅ Closed Chrome driver")
            except Exception as e:
                logger.error(f"Error closing driver: {e}")
            finally:
                self.driver = None

class FixedProductionCreditAggregator:
    """Fixed production-ready credit aggregator"""
    
    def __init__(self, use_vision: bool = True, min_confidence: float = 0.5, debug: bool = False):
        self.genius_searcher = GeniusSearcher(os.getenv('GENIUS_ACCESS_TOKEN'))
        self.spotify_searcher = ImprovedSpotifySearcher()
        self.use_vision = use_vision
        self.min_confidence = min_confidence
        self.debug = debug
        
        # Known false positives to filter out
        self.false_positives = {
            'anonymous', 'various artists', 'unknown', 'n/a', 'information not available',
            'spotify', 'apple music', 'youtube', 'soundcloud'
        }
    
    def clean_name(self, name: str) -> str:
        """Clean and validate a single name"""
        if not name or not isinstance(name, str):
            return ""
        
        # Basic cleaning
        name = re.sub(r'\s+', ' ', name.strip())
        name = re.sub(r'\s*\([^)]*\)', '', name)  # Remove parenthetical info
        
        # Length check
        if len(name) < 2 or len(name) > 100:
            return ""
        
        # Filter false positives
        if name.lower() in self.false_positives:
            return ""
        
        # Only allow reasonable name characters
        if not re.match(r'^[a-zA-Z\s\.\-\']+$', name):
            return ""
        
        return name
    
    def parse_credits(self, credit_str: str) -> List[str]:
        """Parse credit string into cleaned list of names"""
        if not credit_str or credit_str == 'Information not available':
            return []
        
        # Split by common separators
        names = re.split(r'[,;&]', credit_str)
        cleaned = []
        
        for name in names:
            clean_name = self.clean_name(name)
            if clean_name and clean_name not in cleaned:
                cleaned.append(clean_name)
        
        return cleaned
    
    def get_credits(self, title: str, artist: str) -> Dict:
        """Main method for getting credits with improved reliability"""
        if self.debug:
            print(f"\n🎯 Getting credits for: {title} by {artist}")
            print("=" * 60)
        
        # Try Genius first (most reliable)
        genius_result = None
        try:
            if self.debug:
                print("\n🎵 Method 1: Genius API")
                print("-" * 30)
            
            genius_result = self.genius_searcher.search_song(title, artist)
            
            if genius_result and genius_result.get('source') == 'genius':
                writers = self.parse_credits(genius_result.get('writers', ''))
                producers = self.parse_credits(genius_result.get('producers', ''))
                
                if writers or producers:
                    if self.debug:
                        print(f"✅ SUCCESS - Writers: {writers}")
                        print(f"✅ SUCCESS - Producers: {producers}")
                    
                    return {
                        'writers': ', '.join(writers) if writers else 'Information not available',
                        'producers': ', '.join(producers) if producers else 'Information not available',
                        'source': 'genius'
                    }
                else:
                    if self.debug:
                        print(f"❌ No credits found in Genius result")
            else:
                if self.debug:
                    print(f"❌ No valid Genius result")
                    
        except Exception as e:
            if self.debug:
                print(f"❌ Genius error: {e}")
        
        # Try Authenticated Modern Spotify HTML scraping
        spotify_result = None
        try:
            if self.debug:
                print("\n🌐 Method 2: Authenticated Modern Spotify Scraping")
                print("-" * 30)
            
            # Use authenticated modern scraper
            from .modern_spotify_scraper import get_modern_spotify_credits_authenticated
            
            spotify_result = get_modern_spotify_credits_authenticated(title, artist)
            
            if self.debug:
                print(f"🔍 Auth Spotify result: {spotify_result.get('source', 'unknown')}")
            
            # Check authenticated scraper results
            if spotify_result and spotify_result.get('source') == 'spotify_modern' and 'error' not in spotify_result:
                writers = self.parse_credits(spotify_result.get('writers', ''))
                producers = self.parse_credits(spotify_result.get('producers', ''))
                
                if writers or producers:
                    if self.debug:
                        print(f"✅ MODERN SUCCESS - Writers: {writers}")
                        print(f"✅ MODERN SUCCESS - Producers: {producers}")
                    
                    return {
                        'writers': ', '.join(writers) if writers else 'Information not available',
                        'producers': ', '.join(producers) if producers else 'Information not available',
                        'source': 'spotify_authenticated'
                    }
                else:
                    if self.debug:
                        print(f"❌ No credits found with modern scraper")
            else:
                if self.debug:
                    print(f"❌ Modern Spotify error: {spotify_result.get('error', 'Unknown error')}")
                
                # Fallback to old scraper if modern fails
                if self.debug:
                    print("🔄 Falling back to old Spotify scraper...")
                
                old_result = self.spotify_searcher.search_song_credits(title, artist)
                if old_result and old_result.get('source') == 'spotify' and 'error' not in old_result:
                    writers = self.parse_credits(old_result.get('writers', ''))
                    producers = self.parse_credits(old_result.get('producers', ''))
                    
                    if writers or producers:
                        if self.debug:
                            print(f"✅ FALLBACK SUCCESS - Writers: {writers}")
                            print(f"✅ FALLBACK SUCCESS - Producers: {producers}")
                        
                        return {
                            'writers': ', '.join(writers) if writers else 'Information not available',
                            'producers': ', '.join(producers) if producers else 'Information not available',
                            'source': 'spotify_fallback'
                        }
                    
        except Exception as e:
            if self.debug:
                print(f"❌ Spotify error: {e}")
        
        # Try Vision analysis as last resort
        if self.use_vision:
            try:
                if self.debug:
                    print("\n👁️ Method 3: Vision Analysis")
                    print("-" * 30)
                
                # Get track URL and use vision
                driver = self.spotify_searcher.get_driver() 
                if driver:
                    search_query = f"{title} {artist}".replace(" ", "%20")
                    search_url = f"https://open.spotify.com/search/{search_query}"
                    
                    driver.get(search_url)
                    time.sleep(3)
                    
                    track_elements = driver.find_elements(By.CSS_SELECTOR, "a[href*='/track/']")
                    
                    if track_elements:
                        track_url = track_elements[0].get_attribute('href')
                        vision_result = get_spotify_credits_vision(driver, track_url)
                        
                        if vision_result and vision_result.get('source') == 'spotify_vision':
                            writers = self.parse_credits(vision_result.get('writers', ''))
                            producers = self.parse_credits(vision_result.get('producers', ''))
                            
                            if writers or producers:
                                if self.debug:
                                    print(f"✅ SUCCESS - Writers: {writers}")
                                    print(f"✅ SUCCESS - Producers: {producers}")
                                
                                return {
                                    'writers': ', '.join(writers) if writers else 'Information not available',
                                    'producers': ', '.join(producers) if producers else 'Information not available',
                                    'source': 'spotify_vision'
                                }
                            else:
                                if self.debug:
                                    print(f"❌ No credits found in vision result")
                        else:
                            if self.debug:
                                print(f"❌ No valid vision result")
                    else:
                        if self.debug:
                            print("❌ No track found for vision analysis")
                else:
                    if self.debug:
                        print("❌ No driver available for vision analysis")
                        
            except Exception as e:
                if self.debug:
                    print(f"❌ Vision error: {e}")
        
        # No method succeeded
        if self.debug:
            print(f"\n❌ All methods failed")
        
        return {
            'writers': 'Information not available',
            'producers': 'Information not available',
            'source': 'failed'
        }
    
    def close(self):
        """Clean up resources using ChromeDriverManager"""
        try:
            if self.spotify_searcher:
                self.spotify_searcher.close()
        except:
            pass

# Simple function interface for drop-in replacement
def get_production_credits(title: str, artist: str, use_vision: bool = True, debug: bool = False) -> Dict:
    """
    Simple function interface for getting credits
    
    Args:
        title: Song title
        artist: Artist name
        use_vision: Whether to use vision analysis as fallback
        debug: Whether to show detailed debug output
        
    Returns:
        Dict with 'writers', 'producers', 'source' keys
    """
    aggregator = FixedProductionCreditAggregator(use_vision=use_vision, debug=debug)
    try:
        return aggregator.get_credits(title, artist)
    finally:
        aggregator.close()

if __name__ == "__main__":
    # Test the fixed aggregator
    print("🧪 Testing Fixed Production Credit Aggregator")
    print("=" * 70)
    
    test_songs = [
        ("Anti-Hero", "Taylor Swift"),
        ("Flowers", "Miley Cyrus"),
    ]
    
    for title, artist in test_songs:
        print(f"\n🎵 Testing: {title} by {artist}")
        print("=" * 50)
        
        result = get_production_credits(title, artist, use_vision=False, debug=True)  # Start without vision
        
        print(f"\n🏆 FINAL RESULT:")
        print(f"  📝 Writers: {result['writers']}")
        print(f"  🎵 Producers: {result['producers']}")
        print(f"  📊 Source: {result['source']}")
    
    print("\n✅ Test completed!") 