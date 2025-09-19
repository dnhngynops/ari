#!/usr/bin/env python3
"""
Test: selenium_credit_scraper
Category: scrapers
Created: 2025-06-13 22:31:00

Description: 
    PERFECT test script for Selenium Chrome driver with single authenticated window.
    This script will help identify exactly what's working and what needs fixing.

Usage:
    python tests/scrapers/test_selenium_credit_scraper.py
"""

import sys
import time
import psutil
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))


def count_chrome_processes():
    """Count how many Chrome processes are currently running"""
    chrome_count = 0
    try:
        for proc in psutil.process_iter(['pid', 'name']):
            if proc.info['name'] and 'chrome' in proc.info['name'].lower():
                chrome_count += 1
    except:
        pass
    return chrome_count


def test_chrome_driver_creation():
    """Test Chrome driver creation - the most comprehensive test possible"""
    print("🧪 COMPREHENSIVE Chrome Driver Test")
    print("=" * 60)
    
    # Step 1: Check initial state
    initial_chrome_count = count_chrome_processes()
    print(f"📊 Initial Chrome processes: {initial_chrome_count}")
    
    try:
        from core.utils.chrome_driver_manager import ChromeDriverManager, test_driver_health
        
        print("\n🔧 Creating ChromeDriverManager...")
        manager = ChromeDriverManager(use_project_profile=True)  # Use project profile (this works!)
        print("✅ ChromeDriverManager created successfully!")
        
        # Step 2: Test driver creation
        print("\n🔧 Creating Chrome driver...")
        driver = manager.get_driver()
        
        if not driver:
            print("❌ Failed to create Chrome driver!")
            return False
        
        print("✅ Chrome driver created!")
        
        # Step 3: Check how many Chrome processes are now running
        after_creation_count = count_chrome_processes()
        new_processes = after_creation_count - initial_chrome_count
        print(f"📊 Chrome processes after creation: {after_creation_count} (+{new_processes})")
        
        # Step 4: Check how many browser windows are open
        try:
            all_handles = driver.window_handles
            print(f"📊 Number of browser windows: {len(all_handles)}")
            
            if len(all_handles) == 1:
                print("✅ PERFECT! Only 1 browser window (this is what we want)")
            else:
                print(f"❌ PROBLEM: {len(all_handles)} windows open - this causes issues!")
                for i, handle in enumerate(all_handles):
                    driver.switch_to.window(handle)
                    print(f"   Window {i+1}: {driver.current_url}")
                    
        except Exception as e:
            print(f"❌ Error checking windows: {e}")
            return False
        
        # Step 5: Test Spotify navigation and login
        print("\n🌐 Testing Spotify login...")
        driver.get("https://open.spotify.com")
        time.sleep(5)
        
        current_url = driver.current_url
        print(f"📍 Spotify URL: {current_url}")
        
        if "spotify.com" not in current_url:
            print("❌ Failed to navigate to Spotify")
            return False
        
        # Step 6-8: Use centralized health check
        print("\n🔍 Running comprehensive driver health check...")
        print("💡 WATCH THE BROWSER - we'll tell you what we detect vs what you see")
        
        health = test_driver_health(driver)
        
        login_status = health['spotify_login']
        google_logged_in = health['google_login']
        captcha_resistant = health['captcha_resistant']
        
        print(f"🔐 Spotify login: {'✅ LOGGED IN' if login_status else '❌ NOT LOGGED IN'}")
        print(f"🔐 Google login: {'✅ LOGGED IN' if google_logged_in else '❌ NOT LOGGED IN'}")
        print(f"🔍 CAPTCHA resistance: {'✅ RESISTANT' if captcha_resistant else '❌ VULNERABLE'}")
        
        # Add manual verification prompt
        print("\n" + "="*60)
        print("🎯 MANUAL VERIFICATION NEEDED")
        print("="*60)
        print("📋 Look at the browser window and verify:")
        print("   1. Are you actually logged into Google? (see profile picture/name)")
        print("   2. Did the Google search work without CAPTCHA?")
        print("   3. Are you logged into Spotify? (see your profile)")
        
        # Give user time to check
        print("\n⏳ Pausing 10 seconds for you to check the browser...")
        time.sleep(10)
        
        # Step 9: Test Spotify search functionality
        print("\n🎵 Testing Spotify search...")
        result = test_spotify_search(manager, driver)
        
        # Step 10: Cleanup test
        print("\n🧹 Testing cleanup...")
        driver.quit()
        time.sleep(2)
        
        final_chrome_count = count_chrome_processes()
        remaining_processes = final_chrome_count - initial_chrome_count
        print(f"📊 Chrome processes after cleanup: {final_chrome_count} ({remaining_processes:+} from start)")
        
        if remaining_processes == 0:
            print("✅ Perfect cleanup - no leftover processes")
        else:
            print("⚠️  Some Chrome processes still running")
        
        # Final verdict
        print("\n" + "="*60)
        print("CHROME DRIVER TEST RESULTS")
        print("="*60)
        
        success_count = 0
        total_tests = 5
        
        if len(all_handles) == 1:
            print("✅ Single window: PASS")
            success_count += 1
        else:
            print("❌ Single window: FAIL")
            
        if login_status:
            print("✅ Spotify login: PASS")
            success_count += 1
        else:
            print("❌ Spotify login: FAIL")
            
        if google_logged_in:
            print("✅ Google login: PASS")
            success_count += 1
        else:
            print("❌ Google login: FAIL")
            
        if captcha_resistant:
            print("✅ No CAPTCHA: PASS")
            success_count += 1
        else:
            print("❌ No CAPTCHA: FAIL")
            
        if result:
            print("✅ Spotify search: PASS")
            success_count += 1
        else:
            print("❌ Spotify search: FAIL")
        
        print(f"\n🎯 Overall: {success_count}/{total_tests} tests passed")
        
        if success_count == total_tests:
            print("🎉 PERFECT! Chrome driver is working flawlessly!")
            return True
        elif success_count >= 3:
            print("⚠️  GOOD but needs improvement")
            return True
        else:
            print("❌ NEEDS WORK - major issues detected")
            return False
            
    except Exception as e:
        print(f"❌ Critical error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_spotify_search(searcher, driver):
    """Test Spotify search functionality"""
    print("🔍 Testing Spotify track search...")
    
    try:
        # Search for a popular song
        search_url = "https://open.spotify.com/search/anti-hero%20taylor%20swift"
        driver.get(search_url)
        time.sleep(4)
        
        from selenium.webdriver.common.by import By
        
        # Look for track links
        track_elements = driver.find_elements(By.CSS_SELECTOR, "a[href*='/track/']")
        
        if not track_elements:
            print("❌ No tracks found in search results")
            return False
        
        print(f"✅ Found {len(track_elements)} tracks")
        
        # Go to first track
        track_url = track_elements[0].get_attribute('href')
        driver.get(track_url)
        time.sleep(4)
        
        # Look for more button
        more_buttons = driver.find_elements(By.CSS_SELECTOR, "button[data-testid='more-button']")
        
        if not more_buttons:
            print("❌ No 'more' button found on track page")
            return False
        
        print("✅ Found 'more' button")
        
        # Click more button
        more_button = more_buttons[0]
        if more_button.is_displayed() and more_button.is_enabled():
            driver.execute_script("arguments[0].click();", more_button)
            time.sleep(3)
            
            # Look for credits option
            credits_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'View credits') or contains(text(), 'Credits')]")
            
            if credits_elements:
                print("✅ Credits option found!")
                return True
            else:
                print("❌ Credits option not found")
                # Show what options are available
                menu_items = driver.find_elements(By.XPATH, "//div[@role='menu']//span")
                if menu_items:
                    print("📋 Available menu options:")
                    for item in menu_items[:5]:
                        if item.text.strip():
                            print(f"   - {item.text}")
                return False
        else:
            print("❌ More button not clickable")
            return False
            
    except Exception as e:
        print(f"❌ Error in Spotify search test: {e}")
        return False


def main():
    """Run the perfect test"""
    print("🧪 PERFECT SELENIUM CHROME DRIVER TEST")
    print("🎯 Goal: Single authenticated window with no CAPTCHA issues")
    print("🎯 This test will tell you exactly what's working and what's not")
    print("=" * 80)
    
    # Run the comprehensive test
    success = test_chrome_driver_creation()
    
    print("\n" + "="*80)
    print("FINAL RECOMMENDATION")
    print("="*80)
    
    if success:
        print("🎉 SUCCESS! Your Chrome driver setup is working well!")
        print("✅ You can now apply this logic across your project")
        print("📝 Next steps:")
        print("   1. Update other scrapers to use the same Chrome setup")
        print("   2. Create a shared Chrome driver manager")
        print("   3. Test with different websites")
    else:
        print("❌ ISSUES DETECTED - Don't apply this logic yet!")
        print("📝 Fix these issues first:")
        print("   1. Multiple browser windows opening")
        print("   2. Chrome profile not loading properly")
        print("   3. Login sessions not persisting")
        print("   4. CAPTCHA issues on Google")
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
