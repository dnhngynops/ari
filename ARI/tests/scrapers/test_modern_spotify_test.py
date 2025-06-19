#!/usr/bin/env python3
"""
Test: modern_spotify_test
Category: scrapers
Created: 2025-06-13 22:40:00

Description: 
    Test the modern Spotify credit scraper with updated selectors
    that work with the current 2025 Spotify HTML structure.

Usage:
    python tests/test_runner.py run scrapers/modern_spotify_test
"""

import sys
import time
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

def test_modern_spotify_extractor():
    """Test the modern Spotify credit extractor."""
    print("🧪 Testing Modern Spotify Credit Extractor...")
    
    try:
        from src.credit_extraction.modern_spotify_scraper import get_modern_spotify_credits
        from src.credit_extraction.fixed_production_credit_aggregator import ImprovedSpotifySearcher
        
        # Create driver
        searcher = ImprovedSpotifySearcher()
        driver = searcher.get_driver()
        
        if not driver:
            print("❌ Could not create driver")
            return False
        
        # Test with Anti-Hero by Taylor Swift (we know this has credits)
        test_track_url = "https://open.spotify.com/track/0V3wPSX9ygBnCm8psDIegu"
        
        print(f"🎵 Testing with track: {test_track_url}")
        
        # Use our modern extractor
        result = get_modern_spotify_credits(driver, test_track_url)
        
        print(f"\n📊 MODERN EXTRACTOR RESULTS:")
        print(f"   Writers: {result.get('writers', 'N/A')}")
        print(f"   Producers: {result.get('producers', 'N/A')}")
        print(f"   Source: {result.get('source', 'N/A')}")
        
        if 'error' in result:
            print(f"   Error: {result['error']}")
        
        # Check if we got actual credits (not just "Information not available")
        writers_found = result.get('writers', '') != 'Information not available'
        producers_found = result.get('producers', '') != 'Information not available'
        
        success = writers_found or producers_found
        
        if success:
            print("✅ Modern extractor successfully found credits!")
            
            # Validate the results make sense
            if writers_found:
                writers = result['writers']
                if 'Taylor Swift' in writers or 'Jack Antonoff' in writers:
                    print("✅ Found expected writers for Anti-Hero!")
                else:
                    print(f"⚠️  Unexpected writers: {writers}")
            
            if producers_found:
                producers = result['producers']
                if 'Jack Antonoff' in producers or 'Taylor Swift' in producers:
                    print("✅ Found expected producers for Anti-Hero!")
                else:
                    print(f"⚠️  Unexpected producers: {producers}")
        else:
            print("❌ Modern extractor failed to find credits")
            success = False
        
        # Clean up
        driver.quit()
        print("🧹 Driver closed")
        
        return success
        
    except Exception as e:
        print(f"❌ Error during modern extractor test: {e}")
        import traceback
        traceback.print_exc()
        
        # Clean up driver if it exists
        try:
            if 'driver' in locals() and driver:
                driver.quit()
        except:
            pass
        
        return False

def test_comparison_with_old_extractor():
    """Compare modern vs old extractor performance."""
    print("\n🧪 Comparing Modern vs Old Extractor Performance...")
    
    try:
        from src.credit_extraction.modern_spotify_scraper import get_modern_spotify_credits
        from src.credit_extraction.fixed_production_credit_aggregator import ImprovedSpotifySearcher
        
        # Create driver
        searcher = ImprovedSpotifySearcher()
        driver = searcher.get_driver()
        
        if not driver:
            print("❌ Could not create driver")
            return False
        
        test_track_url = "https://open.spotify.com/track/0V3wPSX9ygBnCm8psDIegu"
        
        print("🔄 Testing old extractor method...")
        
        # Test old method (search_song_credits from ImprovedSpotifySearcher)
        old_result = searcher.search_song_credits("Anti-Hero", "Taylor Swift")
        
        print(f"\n📊 OLD EXTRACTOR RESULTS:")
        print(f"   Writers: {old_result.get('writers', 'N/A')}")
        print(f"   Producers: {old_result.get('producers', 'N/A')}")
        print(f"   Source: {old_result.get('source', 'N/A')}")
        if 'error' in old_result:
            print(f"   Error: {old_result['error']}")
        
        print("\n🆕 Testing modern extractor method...")
        
        # Test new method
        new_result = get_modern_spotify_credits(driver, test_track_url)
        
        print(f"\n📊 NEW EXTRACTOR RESULTS:")
        print(f"   Writers: {new_result.get('writers', 'N/A')}")
        print(f"   Producers: {new_result.get('producers', 'N/A')}")
        print(f"   Source: {new_result.get('source', 'N/A')}")
        if 'error' in new_result:
            print(f"   Error: {new_result['error']}")
        
        # Compare results
        print(f"\n🔍 COMPARISON:")
        
        old_success = (old_result.get('writers', '') != 'Information not available' or 
                      old_result.get('producers', '') != 'Information not available')
        new_success = (new_result.get('writers', '') != 'Information not available' or 
                      new_result.get('producers', '') != 'Information not available')
        
        print(f"   Old Extractor Success: {'✅' if old_success else '❌'}")
        print(f"   New Extractor Success: {'✅' if new_success else '❌'}")
        
        if new_success and not old_success:
            print("🎉 NEW EXTRACTOR WINS! Fixed the Selenium issue!")
        elif old_success and not new_success:
            print("⚠️  Old extractor still working, new needs debugging")
        elif both_success := (old_success and new_success):
            print("✅ Both extractors work - can choose best one")
        else:
            print("❌ Both extractors failed - need further investigation")
        
        # Clean up
        driver.quit()
        print("🧹 Driver closed")
        
        # Return True if new extractor is better or equal
        return new_success
        
    except Exception as e:
        print(f"❌ Error during comparison test: {e}")
        import traceback
        traceback.print_exc()
        
        # Clean up driver if it exists
        try:
            if 'driver' in locals() and driver:
                driver.quit()
        except:
            pass
        
        return False

def main():
    """Run the modern Spotify scraper tests."""
    print("🧪 Testing Modern Spotify Credit Scraper")
    print("=" * 50)
    
    try:
        # Test 1: Modern extractor functionality
        print("\n" + "="*50)
        print("TEST 1: Modern Extractor Functionality")
        print("="*50)
        
        modern_test = test_modern_spotify_extractor()
        
        if modern_test:
            print("\n✅ Modern extractor test passed!")
        else:
            print("\n❌ Modern extractor test failed!")
        
        # Test 2: Comparison with old extractor
        print("\n" + "="*50)
        print("TEST 2: Modern vs Old Extractor Comparison")
        print("="*50)
        
        comparison_test = test_comparison_with_old_extractor()
        
        if comparison_test:
            print("\n✅ Modern extractor performs well!")
        else:
            print("\n❌ Modern extractor needs improvement!")
        
        # Overall result
        overall_success = modern_test
        
        if overall_success:
            print("\n🎉 Modern Spotify scraper is working!")
            print("\n📋 Next Steps:")
            print("1. Integrate modern scraper into main credit aggregator")
            print("2. Update Phase 2 to use new scraper")
            print("3. Test with multiple songs")
            return 0
        else:
            print("\n❌ Modern scraper needs more work")
            return 1
            
    except Exception as e:
        print(f"❌ Test error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
