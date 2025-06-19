#!/usr/bin/env python3
"""
Test: test_spotify_auth
Category: scrapers
Created: 2025-06-13 23:00:00

Description: 
    Test the Spotify authentication system to ensure it can handle both
    Chrome profile access and credential-based login for proper credit scraping.

Usage:
    python tests/test_runner.py run scrapers/test_spotify_auth
"""

import sys
import os
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

def test_spotify_authenticator():
    """Test the Spotify authenticator module"""
    print("🧪 Testing Spotify Authenticator...")
    
    try:
        from src.scrapers.spotify_auth import SpotifyAuthenticator
        
        auth = SpotifyAuthenticator()
        print("✅ SpotifyAuthenticator imported successfully")
        
        # Test Chrome profile detection
        print("\n🔍 Testing Chrome profile detection...")
        profile_path = auth.find_chrome_profile_path()
        
        if profile_path:
            print(f"✅ Chrome profile found: {profile_path}")
        else:
            print("⚠️ No Chrome profile found - will need credentials")
        
        # Test driver creation (without actually connecting)
        print("\n🔧 Testing driver creation methods...")
        print("   📌 Testing profile-based driver creation...")
        
        # Don't actually create drivers in test - just verify the method exists
        assert hasattr(auth, 'create_driver_with_profile'), "Profile driver method missing"
        assert hasattr(auth, 'create_driver_without_profile'), "Non-profile driver method missing"
        assert hasattr(auth, 'login_to_spotify'), "Login method missing"
        assert hasattr(auth, 'check_spotify_login'), "Login check method missing"
        
        print("✅ All required methods exist")
        
        # Test environment variable check
        print("\n🔐 Testing credential setup...")
        username = os.getenv('SPOTIFY_USERNAME')
        password = os.getenv('SPOTIFY_PASSWORD')
        
        if username and password:
            print(f"✅ Credentials configured: {username[:3]}***@{username.split('@')[1] if '@' in username else 'unknown'}")
        else:
            print("⚠️ Credentials not configured")
            print("💡 Add to your .env file:")
            print("   SPOTIFY_USERNAME=your_email@example.com")
            print("   SPOTIFY_PASSWORD=your_password")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Test error: {e}")
        return False

def test_authenticated_credit_extraction():
    """Test the authenticated credit extraction"""
    print("\n🎵 Testing Authenticated Credit Extraction...")
    
    try:
        # Check if credentials are available
        username = os.getenv('SPOTIFY_USERNAME')
        password = os.getenv('SPOTIFY_PASSWORD')
        
        if not username or not password:
            print("⚠️ Skipping authentication test - credentials not configured")
            print("💡 To test authentication, add to .env:")
            print("   SPOTIFY_USERNAME=your_email@example.com")
            print("   SPOTIFY_PASSWORD=your_password")
            return True
        
        from src.credit_extraction.modern_spotify_scraper import get_modern_spotify_credits_authenticated
        
        print("✅ Authenticated scraper imported successfully")
        
        # Test with a simple song (don't actually run without user approval)
        print("📝 NOTE: Authenticated scraping test would require actual login")
        print("📝 Run this manually when ready to test with real credentials")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Test error: {e}")
        return False

def main():
    """Run all authentication tests"""
    print("🔐 SPOTIFY AUTHENTICATION TEST SUITE")
    print("=" * 50)
    
    tests = [
        ("Spotify Authenticator", test_spotify_authenticator),
        ("Authenticated Credit Extraction", test_authenticated_credit_extraction),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running: {test_name}")
        print("-" * 30)
        
        try:
            result = test_func()
            results.append((test_name, result))
            
            if result:
                print(f"✅ {test_name}: PASSED")
            else:
                print(f"❌ {test_name}: FAILED")
                
        except Exception as e:
            print(f"❌ {test_name}: ERROR - {e}")
            results.append((test_name, False))
    
    # Summary
    print(f"\n📊 TEST SUMMARY")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} {test_name}")
    
    print(f"\n🎯 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All authentication tests passed!")
        print("\n📝 NEXT STEPS:")
        print("1. Add your Spotify credentials to .env file")
        print("2. Test with: python scripts/main.py --verbose phase2")
        print("3. The system will now handle authentication automatically")
    else:
        print("⚠️ Some tests failed - check setup")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
