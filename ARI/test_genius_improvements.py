#!/usr/bin/env python3
"""
Test improved Genius search for songs with featuring information
"""

import os
import sys
from phase2.extractors.fixed_production_credit_aggregator import GeniusSearcher

def test_genius_improvements():
    print('🧪 Testing improved Genius search for CRUSH...')
    print('=' * 60)

    genius_token = os.getenv('GENIUS_ACCESS_TOKEN')
    if not genius_token:
        print('❌ No GENIUS_ACCESS_TOKEN found')
        return
        
    searcher = GeniusSearcher(genius_token)

    # Test the problematic song
    title = 'CRUSH (with Travis Scott)'
    artist = 'Playboi Carti, Travis Scott'

    print(f'Original: "{title}" by {artist}')
    print()

    # Show the cleaning process
    cleaned = searcher.clean_title_for_search(title)
    print(f'Cleaned title: "{cleaned}"')

    # Show the search queries
    queries = searcher.generate_search_queries(title, artist)
    print(f'Search queries generated ({len(queries)} total):')
    for i, query in enumerate(queries, 1):
        print(f'  {i}. "{query}"')

    print()

    # Test the actual search
    print('🔍 Searching Genius...')
    result = searcher.search_song(title, artist)
    if result:
        print('✅ SUCCESS! Found on Genius:')
        print(f'   Source: {result["source"]}')
        print(f'   Writers: {result["writers"]}')
        print(f'   Producers: {result["producers"]}')
    else:
        print('❌ Still not found on Genius')

    print('\n' + '=' * 60)
    
    # Test another example
    print('\n🧪 Testing another song with featuring info...')
    title2 = 'Mo Chicken (feat. French Montana)'
    artist2 = 'BossMan Dlow, French Montana'
    
    print(f'Original: "{title2}" by {artist2}')
    cleaned2 = searcher.clean_title_for_search(title2)
    print(f'Cleaned title: "{cleaned2}"')
    
    result2 = searcher.search_song(title2, artist2)
    if result2:
        print('✅ SUCCESS! Found on Genius')
    else:
        print('❌ Not found on Genius')

if __name__ == "__main__":
    test_genius_improvements() 