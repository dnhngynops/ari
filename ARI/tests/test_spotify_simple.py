#!/usr/bin/env python3
"""
Simple test to debug Spotify search issues
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time

def test_spotify_search():
    """Test basic Spotify search functionality"""
    
    # Setup Chrome driver
    chrome_options = Options()
    # Don't use headless for debugging
    # chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        # Search for the song
        search_query = "There Ain't a Bar Drew Green".replace(" ", "%20")
        search_url = f"https://open.spotify.com/search/{search_query}/tracks"
        
        print(f"🌐 Accessing: {search_url}")
        driver.get(search_url)
        
        # Wait for page to load
        time.sleep(5)
        
        # Get page title to confirm we're on Spotify
        print(f"📄 Page title: {driver.title}")
        
        # Check if we need to login or if there are search results
        body_text = driver.find_element(By.TAG_NAME, "body").text
        print(f"📝 Page contains login? {'login' in body_text.lower()}")
        print(f"📝 Page contains results? {'result' in body_text.lower()}")
        
        # Look for any links or track elements
        links = driver.find_elements(By.TAG_NAME, "a")
        print(f"🔗 Found {len(links)} links on page")
        
        # Look for track-related elements
        track_elements = driver.find_elements(By.CSS_SELECTOR, "[data-testid*='track'], a[href*='/track/']")
        print(f"🎵 Found {len(track_elements)} track elements")
        
        if track_elements:
            for i, elem in enumerate(track_elements[:3]):  # Show first 3
                href = elem.get_attribute('href')
                text = elem.text
                print(f"   Track {i+1}: {text} -> {href}")
        
        input("Press Enter to close browser...")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    test_spotify_search() 