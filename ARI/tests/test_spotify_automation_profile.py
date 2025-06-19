#!/usr/bin/env python3
"""
Test Spotify login using dedicated automation profile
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

def test_spotify_automation_profile():
    """Test Spotify login with dedicated automation profile"""
    print("🧪 Testing Spotify Login with Dedicated Automation Profile")
    print("=" * 70)
    
    # Create dedicated automation profile directory
    home_dir = os.path.expanduser("~")
    automation_profile = f"{home_dir}/.spotify_automation_profile"
    
    print(f"📁 Using automation profile: {automation_profile}")
    
    # Configure Chrome with dedicated profile
    chrome_options = Options()
    chrome_options.add_argument(f"--user-data-dir={automation_profile}")
    chrome_options.add_argument("--profile-directory=Default")
    
    # Same anti-detection options as working publisher finder
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    # DON'T use headless so you can interact
    print("🔐 Will open browser window for manual login if needed")
    
    driver = None
    try:
        # Create driver
        print("🚀 Starting Chrome with automation profile...")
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
            print("❌ NOT logged into Spotify in automation profile")
            print("💡 Please log into Spotify manually in the browser window that opened")
            print("🔑 This login will be saved for future automation runs")
            
            # Give user time to log in manually
            print("\n⏳ Take your time to log into Spotify in the browser window...")
            print("⌨️  Press Enter here AFTER you've logged into Spotify")
            input("   Waiting for login completion... ")
            
            # Check again after manual login
            print("🔄 Refreshing to check login status...")
            driver.refresh()
            time.sleep(3)
            new_page_text = driver.find_element(By.TAG_NAME, "body").text.lower()
            
            if "log in" not in new_page_text and "sign up" not in new_page_text:
                print("✅ Successfully logged in! Profile saved for future use")
                login_successful = True
            else:
                print("❌ Still not logged in - please try again")
                login_successful = False
        else:
            print("✅ Already logged into Spotify in automation profile!")
            login_successful = True
            
        if login_successful:
            # Test search functionality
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
                    
                    # Test clicking the more button
                    print("\n🔍 Testing more button click...")
                    more_button = more_buttons[0]
                    driver.execute_script("arguments[0].click();", more_button)
                    time.sleep(3)
                    
                    # Look for credits option
                    body_text = driver.find_element(By.TAG_NAME, "body").text
                    if "view credits" in body_text.lower() or "show credits" in body_text.lower():
                        print("✅ Found credits option in dropdown!")
                        print("🏆 FULL FUNCTIONALITY CONFIRMED!")
                    else:
                        print("⚠️ Credits option not found - but basic functionality works")
                        print("📝 Available options:", [elem.text for elem in driver.find_elements(By.CSS_SELECTOR, "[role='menuitem']")])
                else:
                    print("❌ No 'more' button found")
            else:
                print("❌ No tracks found in search")
        else:
            print("❌ Cannot test functionality without login")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        
    finally:
        if driver:
            print(f"\n⏸️  Browser will stay open for 10 seconds...")
            print(f"📁 Profile saved at: {automation_profile}")
            time.sleep(10)
            driver.quit()
            print("✅ Closed browser")

if __name__ == "__main__":
    test_spotify_automation_profile() 