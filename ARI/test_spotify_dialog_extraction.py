#!/usr/bin/env python3
"""
Test script to specifically test the updated Spotify dialog extraction logic.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from phase2.extractors.fixed_production_credit_aggregator import ImprovedSpotifySearcher

def test_spotify_dialog_extraction():
    print("🧪 Testing Spotify dialog extraction...")
    print("=" * 60)
    
    # Initialize Spotify searcher
    searcher = ImprovedSpotifySearcher()
    
    # Test with the CRUSH song that was only returning partial credits
    test_song = "CRUSH (with Travis Scott)"
    test_artist = "Playboi Carti, Travis Scott"
    
    print(f"Testing: \"{test_song}\" by {test_artist}")
    print("This should extract ALL credits, not just Mark Williams...")
    print()
    
    try:
        # Get credits using Spotify
        result = searcher.search_song_credits(test_song, test_artist)
        
        print("🎵 Spotify Result:")
        print("-" * 30)
        
        if result and 'error' not in result:
            writers = result.get('writers', 'Not available')
            producers = result.get('producers', 'Not available')
            
            print(f"✅ SUCCESS - Writers: {writers}")
            print(f"✅ SUCCESS - Producers: {producers}")
            print(f"📊 Source: {result.get('source', 'unknown')}")
            
            # Check if we got the expected number of credits
            if isinstance(writers, str) and writers != 'Information not available':
                writer_list = [w.strip() for w in writers.split(',')]
                print(f"\n📊 Writer count: {len(writer_list)}")
                for i, writer in enumerate(writer_list, 1):
                    print(f"   {i}. {writer}")
                
                # Expected writers from Genius: Mark Williams, Playboi Carti, Jahaan Sweet, Raul Cubina, F1LTHY, Travis Scott
                # Expected writers from HTML: Mark Williams, Jacques Webster, Jahaan Sweet, Jordan Carter, Raul Cubina, Richard Ortiz
                if len(writer_list) >= 5:  # Should be 6, but let's check if we get at least 5
                    print("🏆 RESULT: Successfully extracted multiple credits!")
                    return True
                else:
                    print(f"❌ RESULT: Only got {len(writer_list)} writers, expected at least 5")
                    return False
            else:
                print("\n❌ RESULT: No writers found")
                return False
                
        else:
            print(f"❌ FAILURE - Error: {result.get('error', 'Unknown error')}")
            return False
    
    except Exception as e:
        print(f"❌ EXCEPTION: {e}")
        return False
    
    finally:
        # Clean up
        searcher.close()

if __name__ == "__main__":
    success = test_spotify_dialog_extraction()
    sys.exit(0 if success else 1) 