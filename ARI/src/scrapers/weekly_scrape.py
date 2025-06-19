#!/usr/bin/env python3
"""
Weekly Spotify Playlist Scraper
Automation script for regular playlist scraping

Usage:
python weekly_scrape.py

This script demonstrates how to automate the playlist scraping process.
Modify the PLAYLIST_URLS list or use a file-based approach for your needs.
"""

import subprocess
import sys
import os
from datetime import datetime
import json

# Configuration
PLAYLIST_URLS = [
    # Add your weekly playlists here
    "https://open.spotify.com/playlist/37i9dQZF1DX0XUsuxWHRQd",  # Today's Top Hits
    "https://open.spotify.com/playlist/37i9dQZF1DX4sWSpwABIL6",  # Hot Country
    "https://open.spotify.com/playlist/37i9dQZF1DX76Wlfdnj7AP",  # Beast Mode
]

# Or use a file-based approach
PLAYLIST_FILE = "weekly_playlists.txt"
USE_FILE = False  # Set to True to use file instead of URLs above

def run_weekly_scrape():
    """Run the weekly playlist scraping"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"weekly_scrape_{timestamp}.json"
    
    print("🎵 Starting Weekly Playlist Scrape")
    print("=" * 50)
    print(f"📅 Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        if USE_FILE and os.path.exists(PLAYLIST_FILE):
            # Use file-based approach
            print(f"📄 Using playlist file: {PLAYLIST_FILE}")
            cmd = [
                sys.executable, "playlist_scraper_v2.py",
                "--file", PLAYLIST_FILE,
                "--output", output_file
            ]
        else:
            # Use direct URLs
            print(f"🎵 Processing {len(PLAYLIST_URLS)} playlists")
            cmd = [
                sys.executable, "playlist_scraper_v2.py",
                "--urls"
            ] + PLAYLIST_URLS + [
                "--output", output_file
            ]
        
        # Run the scraper
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Scraping completed successfully!")
            
            # Load and display summary
            try:
                with open(output_file, 'r') as f:
                    results = json.load(f)
                
                if 'overall_success_rate' in results:
                    # Multiple playlists
                    print(f"📊 Playlists processed: {results['successful_playlists']}")
                    print(f"📊 Total tracks: {results['total_successful_inserts']}")
                    print(f"📈 Success rate: {results['overall_success_rate']:.1f}%")
                else:
                    # Single playlist
                    print(f"📊 Playlist: {results['playlist_name']}")
                    print(f"📊 Tracks processed: {results['successful_inserts']}")
                    print(f"📈 Success rate: {results['success_rate']:.1f}%")
                
                print(f"📄 Results saved to: {output_file}")
                
            except Exception as e:
                print(f"⚠️  Scraping completed but couldn't read results: {e}")
        else:
            print("❌ Scraping failed!")
            print(f"Error: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Failed to run weekly scrape: {e}")

if __name__ == "__main__":
    run_weekly_scrape() 