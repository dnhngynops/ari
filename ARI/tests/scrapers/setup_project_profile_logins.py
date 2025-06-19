#!/usr/bin/env python3
"""
Setup Project Profile with Logins
One-time setup to get Google and Spotify logged in to the project profile
"""

import sys
import time
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

def setup_project_profile_logins():
    """Set up logins in the project profile"""
    print("🎯 PROJECT PROFILE LOGIN SETUP")
    print("🎯 Goal: Get Google & Spotify logged in to our working profile")
    print("=" * 60)
    
    try:
        import undetected_chromedriver as uc
        
        # Use project profile (we know this works!)
        profile_path = project_root / "chrome_profiles" / "chrome_profile_ari"
        print(f"📁 Using project profile: {profile_path}")
        
        # Same setup that worked in our debug
        options = uc.ChromeOptions()
        options.add_argument(f"--user-data-dir={profile_path}")
        options.add_argument("--profile-directory=Default")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        # Different port
        import random
        port = random.randint(9700, 9800)
        options.add_argument(f"--remote-debugging-port={port}")
        
        print(f"🔧 Creating Chrome with project profile (port {port})...")
        driver = uc.Chrome(options=options, version_main=None)
        
        print("✅ Chrome opened!")
        print("\n" + "="*60)
        print("📋 MANUAL SETUP STEPS")
        print("="*60)
        print("Follow these steps in the Chrome window that just opened:")
        print("")
        
        # Step 1: Google Login
        print("🔥 STEP 1: Google Login")
        print("-" * 30)
        print("1. I'll navigate to Google for you...")
        
        driver.get("https://accounts.google.com/signin")
        time.sleep(3)
        
        print("2. ✅ Now LOG INTO your Google account in the browser")
        print("3. ✅ Make sure you see your profile picture/name")
        print("4. ✅ Test a search to make sure no CAPTCHA")
        print("")
        
        input("Press Enter when you've completed Google login...")
        
        # Test Google login
        print("\n🔍 Testing Google login...")
        driver.get("https://www.google.com")
        time.sleep(3)
        
        page_source = driver.page_source.lower()
        if "sign in" not in page_source and len(page_source) > 5000:
            print("✅ Google login appears successful!")
        else:
            print("⚠️  Google login may not be complete")
        
        # Step 2: Spotify Login
        print("\n🔥 STEP 2: Spotify Login")
        print("-" * 30)
        print("1. I'll navigate to Spotify for you...")
        
        driver.get("https://open.spotify.com")
        time.sleep(4)
        
        print("2. ✅ Now LOG INTO your Spotify account in the browser")
        print("3. ✅ Make sure you see 'Your Library' or your profile")
        print("")
        
        input("Press Enter when you've completed Spotify login...")
        
        # Test Spotify login
        print("\n🔍 Testing Spotify login...")
        page_source = driver.page_source.lower()
        if "your library" in page_source or "recently played" in page_source:
            print("✅ Spotify login appears successful!")
        else:
            print("⚠️  Spotify login may not be complete")
        
        # Step 3: Test a Spotify search
        print("\n🔥 STEP 3: Test Spotify Functionality")
        print("-" * 30)
        print("1. Testing search and credits access...")
        
        driver.get("https://open.spotify.com/search/anti-hero%20taylor%20swift")
        time.sleep(4)
        
        from selenium.webdriver.common.by import By
        track_elements = driver.find_elements(By.CSS_SELECTOR, "a[href*='/track/']")
        
        if track_elements:
            print("✅ Spotify search working!")
            
            # Test track page
            track_url = track_elements[0].get_attribute('href')
            driver.get(track_url)
            time.sleep(3)
            
            more_buttons = driver.find_elements(By.CSS_SELECTOR, "button[data-testid='more-button']")
            if more_buttons:
                print("✅ Track pages accessible!")
                print("✅ Should be able to access credits!")
            else:
                print("⚠️  Track functionality may be limited")
        else:
            print("⚠️  Spotify search may not be working properly")
        
        print("\n" + "="*60)
        print("🎉 SETUP COMPLETE!")
        print("="*60)
        print("✅ Project profile should now have:")
        print("   - Google login (no CAPTCHA)")
        print("   - Spotify login (access to credits)")
        print("   - Persistent sessions")
        print("")
        print("💡 These logins should persist for future automation!")
        print("🔧 You can now close this browser")
        
        input("Press Enter to close the browser...")
        driver.quit()
        
        return True
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        return False

def main():
    print("🔧 ONE-TIME PROJECT PROFILE SETUP")
    print("🎯 This will get your project profile logged into Google & Spotify")
    print("💡 You only need to do this once!")
    print("=" * 80)
    
    proceed = input("Ready to proceed? (y/n): ").lower().strip()
    if proceed != 'y':
        print("Setup cancelled.")
        return 0
    
    success = setup_project_profile_logins()
    
    if success:
        print("\n🎉 SUCCESS! Your project profile is now set up!")
        print("✅ You can now use ChromeDriverManager(use_project_profile=True)")
        print("✅ And you'll have Google + Spotify login sessions!")
        return 0
    else:
        print("\n❌ Setup failed. You may need to try again.")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 