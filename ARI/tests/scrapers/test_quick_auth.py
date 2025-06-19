#!/usr/bin/env python3
"""
Quick Authentication Test - Just validates setup without browser launch
"""

import os
import sys
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

from src.scrapers.spotify_auth import SpotifyAuthenticator
from dotenv import load_dotenv

# Load environment variables
load_dotenv(project_root / "config" / ".env")

def quick_auth_test():
    """Quick test of authentication setup."""
    print("⚡ Quick Authentication Setup Test")
    print("=" * 40)
    
    # Test 1: Environment Variables
    print("\n🔧 Checking environment variables...")
    username = os.getenv('SPOTIFY_USERNAME')
    password = os.getenv('SPOTIFY_PASSWORD')
    
    if username and password:
        print(f"✅ SPOTIFY_USERNAME: {username[:3]}***@{username.split('@')[-1] if '@' in username else '***'}")
        print(f"✅ SPOTIFY_PASSWORD: {'*' * len(password)}")
    else:
        print("❌ Missing Spotify credentials")
        return False
    
    # Test 2: Chrome Profile Detection
    print("\n🔍 Checking Chrome profile...")
    try:
        auth = SpotifyAuthenticator()
        profile_path = auth.find_chrome_profile_path()
        
        if profile_path:
            print(f"✅ Chrome profile found: {profile_path}")
        else:
            print("⚠️ No Chrome profile - will use credential login")
    except Exception as e:
        print(f"❌ Error checking Chrome profile: {e}")
        return False
    
    # Test 3: Import Dependencies
    print("\n📦 Checking dependencies...")
    try:
        import undetected_chromedriver as uc
        print("✅ undetected_chromedriver imported")
        
        from selenium import webdriver
        print("✅ selenium imported")
        
        from src.credit_extraction.modern_spotify_scraper import ModernSpotifyCreditsExtractor
        print("✅ Modern scraper imported")
        
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        return False
    
    print("\n🎉 Quick setup test passed! Ready for full testing.")
    return True

if __name__ == "__main__":
    success = quick_auth_test()
    sys.exit(0 if success else 1) 