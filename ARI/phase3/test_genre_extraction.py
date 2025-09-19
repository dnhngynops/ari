#!/usr/bin/env python3
"""
Test Genre Extraction from Chartmetric
Testing multi-source genre classification approach
"""

import os
import sys
import json
import time

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from phase3.chartmetric_client import ChartmetricClient

def extract_artist_genres():
    """Extract genre data from Chartmetric for test artists"""
    
    print("🎵 TESTING GENRE EXTRACTION FROM CHARTMETRIC")
    print("=" * 60)
    print("Testing multi-source approach for precise A&R-grade genre classification")
    print()
    
    # Test artists representing different core genres
    # Starting with just one to avoid rate limits
    test_artists = [
        # "Morgan Wallen",      # Country (with crossover potential)
        "Lil Tecca",         # Hip-hop/Rap
        # "Benson Boone"       # Pop/Rock
    ]
    
    client = ChartmetricClient()
    
    for i, artist_name in enumerate(test_artists, 1):
        print(f"🎤 [{i}/{len(test_artists)}] ANALYZING: {artist_name}")
        print("-" * 40)
        
        try:
            # Search for the artist
            print(f"   🔍 Searching for: {artist_name}")
            artists = client.search_artist(artist_name, limit=5)
            
            if not artists:
                print(f"   ❌ No results found for {artist_name}")
                continue
            
            # Find the best match (usually first result)
            main_artist = artists[0]
            artist_id = main_artist['id']
            verified = main_artist.get('verified', False)
            
            print(f"   🎯 Found: {main_artist['name']} (ID: {artist_id})")
            print(f"   ✅ Verified: {verified}")
            
            # Add longer delay before metadata request
            print(f"   ⏳ Waiting 5 seconds to respect rate limits...")
            time.sleep(5)
            
            # Get detailed metadata
            print(f"   📊 Fetching detailed metadata...")
            metadata = client.get_artist_metadata(artist_id)
            
            if metadata and metadata.get('obj'):
                obj = metadata['obj']
                
                # Extract genre information
                genres = obj.get('genres', {})
                
                print(f"\n   📊 CHARTMETRIC GENRE CLASSIFICATION:")
                
                # Primary genre
                primary = genres.get('primary', {})
                if primary:
                    print(f"   🎵 Primary: {primary.get('name', 'N/A')} (ID: {primary.get('id', 'N/A')})")
                
                # Secondary genres
                secondary = genres.get('secondary', [])
                if secondary:
                    print(f"   🎭 Secondary genres ({len(secondary)}):")
                    for genre in secondary[:5]:  # Show top 5
                        print(f"      - {genre.get('name', 'N/A')} (ID: {genre.get('id', 'N/A')})")
                    if len(secondary) > 5:
                        print(f"      ... and {len(secondary) - 5} more")
                
                # Sub-genres
                sub = genres.get('sub', [])
                if sub:
                    print(f"   🎪 Sub-genres ({len(sub)}):")
                    for genre in sub[:3]:  # Show top 3
                        print(f"      - {genre.get('name', 'N/A')} (source: {genre.get('source', 'N/A')})")
                
                # Additional metadata
                print(f"\n   📈 ADDITIONAL METRICS:")
                print(f"   📱 Spotify followers: {obj.get('sp_followers', 'N/A'):,}" if obj.get('sp_followers') else "   📱 Spotify followers: N/A")
                print(f"   🌍 Country: {obj.get('country_code', 'N/A')}")
                print(f"   🏷️  ISNI: {obj.get('isni', 'N/A')}")
                
                # Calculate genre complexity score
                total_genres = 1 + len(secondary) + len(sub)  # primary + secondary + sub
                print(f"   🧮 Genre complexity: {total_genres} total classifications")
                
                # Show raw genre data for analysis
                print(f"\n   🔍 RAW GENRE DATA:")
                print(f"   {json.dumps(genres, indent=6)}")
                
            else:
                print(f"   ❌ Failed to get metadata for {artist_name}")
                
            print()
            
        except Exception as e:
            print(f"   ❌ Error processing {artist_name}: {e}")
            print()
    
    print("🎯 GENRE EXTRACTION ANALYSIS COMPLETE")
    print("=" * 60)
    print()
    print("💡 KEY INSIGHTS FOR A&R-GRADE CLASSIFICATION:")
    print("   📊 Chartmetric provides hierarchical genre data (primary/secondary/sub)")
    print("   🎵 Multiple genre sources (internal + Spotify)")
    print("   🔄 Need multi-source reasoning to handle edge cases")
    print("   ⚖️  Verification status affects reliability")
    print("   📈 Follower count indicates market positioning")
    print()
    print("🚀 NEXT STEPS:")
    print("   1. Add Spotify Genre API")
    print("   2. Add LastFM community tags") 
    print("   3. Build weighted reasoning system")
    print("   4. Handle genre evolution over time")
    print("   5. Test with remaining artists (Lil Tecca, Benson Boone)")

if __name__ == "__main__":
    extract_artist_genres() 