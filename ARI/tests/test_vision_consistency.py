#!/usr/bin/env python3
"""
Test consistency of vision credit extractor
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scrapers.spotify_credit_extractor_vision import get_spotify_credits_vision
from scrapers.playlist_scraper_v4_timeseries import SpotifySearcher
import logging

# Configure logging
logging.basicConfig(level=logging.WARNING)  # Reduce log noise

def test_consistency():
    """Test consistency by running the same song multiple times"""
    
    print("🔄 Testing Vision Credit Extractor Consistency")
    print("=" * 60)
    
    test_songs = [
        {"name": "Anti-Hero by Taylor Swift", "url": "https://open.spotify.com/track/0V3wPSX9ygBnCm8psDIegu"},
        {"name": "Flowers by Miley Cyrus", "url": "https://open.spotify.com/track/7DSAEUvxU8FajXtRloy8M0"},
        {"name": "Good 4 U by Olivia Rodrigo", "url": "https://open.spotify.com/track/4ZtFanR9U6ndgddUvNcjcG"},
    ]
    
    searcher = SpotifySearcher()
    
    for song in test_songs:
        print(f"\n🎵 Testing: {song['name']}")
        print("-" * 40)
        
        results = []
        for i in range(2):  # Test each song twice
            driver = searcher.get_driver()
            if not driver:
                print("❌ Failed to create driver")
                continue
            
            try:
                credits = get_spotify_credits_vision(driver, song['url'])
                if credits:
                    results.append(credits)
                    print(f"  Run {i+1}: ✅ Writers: {credits['writers']}")
                    print(f"         ✅ Producers: {credits['producers']}")
                else:
                    print(f"  Run {i+1}: ❌ Failed")
                    
            except Exception as e:
                print(f"  Run {i+1}: ❌ Error: {e}")
            finally:
                try:
                    driver.quit()
                except:
                    pass
        
        # Check consistency
        if len(results) == 2:
            if results[0]['writers'] == results[1]['writers'] and results[0]['producers'] == results[1]['producers']:
                print(f"  ✅ CONSISTENT results across runs")
            else:
                print(f"  ⚠️  INCONSISTENT results:")
                print(f"     Run 1: Writers={results[0]['writers']}, Producers={results[0]['producers']}")
                print(f"     Run 2: Writers={results[1]['writers']}, Producers={results[1]['producers']}")
        else:
            print(f"  ❌ Could not get results for both runs")
    
    try:
        searcher.close()
    except:
        pass

if __name__ == "__main__":
    test_consistency() 