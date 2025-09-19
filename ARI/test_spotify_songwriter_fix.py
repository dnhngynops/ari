#!/usr/bin/env python3
"""
Test improved Spotify songwriter credit extraction
"""

import os
import sys
from phase2.aggregators.optimized_credit_aggregator import get_optimized_production_credits

def test_spotify_songwriter_fix():
    print('🧪 Testing improved Spotify songwriter credit extraction...')
    print('=' * 60)

    # Test a song that should fall back to Spotify scraping
    # and has mixed songwriter formatting (bolded + plain text)
    title = 'CRUSH (with Travis Scott)'
    artist = 'Playboi Carti, Travis Scott'

    print(f'Testing: "{title}" by {artist}')
    print('This should use Genius now, but let\'s test the Spotify fallback too...')
    print()

    # Test with debug enabled to see the detailed process
    result = get_optimized_production_credits(
        title, 
        artist, 
        use_vision=False, 
        debug=True  # Enable debug to see the extraction process
    )

    print('\n🏆 RESULT:')
    print(f'  📝 Writers: {result["writers"]}')
    print(f'  🎵 Producers: {result["producers"]}')
    print(f'  📊 Source: {result["source"]}')

    if result["source"] == "genius":
        print('\n✅ Found via Genius (as expected with our improvements)')
    elif result["source"] == "spotify_optimized":
        print('\n✅ Found via Spotify - checking if songwriter extraction is fixed')
        if result["writers"] != "Information not available":
            print('✅ Songwriter extraction is working!')
        else:
            print('❌ Songwriter extraction still has issues')
    else:
        print(f'\n⚠️ Unexpected source: {result["source"]}')

    print('\n' + '=' * 60)

if __name__ == "__main__":
    test_spotify_songwriter_fix() 