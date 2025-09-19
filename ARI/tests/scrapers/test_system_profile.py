#!/usr/bin/env python3
"""
Test System Chrome Profile
Quick test to see if your main Chrome profile works for Google login
"""

import sys
import time
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

def test_system_profile():
    """Test your actual Chrome profile"""
    print("🧪 TESTING YOUR ACTUAL CHROME PROFILE")
    print("🎯 This should have your Google login!")
    print("=" * 60)
    
    try:
        from core.utils.chrome_driver_manager import ChromeDriverManager, test_driver_health
        
        # Use your SYSTEM Chrome profile (not project profile)
        print("🔧 Creating ChromeDriverManager with SYSTEM profile...")
        manager = ChromeDriverManager(use_project_profile=False)  # Use system profile
        
        driver = manager.get_driver()
        if not driver:
            print("❌ Failed to create driver")
            return False
        
        print("✅ Driver created!")
        print(f"📊 Windows: {len(driver.window_handles)}")
        
        # Test health
        print("\n🔍 Testing Google login with your ACTUAL Chrome profile...")
        health = test_driver_health(driver)
        
        print(f"🔐 Spotify login: {'✅ LOGGED IN' if health['spotify_login'] else '❌ NOT LOGGED IN'}")
        print(f"🔐 Google login: {'✅ LOGGED IN' if health['google_login'] else '❌ NOT LOGGED IN'}")
        print(f"🔍 CAPTCHA resistance: {'✅ RESISTANT' if health['captcha_resistant'] else '❌ VULNERABLE'}")
        
        # Manual check
        print("\n" + "="*60)
        print("👀 MANUAL CHECK - Look at the browser:")
        print("   - Do you see your Google profile picture/name?")
        print("   - Is the search working without CAPTCHA?")
        print("   - Are you logged into Spotify?")
        print("="*60)
        
        input("Press Enter when you've checked the browser...")
        
        driver.quit()
        
        if health['google_login'] and health['spotify_login']:
            print("\n🎉 SUCCESS! Your system Chrome profile works!")
            print("💡 We should use this profile for all scraping")
            return True
        else:
            print("\n❌ Still having issues with system profile")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_system_profile() 