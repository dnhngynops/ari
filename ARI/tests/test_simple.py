#!/usr/bin/env python3
"""
Simple test without headless mode to see what Google is doing.
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import time

def test_visible_chrome():
    """Test with visible Chrome browser"""
    
    print("Testing with visible Chrome browser...")
    
    # Minimal Chrome options
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    driver = None
    try:
        print("1. Starting Chrome (visible mode)...")
        driver = webdriver.Chrome(options=chrome_options)
        
        print("2. Going to Google...")
        driver.get("https://www.google.com/search?q=Taylor+Swift+songwriter+publisher")
        
        print("3. Waiting 5 seconds for you to see what happens...")
        time.sleep(5)
        
        # Get what we actually see
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        title = soup.find('title')
        print(f"Page title: {title.text if title else 'Not found'}")
        
        # Check for search results
        results = soup.select(".g")
        print(f"Found {len(results)} search results with .g selector")
        
        if len(results) == 0:
            # Try other selectors
            results = soup.select(".tF2Cxc")
            print(f"Found {len(results)} search results with .tF2Cxc selector")
        
        if len(results) > 0:
            print("✅ SUCCESS! Found search results")
            first_result = results[0].get_text()[:100]
            print(f"First result: {first_result}...")
        else:
            print("❌ No search results found")
            
            # Check what's actually on the page
            if "captcha" in driver.page_source.lower():
                print("CAPTCHA detected!")
            elif "unusual traffic" in driver.page_source.lower():
                print("Unusual traffic message detected!")
            else:
                print("Unknown issue - page loaded but no results")
        
        print("\n4. Keeping browser open for 10 seconds so you can inspect...")
        time.sleep(10)
        
    except Exception as e:
        print(f"Error: {e}")
        
    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    test_visible_chrome() 