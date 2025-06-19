#!/usr/bin/env python3
"""
Test direct Spotify track access for credits
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import re

def test_direct_spotify_track():
    """Test accessing Spotify track directly for credits"""
    
    # Setup Chrome driver
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36")
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        # Direct track URL for "There Ain't a Bar" by Drew Green
        spotify_id = "3l8csG08d9LrkqagCFdvZI"
        track_url = f"https://open.spotify.com/track/{spotify_id}"
        
        print(f"🌐 Accessing: {track_url}")
        driver.get(track_url)
        
        # Wait for page to load
        time.sleep(5)
        
        # Get page content
        page_text = driver.find_element(By.TAG_NAME, "body").text
        print(f"📄 Page title: {driver.title}")
        print(f"📝 Page length: {len(page_text)} characters")
        
        # Look for credits text
        print("\n🔍 Searching for credits...")
        
        if "Written by" in page_text:
            print("✅ Found 'Written by' text!")
            # Extract using regex
            writers_match = re.search(r'Written by[:\s]+([^\n\r.]+)', page_text, re.IGNORECASE)
            if writers_match:
                writers = writers_match.group(1).strip()
                print(f"   Writers: {writers}")
        else:
            print("❌ No 'Written by' text found")
            
        if "Produced by" in page_text:
            print("✅ Found 'Produced by' text!")
            # Extract using regex
            producers_match = re.search(r'Produced by[:\s]+([^\n\r.]+)', page_text, re.IGNORECASE)
            if producers_match:
                producers = producers_match.group(1).strip()
                print(f"   Producers: {producers}")
        else:
            print("❌ No 'Produced by' text found")
        
        # Look for any credits-related content
        credits_keywords = ['credit', 'writer', 'producer', 'songwriter']
        for keyword in credits_keywords:
            if keyword.lower() in page_text.lower():
                print(f"✅ Found keyword '{keyword}' in page")
                break
        else:
            print("❌ No credits keywords found")
        
        # Show a sample of the page content
        print(f"\n📝 Page content sample:")
        print(page_text[:1000] + "..." if len(page_text) > 1000 else page_text)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    test_direct_spotify_track() 