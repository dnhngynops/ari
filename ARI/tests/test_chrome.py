#!/usr/bin/env python3
"""
Simple test script to verify ChromeDriver is working with Google search.
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from bs4 import BeautifulSoup
import time

def test_chrome_google_search():
    """Test basic Chrome WebDriver functionality with Google search"""
    
    print("Testing Chrome WebDriver with Google search...")
    
    # Configure Chrome options (basic setup)
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    
    driver = None
    try:
        # Initialize Chrome driver
        print("1. Initializing Chrome driver...")
        driver = webdriver.Chrome(options=chrome_options)
        driver.set_page_load_timeout(30)
        print("   ✅ Chrome driver initialized successfully")
        
        # Navigate to Google
        print("2. Navigating to Google...")
        search_query = "Taylor Swift"
        url = f"https://www.google.com/search?q={search_query}"
        print(f"   URL: {url}")
        
        driver.get(url)
        print("   ✅ Page loaded successfully")
        
        # Wait for page to load
        print("3. Waiting for search results...")
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "search"))
            )
            print("   ✅ Search container found")
        except TimeoutException:
            print("   ⚠️  Search container not found, but continuing...")
        
        # Get page source and parse
        print("4. Analyzing page content...")
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')
        
        # Check for basic Google elements
        title = soup.find('title')
        print(f"   Page title: {title.text if title else 'Not found'}")
        
        # Try different selectors for search results
        selectors_to_try = [
            ".g",
            ".hlcw0c", 
            "div[data-sokoban-container]",
            ".tF2Cxc",
            ".yuRUbf"
        ]
        
        print("5. Testing search result selectors...")
        results_found = False
        
        for selector in selectors_to_try:
            elements = soup.select(selector)
            print(f"   Selector '{selector}': {len(elements)} elements found")
            if len(elements) > 0:
                results_found = True
                # Show first result details
                first_result = elements[0]
                result_text = first_result.get_text()[:100].replace('\n', ' ').strip()
                print(f"   First result text: {result_text}...")
                break
        
        if not results_found:
            print("6. No search results found with any selector. Checking page content...")
            
            # Check for bot detection
            page_text = soup.get_text().lower()
            if any(keyword in page_text for keyword in ['unusual traffic', 'captcha', 'verify', 'robot']):
                print("   ❌ Bot detection/CAPTCHA detected")
            else:
                print("   ℹ️  No obvious bot detection")
            
            # Check what's actually on the page
            all_divs = soup.find_all("div", class_=True)[:10]
            print("   Top 10 div classes found:")
            for i, div in enumerate(all_divs, 1):
                classes = ' '.join(div.get('class', []))
                print(f"     {i}. {classes}")
        
        else:
            print("   ✅ Search results found successfully!")
        
        print("7. Test completed!")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        
    finally:
        if driver:
            print("8. Closing driver...")
            driver.quit()
            print("   ✅ Driver closed")

if __name__ == "__main__":
    test_chrome_google_search() 