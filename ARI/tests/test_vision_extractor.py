#!/usr/bin/env python3
"""
Test the production-ready vision credit extractor
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scrapers.spotify_credit_extractor_vision import get_spotify_credits_vision
from scrapers.playlist_scraper_v4_timeseries import SpotifySearcher
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_vision_extractor():
    """Test the vision credit extractor with a known song"""
    
    print("🧪 Testing Vision Credit Extractor")
    print("=" * 50)
    
    # Test with Taylor Swift's Anti-Hero
    test_track_url = "https://open.spotify.com/track/0V3wPSX9ygBnCm8psDIegu"
    
    searcher = SpotifySearcher()
    driver = searcher.get_driver()
    
    if not driver:
        print("❌ Failed to create driver")
        return
    
    try:
        # Extract credits using vision
        credits = get_spotify_credits_vision(driver, test_track_url)
        
        if credits:
            print("✅ SUCCESS! Vision extractor worked:")
            print(f"   📝 Writers: {credits['writers']}")
            print(f"   🎵 Producers: {credits['producers']}")
            print(f"   🔍 Source: {credits['source']}")
        else:
            print("❌ Vision extractor failed")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        searcher.close()

if __name__ == "__main__":
    test_vision_extractor() 