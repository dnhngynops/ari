#!/usr/bin/env python3
"""
Debug HTML Structure - Top 50 Playlist Investigation
Inspects the exact HTML structure to understand parsing failures
"""

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from core.utils.chrome_driver_manager import ChromeDriverManager

def debug_playlist_html(url):
    """Debug the HTML structure of a playlist"""
    print(f"🔍 DEBUGGING HTML STRUCTURE")
    print(f"🎯 URL: {url}")
    print("=" * 60)
    
    # Setup Chrome driver
    chrome_manager = ChromeDriverManager()
    driver = chrome_manager.get_driver()
    
    try:
        # Load playlist
        print("🎵 Loading playlist...")
        driver.get(url)
        time.sleep(8)  # Extra wait time
        
        # Find container
        print("📍 Finding containers...")
        containers = driver.find_elements(By.CSS_SELECTOR, "[data-overlayscrollbars-viewport]")
        print(f"   Found {len(containers)} containers")
        
        if len(containers) >= 3:
            playlist_container = containers[2]
            print("✅ Using container index 2")
        else:
            print("❌ Not enough containers found")
            return
        
        # Find track elements
        print("\n🎵 Finding track elements...")
        track_selectors = [
            "[data-testid='tracklist-row']",
            "[role='row']",
            ".track-row",
            "[class*='track']"
        ]
        
        track_elements = []
        for selector in track_selectors:
            elements = playlist_container.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                print(f"   ✅ Found {len(elements)} tracks with: {selector}")
                track_elements = elements
                break
            else:
                print(f"   ❌ No tracks with: {selector}")
        
        if not track_elements:
            print("❌ No track elements found!")
            return
        
        # Debug first few tracks
        print(f"\n🔍 DEBUGGING FIRST 3 TRACKS:")
        print("=" * 40)
        
        for i, track_element in enumerate(track_elements[:3]):
            print(f"\n📍 TRACK {i+1}:")
            print("-" * 20)
            
            # Get all links
            links = track_element.find_elements(By.TAG_NAME, "a")
            print(f"🔗 Links found: {len(links)}")
            
            for j, link in enumerate(links):
                href = link.get_attribute("href") or ""
                text = link.text.strip()
                title = link.get_attribute("title") or ""
                print(f"   Link {j+1}: href='{href[:60]}...' text='{text}' title='{title}'")
            
            # Get all divs
            divs = track_element.find_elements(By.TAG_NAME, "div")
            print(f"📦 Divs found: {len(divs)}")
            
            for j, div in enumerate(divs[:10]):  # Only first 10 divs
                text = div.text.strip()
                title = div.get_attribute("title") or ""
                class_name = div.get_attribute("class") or ""
                if text or title:
                    print(f"   Div {j+1}: text='{text}' title='{title}' class='{class_name[:30]}'")
            
            # Get all spans
            spans = track_element.find_elements(By.TAG_NAME, "span")
            print(f"📄 Spans found: {len(spans)}")
            
            for j, span in enumerate(spans[:10]):  # Only first 10 spans
                text = span.text.strip()
                title = span.get_attribute("title") or ""
                class_name = span.get_attribute("class") or ""
                if text:
                    print(f"   Span {j+1}: text='{text}' title='{title}' class='{class_name[:30]}'")
            
            print(f"\n📝 Full HTML (first 500 chars):")
            html = track_element.get_attribute("outerHTML")
            print(f"   {html[:500]}...")
            
    except Exception as e:
        print(f"❌ Debug failed: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        driver.quit()

if __name__ == "__main__":
    # Debug the problematic Top 50 Global playlist
    debug_playlist_html("https://open.spotify.com/playlist/37i9dQZEVXbMDoHDwVN2tF") 