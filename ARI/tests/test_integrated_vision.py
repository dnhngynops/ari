#!/usr/bin/env python3
"""
Test the integrated vision credit extractor in the main scraper
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import logging
from scrapers.playlist_scraper_v4_timeseries import TimeSeriesPlaylistScraper
from scrapers.spotify_credit_extractor_vision import get_spotify_credits_vision
from scrapers.playlist_scraper_v4_timeseries import SpotifySearcher

# Reduce log noise
logging.basicConfig(level=logging.INFO)

def test_vision_integration():
    """Test vision integration with the main scraper components"""
    
    print("🧪 Testing Vision Integration")
    print("=" * 50)
    
    # Test 1: Direct vision call
    print("\n1️⃣ Testing direct vision call...")
    searcher = SpotifySearcher()
    driver = searcher.get_driver()
    
    if driver:
        track_url = "https://open.spotify.com/track/0V3wPSX9ygBnCm8psDIegu"  # Anti-Hero
        credits = get_spotify_credits_vision(driver, track_url)
        
        if credits:
            print(f"   ✅ Direct vision call succeeded:")
            print(f"   📝 Writers: {credits['writers']}")
            print(f"   🎵 Producers: {credits['producers']}")
        else:
            print("   ❌ Direct vision call failed")
    else:
        print("   ❌ Failed to create driver")
    
    searcher.close()
    
    # Test 2: Integration test (simulate what main scraper does)
    print("\n2️⃣ Testing integrated search flow...")
    scraper = TimeSeriesPlaylistScraper()
    
    # Simulate the search + vision flow
    title = "Anti-Hero"
    artist = "Taylor Swift"
    
    try:
        # Get driver from spotify_searcher (like main scraper does)
        driver = scraper.spotify_searcher.get_driver()
        if driver:
            # Search for track on Spotify to get URL
            search_query = f"{title} {artist}".replace(" ", "%20")
            search_url = f"https://open.spotify.com/search/{search_query}"
            
            print(f"   🔍 Searching: {search_url}")
            driver.get(search_url)
            
            import time
            time.sleep(3)
            
            # Find first track link
            from selenium.webdriver.common.by import By
            track_elements = driver.find_elements(By.CSS_SELECTOR, "a[href*='/track/']")
            if track_elements:
                track_url = track_elements[0].get_attribute('href')
                print(f"   🎵 Found track URL: {track_url}")
                
                vision_credits = get_spotify_credits_vision(driver, track_url)
                if vision_credits:
                    print(f"   ✅ Integrated vision call succeeded:")
                    print(f"   📝 Writers: {vision_credits['writers']}")
                    print(f"   🎵 Producers: {vision_credits['producers']}")
                else:
                    print("   ❌ Integrated vision call failed")
            else:
                print("   ❌ No track found in search")
        else:
            print("   ❌ Failed to create driver")
            
    except Exception as e:
        print(f"   ❌ Integration test error: {e}")
    finally:
        try:
            scraper.spotify_searcher.close()
        except:
            pass
    
    print("\n✅ Integration test completed!")

if __name__ == "__main__":
    test_vision_integration() 