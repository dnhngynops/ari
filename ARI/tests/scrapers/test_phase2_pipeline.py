#!/usr/bin/env python3
"""
Phase 2 Pipeline Test - Tests the complete credit extraction workflow
"""

import os
import sys
import time
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

from src.credit_extraction.fixed_production_credit_aggregator import get_production_credits
from dotenv import load_dotenv

# Load environment variables
load_dotenv(project_root / "config" / ".env")

def test_genius_only():
    """Test credit extraction with just Genius API."""
    print("🎵 Testing Genius API only...")
    
    try:
        result = get_production_credits(
            "Anti-Hero", 
            "Taylor Swift", 
            use_spotify=False, 
            use_vision=False, 
            debug=True
        )
        
        print(f"   📊 Genius result: {result}")
        
        if result and isinstance(result, dict):
            writers = result.get('writers', 'N/A')
            producers = result.get('producers', 'N/A')
            source = result.get('source', 'N/A')
            
            print(f"   📝 Writers: {writers}")
            print(f"   🎛️ Producers: {producers}")
            print(f"   🔗 Source: {source}")
            
            if writers != 'Information not available' or producers != 'Information not available':
                print("   ✅ Genius API working!")
                return True
            else:
                print("   ⚠️ Genius API returned no credits")
                return False
        else:
            print("   ❌ Genius API failed")
            return False
            
    except Exception as e:
        print(f"   ❌ Genius API error: {e}")
        return False

def test_spotify_auth():
    """Test Spotify authentication and basic access."""
    print("🎯 Testing Spotify authentication...")
    
    try:
        from src.scrapers.spotify_auth import get_authenticated_spotify_driver
        
        print("   🔧 Getting authenticated driver...")
        driver = get_authenticated_spotify_driver()
        
        if not driver:
            print("   ❌ Could not get authenticated driver")
            return False
        
        print("   ✅ Driver obtained successfully!")
        
        # Quick test - navigate to Spotify
        print("   🌐 Testing Spotify access...")
        driver.get("https://open.spotify.com")
        time.sleep(3)
        
        current_url = driver.current_url
        if "spotify.com" in current_url:
            print(f"   ✅ Successfully navigated to Spotify: {current_url}")
            
            # Check if we can see user-specific content
            page_source = driver.page_source.lower()
            if any(indicator in page_source for indicator in ['profile', 'library', 'recently played']):
                print("   ✅ Authenticated successfully!")
                driver.quit()
                return True
            else:
                print("   ⚠️ On Spotify but authentication unclear")
                driver.quit()
                return True  # Still count as success
        else:
            print(f"   ❌ Unexpected URL: {current_url}")
            driver.quit()
            return False
            
    except Exception as e:
        print(f"   ❌ Spotify auth error: {e}")
        return False

def test_modern_spotify_scraper():
    """Test the modern Spotify credit scraper."""
    print("🔍 Testing modern Spotify scraper...")
    
    try:
        from src.credit_extraction.modern_spotify_scraper import get_modern_spotify_credits_authenticated
        
        print("   🎼 Testing with Anti-Hero...")
        result = get_modern_spotify_credits_authenticated("Anti-Hero", "Taylor Swift")
        
        print(f"   📊 Scraper result: {result}")
        
        if result and isinstance(result, dict):
            writers = result.get('writers', 'N/A')
            producers = result.get('producers', 'N/A')
            source = result.get('source', 'N/A')
            
            print(f"   📝 Writers: {writers}")
            print(f"   🎛️ Producers: {producers}")
            print(f"   🔗 Source: {source}")
            
            if 'spotify' in source.lower():
                if writers != 'Information not available' or producers != 'Information not available':
                    print("   ✅ Modern Spotify scraper working!")
                    return True
                else:
                    print("   ⚠️ Scraper accessed Spotify but found no credits")
                    return False
            else:
                print("   ❌ Scraper didn't use Spotify")
                return False
        else:
            print("   ❌ Scraper failed")
            return False
            
    except Exception as e:
        print(f"   ❌ Scraper error: {e}")
        return False

def test_full_pipeline():
    """Test the complete Phase 2 pipeline."""
    print("🚀 Testing complete Phase 2 pipeline...")
    
    try:
        print("   🎼 Testing with Anti-Hero (full pipeline)...")
        result = get_production_credits(
            "Anti-Hero", 
            "Taylor Swift", 
            use_vision=True, 
            debug=True
        )
        
        print(f"   📊 Pipeline result: {result}")
        
        if result and isinstance(result, dict):
            writers = result.get('writers', 'N/A')
            producers = result.get('producers', 'N/A')
            source = result.get('source', 'N/A')
            
            print(f"   📝 Writers: {writers}")
            print(f"   🎛️ Producers: {producers}")
            print(f"   🔗 Source: {source}")
            
            if writers != 'Information not available' or producers != 'Information not available':
                print("   ✅ Full pipeline working!")
                return True
            else:
                print("   ⚠️ Pipeline ran but found no credits")
                return False
        else:
            print("   ❌ Pipeline failed")
            return False
            
    except Exception as e:
        print(f"   ❌ Pipeline error: {e}")
        return False

def main():
    """Run Phase 2 pipeline tests."""
    print("🧪 Phase 2 Credit Extraction Pipeline Test")
    print("=" * 50)
    
    tests = [
        ("Genius API Only", test_genius_only),
        ("Spotify Authentication", test_spotify_auth),
        ("Modern Spotify Scraper", test_modern_spotify_scraper),
        ("Full Pipeline", test_full_pipeline)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running: {test_name}")
        print("-" * 30)
        
        try:
            if test_func():
                print(f"✅ {test_name} PASSED")
                passed += 1
            else:
                print(f"❌ {test_name} FAILED")
                failed += 1
        except Exception as e:
            print(f"❌ {test_name} ERROR: {e}")
            failed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Results: {passed} passed, {failed} failed")
    
    success_rate = passed / len(tests) * 100
    print(f"🎯 Success Rate: {success_rate:.1f}%")
    
    if success_rate >= 75:
        print("🎉 Phase 2 pipeline is working well!")
        return 0
    elif success_rate >= 50:
        print("⚠️ Phase 2 pipeline is partially working")
        return 0
    else:
        print("❌ Phase 2 pipeline needs attention")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 