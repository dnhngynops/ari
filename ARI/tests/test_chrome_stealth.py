#!/usr/bin/env python3
"""
Stealth test script to avoid Google's CAPTCHA detection.
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from bs4 import BeautifulSoup
import time
import random

def test_stealth_google_search():
    """Test Chrome WebDriver with stealth techniques"""
    
    print("Testing stealth Chrome WebDriver with Google search...")
    
    # Configure Chrome options for maximum stealth
    chrome_options = Options()
    
    # Basic stealth options
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--disable-web-security")
    chrome_options.add_argument("--disable-features=VizDisplayCompositor")
    chrome_options.add_argument("--disable-background-timer-throttling")
    chrome_options.add_argument("--disable-backgrounding-occluded-windows")
    chrome_options.add_argument("--disable-renderer-backgrounding")
    chrome_options.add_argument("--window-size=1920,1080")
    
    # Remove automation indicators
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    # Set a realistic user agent
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36")
    
    # Try with headless mode first, then without if it fails
    for headless in [True, False]:
        print(f"\nTrying with headless={headless}...")
        
        if headless:
            chrome_options.add_argument("--headless")
        else:
            # Remove headless if it was added
            args = [arg for arg in chrome_options.arguments if arg != "--headless"]
            chrome_options = Options()
            for arg in args:
                chrome_options.add_argument(arg)
        
        driver = None
        try:
            # Initialize Chrome driver
            print("1. Initializing Chrome driver...")
            driver = webdriver.Chrome(options=chrome_options)
            driver.set_page_load_timeout(30)
            
            # Additional stealth measures
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            driver.execute_cdp_cmd('Network.setUserAgentOverride', {
                "userAgent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36"
            })
            
            print("   ✅ Chrome driver initialized successfully")
            
            # Navigate to Google homepage first (more human-like)
            print("2. Navigating to Google homepage...")
            driver.get("https://www.google.com")
            time.sleep(random.uniform(2, 4))  # Random wait
            
            # Check if we can access Google
            title = driver.title
            print(f"   Homepage title: {title}")
            
            if "captcha" in title.lower() or "robot" in driver.page_source.lower():
                print("   ❌ CAPTCHA detected on homepage")
                continue
            
            print("   ✅ Successfully accessed Google homepage")
            
            # Now perform search
            print("3. Performing search...")
            search_query = "Taylor Swift songwriter publisher"
            search_url = f"https://www.google.com/search?q={search_query}"
            
            driver.get(search_url)
            time.sleep(random.uniform(3, 5))  # Random wait
            
            # Check page content
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            title = soup.find('title')
            print(f"   Search page title: {title.text if title else 'Not found'}")
            
            # Check for CAPTCHA
            page_text = soup.get_text().lower()
            if any(keyword in page_text for keyword in ['unusual traffic', 'captcha', 'verify', 'robot']):
                print("   ❌ CAPTCHA detected on search page")
                continue
            
            # Try to find search results
            selectors_to_try = [".g", ".tF2Cxc", ".yuRUbf", ".hlcw0c"]
            
            print("4. Looking for search results...")
            for selector in selectors_to_try:
                elements = soup.select(selector)
                print(f"   Selector '{selector}': {len(elements)} elements found")
                if len(elements) > 0:
                    first_result = elements[0]
                    result_text = first_result.get_text()[:150].replace('\n', ' ').strip()
                    print(f"   First result: {result_text}...")
                    print("   ✅ SUCCESS! Search results found!")
                    return True
            
            print("   ⚠️  No search results found with any selector")
            
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
            
        finally:
            if driver:
                driver.quit()
                time.sleep(2)
    
    print("\n❌ All attempts failed")
    return False

if __name__ == "__main__":
    test_stealth_google_search() 