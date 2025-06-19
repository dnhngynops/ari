#!/usr/bin/env python3
"""
Test script for Spotify credit scraping
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scrapers.playlist_scraper_v4_timeseries import SpotifySearcher
import logging

# Configure logging for debugging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_spotify_credits():
    """Test Spotify credit scraping for specific song"""
    
    searcher = SpotifySearcher()
    
    # Test the problematic song from the screenshot
    test_song = {
        'title': "There Ain't a Bar",
        'artist': "Drew Green"
    }
    
    print("=" * 60)
    print(f"🎵 Testing Spotify Credits for: {test_song['title']} by {test_song['artist']}")
    print("=" * 60)
    
    try:
        credits = searcher.search_song_credits(test_song['title'], test_song['artist'])
        
        if credits:
            print("✅ SUCCESS! Found credits:")
            print(f"   Writers: {credits.get('writers', 'N/A')}")
            print(f"   Producers: {credits.get('producers', 'N/A')}")
            print(f"   Source: {credits.get('source', 'N/A')}")
        else:
            print("❌ FAILED: No credits found")
            
    except Exception as e:
        print(f"❌ ERROR: {e}")

if __name__ == "__main__":
    test_spotify_credits() 