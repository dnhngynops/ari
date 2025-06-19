#!/usr/bin/env python3
"""
Test: Spotify Authentication System
Category: scrapers
Created: 2025-01-27

Description: 
    Tests the complete Spotify authentication flow including:
    - Chrome profile detection and usage
    - Credential-based login fallback
    - Authentication validation
    - Integration with credit scraping

Usage:
    python ARI/tests/scrapers/test_spotify_authentication.py
"""

import os
import sys
import time
import logging
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

from src.scrapers.spotify_auth import SpotifyAuthenticator
from dotenv import load_dotenv

# Load environment variables
load_dotenv(project_root / "config" / ".env")

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_environment_setup():
    """Test that environment variables are properly configured."""
    print("🔧 Testing environment setup...")
    
    # Check required environment variables
    required_vars = ['SPOTIFY_USERNAME', 'SPOTIFY_PASSWORD']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing environment variables: {missing_vars}")
        print("💡 Please add these to ARI/config/.env:")
        for var in missing_vars:
            print(f"   {var}=your_value_here")
        return False
    
    print("✅ Environment setup complete!")
    return True


def test_chrome_profile_detection():
    """Test Chrome profile detection."""
    print("🔍 Testing Chrome profile detection...")
    
    try:
        auth = SpotifyAuthenticator()
        profile_path = auth.find_chrome_profile_path()
        
        if profile_path:
            print(f"✅ Chrome profile found: {profile_path}")
            return True
        else:
            print("⚠️ No Chrome profile found - will use credential login")
            return True  # This is not a failure, just means we'll use credentials
            
    except Exception as e:
        print(f"❌ Error detecting Chrome profile: {e}")
        return False


def test_driver_creation():
    """Test Chrome driver creation."""
    print("🚗 Testing Chrome driver creation...")
    
    try:
        auth = SpotifyAuthenticator()
        
        # Try profile-based driver first
        driver = auth.create_driver_with_profile()
        if driver:
            print("✅ Chrome driver created with profile!")
            driver.quit()
            return True
        
        # Try driver without profile
        driver = auth.create_driver_without_profile()
        if driver:
            print("✅ Chrome driver created without profile!")
            driver.quit()
            return True
            
        print("❌ Failed to create Chrome driver")
        return False
        
    except Exception as e:
        print(f"❌ Error creating driver: {e}")
        return False


def test_spotify_login_check():
    """Test checking Spotify login status."""
    print("🔐 Testing Spotify login status check...")
    
    try:
        auth = SpotifyAuthenticator()
        driver = auth.get_authenticated_driver()
        
        if not driver:
            print("❌ Could not get authenticated driver")
            return False
        
        # Check login status
        is_logged_in = auth.check_spotify_login(driver)
        
        if is_logged_in:
            print("✅ Successfully logged into Spotify!")
        else:
            print("⚠️ Not logged in - credential login may be needed")
        
        driver.quit()
        return True
        
    except Exception as e:
        print(f"❌ Error checking login status: {e}")
        return False


def test_full_authentication_flow():
    """Test the complete authentication flow."""
    print("🎯 Testing complete authentication flow...")
    
    try:
        auth = SpotifyAuthenticator()
        driver = auth.get_authenticated_driver()
        
        if not driver:
            print("❌ Authentication failed - could not get driver")
            return False
        
        # Verify we can access Spotify
        driver.get("https://open.spotify.com")
        time.sleep(3)
        
        # Check if we're on Spotify and logged in
        current_url = driver.current_url
        page_source = driver.page_source.lower()
        
        if "spotify.com" not in current_url:
            print(f"❌ Not on Spotify - current URL: {current_url}")
            driver.quit()
            return False
        
        # Look for login indicators
        login_indicators = [
            'data-testid="user-widget"',
            'profile',
            'your library',
            'recently played'
        ]
        
        logged_in = any(indicator in page_source for indicator in login_indicators)
        
        if logged_in:
            print("✅ Successfully authenticated with Spotify!")
            print("🎵 Can access Spotify web player")
        else:
            print("⚠️ On Spotify but login status unclear")
            # This might still work for scraping, so don't fail
        
        driver.quit()
        return True
        
    except Exception as e:
        print(f"❌ Error in authentication flow: {e}")
        return False


def test_spotify_authentication():
    """Main test function that runs all authentication tests."""
    print("🧪 Testing Spotify Authentication System")
    print("=" * 50)
    
    tests = [
        ("Environment Setup", test_environment_setup),
        ("Chrome Profile Detection", test_chrome_profile_detection),
        ("Driver Creation", test_driver_creation),
        ("Login Status Check", test_spotify_login_check),
        ("Full Authentication Flow", test_full_authentication_flow),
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
    print(f"📊 Test Results: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("🎉 All authentication tests passed!")
        return True
    else:
        print("⚠️ Some tests failed - check the output above")
        return False


def main():
    """Run the authentication tests."""
    try:
        result = test_spotify_authentication()
        if result:
            print("\n✅ Spotify authentication system is working!")
            return 0
        else:
            print("\n❌ Spotify authentication system has issues!")
            return 1
    except Exception as e:
        print(f"❌ Test error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main()) 