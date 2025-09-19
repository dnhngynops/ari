#!/usr/bin/env python3
"""
Test Spotify-only songwriter credit extraction
This forces the system to skip Genius and test Spotify scraping directly
"""

import os
import sys
from phase2.aggregators.optimized_credit_aggregator import OptimizedCreditAggregator

def test_spotify_only_extraction():
    print('🧪 Testing Spotify-only songwriter credit extraction...')
    print('=' * 60)

    # Test song that should require Spotify fallback
    title = 'CRUSH (with Travis Scott)'
    artist = 'Playboi Carti, Travis Scott'

    print(f'Testing: "{title}" by {artist}')
    print('Forcing Spotify-only extraction to test songwriter fix...')
    print()

    # Create aggregator WITHOUT Genius (to force Spotify fallback)
    aggregator = OptimizedCreditAggregator(use_vision=False, debug=True)
    
    # Temporarily disable Genius to force Spotify scraping
    original_genius = aggregator.genius_searcher
    aggregator.genius_searcher = None
    
    try:
        print('🌐 Testing Spotify scraping with improved songwriter extraction...')
        result = aggregator.get_credits(title, artist)
        
        print('\n🏆 SPOTIFY-ONLY RESULT:')
        print(f'  📝 Writers: {result["writers"]}')
        print(f'  🎵 Producers: {result["producers"]}')
        print(f'  📊 Source: {result["source"]}')
        
        # Analyze the results
        if result["source"] == "spotify_optimized":
            print('\n✅ Successfully used Spotify scraping')
            
            if result["writers"] != "Information not available":
                writers_list = result["writers"].split(", ")
                print(f'✅ Found {len(writers_list)} songwriter(s)')
                print('✅ Songwriter extraction is working!')
                
                for i, writer in enumerate(writers_list, 1):
                    print(f'   {i}. {writer}')
            else:
                print('❌ Songwriter extraction still returning "Information not available"')
                
            if result["producers"] != "Information not available":
                producers_list = result["producers"].split(", ")
                print(f'✅ Found {len(producers_list)} producer(s)')
                
                for i, producer in enumerate(producers_list, 1):
                    print(f'   {i}. {producer}')
            else:
                print('❌ Producer extraction not working')
                
        else:
            print(f'⚠️ Unexpected source: {result["source"]}')
            
    finally:
        # Restore original Genius searcher
        aggregator.genius_searcher = original_genius
        aggregator.close()

    print('\n' + '=' * 60)

if __name__ == "__main__":
    test_spotify_only_extraction() 