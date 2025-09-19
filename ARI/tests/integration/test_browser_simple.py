# File: test_browser_simple.py
# Purpose: Simple test to verify enhanced browser initialization

import logging
import sys
from enhanced_browser import EnhancedBrowser

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

def test_browser_start():
    """Test basic browser initialization"""
    print("🚀 Testing Enhanced Browser Initialization...")
    
    try:
        browser = EnhancedBrowser(headless=False, use_stealth=False)
        
        if browser.start_browser():
            print("✅ Browser started successfully!")
            
            # Test basic navigation
            print("🌐 Testing navigation to Google...")
            browser.driver.get("https://www.google.com")
            
            # Wait a moment
            browser.wait_random(2, 4)
            
            # Check if we can find the search box
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            
            try:
                search_box = WebDriverWait(browser.driver, 10).until(
                    EC.presence_of_element_located((By.NAME, "q"))
                )
                print("✅ Found Google search box!")
                
                # Check page title
                title = browser.driver.title
                print(f"📄 Page title: {title}")
                
            except Exception as e:
                print(f"❌ Could not find search box: {e}")
            
            print("🔍 Checking for CAPTCHAs...")
            captcha_type, site_key, params = browser.captcha_solver.detect_captcha_type(browser.driver)
            
            if captcha_type:
                print(f"🚨 CAPTCHA detected: {captcha_type}")
                if site_key:
                    print(f"🔑 Site key: {site_key}")
            else:
                print("✅ No CAPTCHA detected!")
            
            browser.close_browser()
            print("✅ Test completed successfully!")
            
        else:
            print("❌ Failed to start browser")
            
    except Exception as e:
        print(f"❌ Error in test: {e}")
        logging.error(f"Detailed error: {e}", exc_info=True)

if __name__ == "__main__":
    test_browser_start() 