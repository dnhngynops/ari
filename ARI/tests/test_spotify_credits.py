#!/usr/bin/env python3
"""
Test script for Spotify credit scraping
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scrapers.playlist_scraper_v4_timeseries import SpotifySearcher
import logging
import time
from selenium.webdriver.common.by import By

# Configure logging for debugging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_spotify_credits():
    """Test Spotify credit scraping for specific song"""
    
    searcher = SpotifySearcher()
    
    # Test the problematic song from the screenshot
    test_song = {
        'title': "Anti-Hero",
        'artist': "Taylor Swift"
    }
    
    print("=" * 60)
    print(f"🎵 Testing Spotify Credits for: {test_song['title']} by {test_song['artist']}")
    print("=" * 60)
    
    try:
        driver = searcher.get_driver()
        if not driver:
            print("❌ Failed to create driver")
            return
        
        # Navigate to track page
        search_query = f"{test_song['title']} {test_song['artist']}".replace(" ", "%20")
        search_url = f"https://open.spotify.com/search/{search_query}"
        
        print(f"🌐 Opening: {search_url}")
        driver.get(search_url)
        time.sleep(3)
        
        # Find and click track
        track_elements = driver.find_elements(By.CSS_SELECTOR, "a[href*='/track/']")
        if track_elements:
            track_link = track_elements[0].get_attribute('href')
            print(f"🎵 Opening track: {track_link}")
            driver.get(track_link)
            time.sleep(3)
            
            # First, check if credits are directly visible on the page
            print("\n🔍 Checking if credits are directly visible on page...")
            page_text = driver.find_element(By.TAG_NAME, "body").text
            if "written by" in page_text.lower() or "produced by" in page_text.lower():
                print("✅ Credits found directly on page!")
                lines = page_text.split('\n')
                for line in lines:
                    if 'written by' in line.lower() or 'produced by' in line.lower():
                        print(f"   📝 {line.strip()}")
                return
            else:
                print("❌ No credits directly visible on page")
            
            # Check dropdown menu
            print("\n🔍 Checking dropdown menu...")
            more_button = driver.find_elements(By.CSS_SELECTOR, "button[data-testid='more-button']")
            if more_button:
                print("✅ Found more button, clicking...")
                driver.execute_script("arguments[0].click();", more_button[0])
                time.sleep(2)
                
                # Debug: Print all dropdown options
                print("\n📋 Dropdown menu contents:")
                try:
                    # Try to find dropdown elements
                    dropdown_elements = driver.find_elements(By.CSS_SELECTOR, "[role='menu'] *, [data-testid='context-menu'] *")
                    if not dropdown_elements:
                        # Try broader search
                        dropdown_elements = driver.find_elements(By.CSS_SELECTOR, "div[role='presentation'] *")
                    
                    dropdown_texts = []
                    for elem in dropdown_elements:
                        try:
                            text = elem.text.strip()
                            if text and len(text) > 0 and text not in dropdown_texts:
                                dropdown_texts.append(text)
                        except:
                            continue
                    
                    if dropdown_texts:
                        for i, text in enumerate(dropdown_texts[:20]):  # Show first 20
                            print(f"   {i+1}. '{text}'")
                    else:
                        print("   ❌ No dropdown text found")
                        
                except Exception as e:
                    print(f"   ❌ Error getting dropdown contents: {e}")
                
                # Check for other credit-related terms
                print("\n🔍 Looking for alternative credit terms...")
                credit_terms = ["View credits", "Credits", "Song info", "Song details", "About", "More info", "Info"]
                
                credits_found = False
                for term in credit_terms:
                    elements = driver.find_elements(By.XPATH, f"//*[contains(text(), '{term}')]")
                    if elements:
                        print(f"   ✅ Found element with '{term}': {len(elements)} matches")
                        for elem in elements[:3]:  # Check first 3
                            try:
                                if elem.is_displayed() and elem.is_enabled():
                                    print(f"      - Clickable element: '{elem.text}'")
                                    if term == "View credits":
                                        print(f"      🎯 Clicking '{term}' option...")
                                        driver.execute_script("arguments[0].click();", elem)
                                        time.sleep(3)
                                        
                                        # Check if credits page loaded
                                        credits_page_text = driver.find_element(By.TAG_NAME, "body").text
                                        if "written by" in credits_page_text.lower() or "produced by" in credits_page_text.lower():
                                            print("      ✅ SUCCESS! Credits page loaded with credits!")
                                            
                                            # Extract actual credit information using multiple approaches
                                            def extract_credits_from_page():
                                                """Extract writers and producers with their names"""
                                                writers = []
                                                producers = []
                                                
                                                try:
                                                    # Scroll down to make sure credits are visible
                                                    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                                                    time.sleep(1)
                                                    
                                                    print("         🔍 Extracting credits using link-based approach...")
                                                    
                                                    # Find all artist links on the credits page
                                                    all_links = driver.find_elements(By.CSS_SELECTOR, "a[href*='/artist/']")
                                                    print(f"         🔍 Found {len(all_links)} artist links on page")
                                                    
                                                    # Find the positions of "Written by" and "Produced by" text
                                                    page_source = driver.page_source
                                                    
                                                    # Get all text elements to establish order
                                                    all_elements = driver.find_elements(By.CSS_SELECTOR, "div, span, p, h1, h2, h3, h4, h5, h6")
                                                    
                                                    writers_section_active = False
                                                    producers_section_active = False
                                                    
                                                    for elem in all_elements:
                                                        try:
                                                            text = elem.text.strip()
                                                            if text:
                                                                # Check if we're entering a credits section
                                                                if text.lower() == "written by":
                                                                    writers_section_active = True
                                                                    producers_section_active = False
                                                                    print("         📝 Found 'Written by' section")
                                                                    continue
                                                                elif text.lower() == "produced by":
                                                                    producers_section_active = True
                                                                    writers_section_active = False
                                                                    print("         🎵 Found 'Produced by' section")
                                                                    continue
                                                                elif text.lower() in ["source:", "source"]:
                                                                    # End of credits sections
                                                                    writers_section_active = False
                                                                    producers_section_active = False
                                                                    continue
                                                                
                                                                # If we're in a credits section, look for artist links within this element
                                                                if writers_section_active or producers_section_active:
                                                                    # Find artist links within this element
                                                                    nested_links = elem.find_elements(By.CSS_SELECTOR, "a[href*='/artist/']")
                                                                    for link in nested_links:
                                                                        try:
                                                                            name = link.text.strip()
                                                                            if name and len(name) < 50:  # Reasonable name length
                                                                                if writers_section_active and name not in writers:
                                                                                    writers.append(name)
                                                                                    print(f"         ✅ Found writer: '{name}'")
                                                                                elif producers_section_active and name not in producers:
                                                                                    producers.append(name)
                                                                                    print(f"         ✅ Found producer: '{name}'")
                                                                        except Exception as e:
                                                                            continue
                                                        except Exception as e:
                                                            continue
                                                    
                                                except Exception as e:
                                                    print(f"         ❌ Credit extraction failed: {e}")
                                                
                                                return writers, producers
                                            
                                            writers, producers = extract_credits_from_page()
                                            
                                            if writers:
                                                print(f"         📝 WRITERS: {', '.join(writers)}")
                                            else:
                                                print("         ❌ No writer names extracted")
                                            
                                            if producers:
                                                print(f"         🎵 PRODUCERS: {', '.join(producers)}")
                                            else:
                                                print("         ❌ No producer names extracted")
                                            
                                            # Debug: Show first few lines of credits page
                                            print("\n         📄 First 10 lines of credits page:")
                                            for i, line in enumerate(credits_page_text.split('\n')[:10]):
                                                if line.strip():
                                                    print(f"         {i+1}. {line.strip()}")
                                            
                                            # Debug: Show more detailed credits section
                                            print("\n         🔍 Looking for credits-specific content...")
                                            lines = credits_page_text.split('\n')
                                            for i, line in enumerate(lines):
                                                if line.strip() and ('written by' in line.lower() or 'produced by' in line.lower()):
                                                    print(f"         📝 Credit line {i}: '{line.strip()}'")
                                                    # Show next few lines too
                                                    for j in range(i+1, min(i+5, len(lines))):
                                                        if lines[j].strip():
                                                            print(f"         📝 Following line {j}: '{lines[j].strip()}'")
                                            
                                            # Debug: Take a screenshot of the credits page
                                            try:
                                                driver.save_screenshot("credits_page_debug.png")
                                                print("         📸 Saved screenshot: credits_page_debug.png")
                                            except:
                                                pass
                                            
                                            credits_found = True
                                            break
                            except Exception as e:
                                print(f"      - Error clicking element: {e}")
                        if credits_found:
                            break
                    else:
                        print(f"   ❌ No elements found with '{term}'")
            else:
                print("❌ No more button found")
        else:
            print("❌ No track found")
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        try:
            searcher.close()
        except:
            pass

if __name__ == "__main__":
    test_spotify_credits()