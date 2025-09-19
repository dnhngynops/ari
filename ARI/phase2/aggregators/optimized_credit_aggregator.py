#!/usr/bin/env python3
"""
Optimized Production Credit Aggregator
Single Chrome driver instance for maximum efficiency
"""

import os
import sys
import time
import logging
import re
from typing import Dict, List, Optional
from collections import Counter

# Add project paths
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, "src"))

from core.utils.chrome_driver_manager import ChromeDriverManager
from phase2.extractors.modern_spotify_scraper import ModernSpotifyCreditsExtractor
from fuzzywuzzy import fuzz
import requests
from requests.exceptions import RequestException
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class OptimizedCreditAggregator:
    """Optimized credit aggregator using single Chrome instance"""
    
    def __init__(self, use_vision: bool = True, debug: bool = False):
        self.use_vision = use_vision
        self.debug = debug
        
        # Initialize Genius searcher
        genius_token = os.getenv('GENIUS_ACCESS_TOKEN')
        if genius_token:
            try:
                from phase2.extractors.fixed_production_credit_aggregator import GeniusSearcher
                self.genius_searcher = GeniusSearcher(genius_token)
                if self.debug:
                    print("✅ Genius searcher initialized successfully")
            except Exception as e:
                if self.debug:
                    print(f"❌ Failed to initialize Genius searcher: {e}")
                self.genius_searcher = None
        else:
            self.genius_searcher = None
            if self.debug:
                print("❌ No GENIUS_ACCESS_TOKEN found - skipping Genius search")
            
        # Single Chrome driver manager (shared across all Spotify operations)
        self.chrome_manager = ChromeDriverManager(use_project_profile=True)
        self.driver = None
        self.spotify_extractor = ModernSpotifyCreditsExtractor()
    
    def get_driver(self):
        """Get or create the single Chrome driver instance"""
        if self.driver is None:
            self.driver = self.chrome_manager.get_driver()
            
            # Verify it's authenticated
            if self.driver and not self.chrome_manager.check_spotify_login(self.driver):
                if self.debug:
                    print("⚠️ Chrome driver not authenticated to Spotify")
        
        return self.driver
    
    def search_spotify_credits(self, title: str, artist: str) -> Optional[Dict]:
        """Search for song credits on Spotify using single driver"""
        try:
            driver = self.get_driver()
            if not driver:
                if self.debug:
                    print("❌ No Chrome driver available")
                return None
            
            if self.debug:
                print(f"🔍 Searching Spotify for: {title} by {artist}")
            
            # Search for the song
            search_query = f"{title} {artist}".replace(" ", "%20")
            search_url = f"https://open.spotify.com/search/{search_query}"
            
            driver.get(search_url)
            time.sleep(3)
            
            # Find track link
            from selenium.webdriver.common.by import By
            track_elements = driver.find_elements(By.CSS_SELECTOR, "a[href*='/track/']")
            
            if not track_elements:
                if self.debug:
                    print("❌ Song not found in Spotify search")
                return None
            
            track_url = track_elements[0].get_attribute('href')
            if self.debug:
                print(f"✅ Found track: {track_url}")
            
            # Extract credits using the modern extractor
            result = self.spotify_extractor.extract_from_track_url(driver, track_url)
            
            if result.get('source') == 'spotify_modern':
                return result
            else:
                if self.debug:
                    print(f"❌ Modern Spotify extraction failed: {result.get('error', 'Unknown error')}")
                return None
                
        except Exception as e:
            if self.debug:
                print(f"❌ Spotify search error: {e}")
            return None
    
    def parse_credits(self, credit_str: str) -> List[str]:
        """Parse credits string into individual names"""
        if not credit_str or credit_str == 'Information not available':
            return []
        
        # Split by common delimiters
        names = re.split(r'[,;&]|\band\b', credit_str)
        
        # Clean and filter names
        cleaned_names = []
        for name in names:
            clean_name = re.sub(r'[^\w\s\'-]', '', name.strip())
            if len(clean_name) > 1 and clean_name.lower() not in ['unknown', 'various', 'n/a']:
                cleaned_names.append(clean_name)
        
        return cleaned_names
    
    def get_credits(self, title: str, artist: str) -> Dict:
        """
        Get production credits using optimized single-driver approach
        
        Priority order:
        1. Genius API (fastest, most reliable)
        2. Authenticated Spotify scraping (single driver)
        3. Vision analysis (if enabled)
        """
        
        if self.debug:
            print(f"\n🎯 Getting credits for: {title} by {artist}")
            print("=" * 60)
        
        # Method 1: Genius API (fastest and most reliable)
        if self.genius_searcher:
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
                
                if self.debug:
                    print("❌ Genius API returned no credits")
                    
            except Exception as e:
                if self.debug:
                    print(f"❌ Genius error: {e}")
        
        # Method 2: Single Authenticated Spotify Driver
        try:
            if self.debug:
                print("\n🌐 Method 2: Authenticated Spotify (Single Driver)")
                print("-" * 30)
            
            spotify_result = self.search_spotify_credits(title, artist)
            
            if spotify_result and 'error' not in spotify_result:
                writers = self.parse_credits(spotify_result.get('writers', ''))
                producers = self.parse_credits(spotify_result.get('producers', ''))
                
                if writers or producers:
                    if self.debug:
                        print(f"✅ SUCCESS - Writers: {writers}")
                        print(f"✅ SUCCESS - Producers: {producers}")
                    
                    return {
                        'writers': ', '.join(writers) if writers else 'Information not available',
                        'producers': ', '.join(producers) if producers else 'Information not available',
                        'source': 'spotify_optimized'
                    }
                
                if self.debug:
                    print("❌ No credits found on Spotify")
            else:
                if self.debug:
                    print(f"❌ Spotify error: {spotify_result.get('error', 'Unknown error') if spotify_result else 'No result'}")
                
        except Exception as e:
            if self.debug:
                print(f"❌ Spotify error: {e}")
        
        # Method 3: Vision Analysis (if enabled)
        if self.use_vision:
            try:
                if self.debug:
                    print("\n👁️ Method 3: Vision Analysis")
                    print("-" * 30)
                
                driver = self.get_driver()
                if driver:
                    # Use vision with the same driver (no additional Chrome instances)
                    from scrapers.spotify_credit_extractor_vision import get_spotify_credits_vision
                    
                    # Search for track again (driver might be on different page)
                    search_query = f"{title} {artist}".replace(" ", "%20")
                    search_url = f"https://open.spotify.com/search/{search_query}"
                    driver.get(search_url)
                    time.sleep(3)
                    
                    from selenium.webdriver.common.by import By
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
                
                if self.debug:
                    print("❌ Vision analysis failed")
                    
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
        """Clean up the single Chrome driver"""
        try:
            if self.driver:
                self.driver.quit()
                self.driver = None
            if self.chrome_manager:
                self.chrome_manager.close()
        except Exception as e:
            if self.debug:
                print(f"⚠️ Cleanup warning: {e}")

# Simple optimized function interface
def get_optimized_production_credits(title: str, artist: str, use_vision: bool = True, debug: bool = False) -> Dict:
    """
    Optimized function interface using single Chrome driver
    
    Args:
        title: Song title
        artist: Artist name
        use_vision: Whether to use vision analysis as fallback
        debug: Whether to show detailed debug output
        
    Returns:
        Dict with 'writers', 'producers', 'source' keys
    """
    aggregator = OptimizedCreditAggregator(use_vision=use_vision, debug=debug)
    try:
        return aggregator.get_credits(title, artist)
    finally:
        aggregator.close()

if __name__ == "__main__":
    # Test the optimized aggregator
    print("🚀 Testing Optimized Production Credit Aggregator")
    print("=" * 70)
    
    test_songs = [
        ("Anti-Hero", "Taylor Swift"),
        ("Flowers", "Miley Cyrus"),
    ]
    
    for title, artist in test_songs:
        print(f"\n🎵 Testing: {title} by {artist}")
        print("=" * 50)
        
        result = get_optimized_production_credits(title, artist, use_vision=False, debug=True)
        
        print(f"\n🏆 FINAL RESULT:")
        print(f"  📝 Writers: {result['writers']}")
        print(f"  🎵 Producers: {result['producers']}")
        print(f"  📊 Source: {result['source']}")
    
    print("\n✅ Optimized test completed!") 