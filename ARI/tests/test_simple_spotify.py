#!/usr/bin/env python3
"""
Simple test for Spotify login using regular Chrome with profile
"""

import os
import time
import logging
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')

def find_chrome_profile_path():
    """Find the user's Chrome profile directory"""
    possible_paths = [
        "~/Library/Application Support/Google/Chrome",
        "~/Library/Application Support/Google/Chrome Beta", 
        "~/Library/Application Support/Google/Chrome Dev",
    ]
    
    for path in possible_paths:
        expanded_path = Path(path).expanduser()
        if expanded_path.exists():
            print(f"✅ Found Chrome profile at: {expanded_path}")
            return str(expanded_path)
    
    print("⚠️ Could not find Chrome profile directory")
    return None

def test_spotify_login():
    """Test Spotify login with regular Chrome using existing profile"""
    print("🧪 Testing Spotify Login with Regular Chrome + Profile")
    print("=" * 60)
    
    # Find Chrome profile
    profile_path = find_chrome_profile_path()
    
    # Configure Chrome (exactly like publisher finder that worked)
    chrome_options = Options()
    
    if profile_path:
        chrome_options.add_argument(f"--user-data-dir={profile_path}")
        chrome_options.add_argument("--profile-directory=Default")
        print("🔐 Using existing Chrome profile with login sessions")
    
    # Same options as working publisher finder
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    driver = None
    try:
        # Create driver
        print("🚀 Starting Chrome...")
        driver = webdriver.Chrome(options=chrome_options)
        driver.set_page_load_timeout(30)
        
        # Anti-detection (same as publisher finder)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        driver.execute_cdp_cmd('Network.setUserAgentOverride', {
            "userAgent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        })
        
        print("✅ Chrome started successfully!")
        
        # Test Spotify
        print("\n🎵 Testing Spotify access...")
        driver.get("https://open.spotify.com")
        time.sleep(5)
        
        # Check login status
        page_text = driver.find_element(By.TAG_NAME, "body").text.lower()
        
        if "log in" in page_text or "sign up" in page_text:
            print("❌ NOT logged into Spotify")
            print("💡 Please log into Spotify manually in your regular Chrome browser first")
            
            # Give user time to log in manually if they want
            print("\n⏳ You have 30 seconds to log in manually in this browser window...")
            time.sleep(30)
            
            # Check again
            driver.refresh()
            time.sleep(3)
            new_page_text = driver.find_element(By.TAG_NAME, "body").text.lower()
            
            if "log in" not in new_page_text:
                print("✅ Successfully logged in!")
            else:
                print("❌ Still not logged in")
        else:
            print("✅ Already logged into Spotify!")
            
        # Test search
        print("\n🔍 Testing search functionality...")
        search_url = "https://open.spotify.com/search/Anti-Hero%20Taylor%20Swift"
        driver.get(search_url)
        time.sleep(5)
        
        # Look for track results
        track_elements = driver.find_elements(By.CSS_SELECTOR, "a[href*='/track/']")
        print(f"🎵 Found {len(track_elements)} track elements")
        
        if track_elements:
            print("✅ Search functionality works!")
            print(f"🎵 First track: {track_elements[0].get_attribute('href')[:50]}...")
            
            # Test clicking on first track
            first_track_url = track_elements[0].get_attribute('href')
            driver.get(first_track_url)
            time.sleep(3)
            
            # Look for more button
            more_buttons = driver.find_elements(By.CSS_SELECTOR, "button[data-testid='more-button']")
            print(f"🔘 Found {len(more_buttons)} 'more' buttons")
            
            if more_buttons:
                print("✅ Can access track pages and find more button!")
                print("🎯 Ready for credit extraction!")
            else:
                print("❌ No 'more' button found - may need to be logged in")
        else:
            print("❌ No tracks found - may need to be logged in")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        
    finally:
        if driver:
            print(f"\n⏸️  Browser will stay open for 10 seconds for inspection...")
            time.sleep(10)
            driver.quit()
            print("✅ Closed browser")

if __name__ == "__main__":
    test_spotify_login() 