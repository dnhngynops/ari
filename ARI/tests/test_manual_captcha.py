# File: test_manual_captcha.py
# Purpose: Test the system with manual CAPTCHA solving

import logging
import sys
import time
from enhanced_browser import EnhancedBrowser

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

def test_manual_captcha_flow():
    """Test with manual CAPTCHA solving"""
    print("🚀 Testing Publisher Finder Flow with Manual CAPTCHA Solving")
    print("This will open a browser and pause for you to manually solve CAPTCHAs")
    
    search_term = "Taylor Swift songwriter publisher"
    
    try:
        browser = EnhancedBrowser(headless=False, use_stealth=True)
        
        if not browser.start_browser():
            print("❌ Failed to start browser")
            return
            
        print("✅ Browser started successfully!")
        
        # Navigate to Google manually to see what happens
        print(f"🔍 Searching for: {search_term}")
        browser.driver.get("https://www.google.com")
        
        # Check for immediate CAPTCHA
        print("🕵️  Checking for CAPTCHA on homepage...")
        captcha_type, site_key, params = browser.captcha_solver.detect_captcha_type(browser.driver)
        
        if captcha_type:
            print(f"🚨 CAPTCHA detected on homepage: {captcha_type}")
            if site_key:
                print(f"🔑 Site key: {site_key}")
            
            print("⏳ Please manually solve the CAPTCHA in the browser window...")
            print("   Then press Enter to continue...")
            input()
        else:
            print("✅ No CAPTCHA on homepage")
        
        # Try to find search box and search
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        
        try:
            print("🔍 Looking for search box...")
            search_box = WebDriverWait(browser.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "q"))
            )
            print("✅ Found search box!")
            
            # Type search term
            print(f"⌨️  Typing: {search_term}")
            browser._human_type(search_box, search_term)
            
            # Submit search
            print("🚀 Submitting search...")
            search_box.submit()
            
            # Wait and check for CAPTCHA on results page
            time.sleep(3)
            
            print("🕵️  Checking for CAPTCHA on results page...")
            captcha_type, site_key, params = browser.captcha_solver.detect_captcha_type(browser.driver)
            
            if captcha_type:
                print(f"🚨 CAPTCHA detected on results: {captcha_type}")
                if site_key:
                    print(f"🔑 Site key: {site_key}")
                
                print("⏳ Please manually solve the CAPTCHA in the browser window...")
                print("   Then press Enter to continue...")
                input()
            else:
                print("✅ No CAPTCHA on results page")
            
            # Try to get search results
            print("📊 Attempting to extract search results...")
            results = browser.get_search_results()
            
            if results:
                print(f"✅ Successfully extracted {len(results)} results!")
                print("\n📋 Sample results:")
                for i, result in enumerate(results[:3], 1):
                    print(f"\n{i}. {result['title']}")
                    print(f"   URL: {result['url']}")
                    print(f"   Snippet: {result['snippet'][:100]}...")
            else:
                print("❌ No results extracted - may still be blocked")
                
                # Show current page title for debugging
                current_title = browser.driver.title
                print(f"📄 Current page title: {current_title}")
                
        except Exception as e:
            print(f"❌ Error during search: {e}")
        
        print("\n⏳ Browser will stay open for 30 seconds for inspection...")
        time.sleep(30)
        
        browser.close_browser()
        print("✅ Test completed!")
        
    except Exception as e:
        print(f"❌ Error in test: {e}")
        logging.error(f"Detailed error: {e}", exc_info=True)

def main():
    print("🧪 MANUAL CAPTCHA TESTING")
    print("This test will:")
    print("1. Open a browser")
    print("2. Navigate to Google") 
    print("3. Detect CAPTCHAs")
    print("4. Pause for you to manually solve them")
    print("5. Continue with search and result extraction")
    
    response = input("\nProceed? (y/N): ").strip().lower()
    if response == 'y':
        test_manual_captcha_flow()
    else:
        print("Test cancelled.")

if __name__ == "__main__":
    main() 