import time
import sys
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.chrome.options import Options
import logging

# Setup logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def setup_chrome_driver():
    """Setup Chrome driver with profile"""
    chrome_options = Options()
    
    # Add your Chrome profile path
    profile_path = "/Users/kooj/Library/Application Support/Google/Chrome/Default"
    chrome_options.add_argument(f"--user-data-dir={profile_path}")
    
    # Keep these options for debugging
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        return driver
    except Exception as e:
        logger.error(f"Failed to create Chrome driver: {e}")
        return None

def debug_spotify_page(song_title, artist_name):
    """Debug what's happening on the Spotify page"""
    driver = setup_chrome_driver()
    if not driver:
        return
    
    try:
        # Step 1: Search for the song
        search_query = f"{song_title} {artist_name}".replace(" ", "%20")
        search_url = f"https://open.spotify.com/search/{search_query}"
        
        print(f"\n🔍 Step 1: Searching for '{song_title}' by '{artist_name}'")
        print(f"Search URL: {search_url}")
        
        driver.get(search_url)
        time.sleep(5)
        
        # Take a screenshot of search results
        driver.save_screenshot("debug_search_results.png")
        print("📸 Screenshot saved: debug_search_results.png")
        
        # Step 2: Find track link
        print("\n🔍 Step 2: Looking for track links...")
        track_selectors = [
            "a[data-testid='internal-track-link']",
            "a[href*='/track/']",
            "[data-testid='tracklist-row'] a",
            "[data-testid='top-result'] a[href*='/track/']",
            ".main-trackList-trackListRow a[href*='/track/']",
        ]
        
        track_link = None
        for selector in track_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    track_link = elements[0].get_attribute('href')
                    print(f"✅ Found track with selector: {selector}")
                    print(f"   Track URL: {track_link}")
                    break
            except Exception as e:
                print(f"❌ Selector failed: {selector} - {e}")
        
        if not track_link:
            print("❌ No track link found!")
            print("Available links on page:")
            all_links = driver.find_elements(By.CSS_SELECTOR, "a[href*='/track/']")
            for i, link in enumerate(all_links[:5]):  # Show first 5
                print(f"   {i+1}. {link.get_attribute('href')}")
            return
        
        # Step 3: Navigate to track page
        print(f"\n🔍 Step 3: Opening track page...")
        driver.get(track_link)
        time.sleep(5)
        
        # Take screenshot of track page
        driver.save_screenshot("debug_track_page.png")
        print("📸 Screenshot saved: debug_track_page.png")
        
        # Step 4: Look for more button
        print("\n🔍 Step 4: Looking for 'more' button...")
        more_selectors = [
            "button[data-testid='more-button']",
            "button[aria-label='More']",
            "button[aria-label*='More']",
            "button[aria-label*='more']",
            "[role='button'][aria-label*='More']",
            ".more-button",
        ]
        
        more_button = None
        for selector in more_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    more_button = elements[0]
                    print(f"✅ Found more button with selector: {selector}")
                    print(f"   Button text: '{more_button.text}'")
                    print(f"   Button aria-label: '{more_button.get_attribute('aria-label')}'")
                    break
            except Exception as e:
                print(f"❌ Selector failed: {selector} - {e}")
        
        if not more_button:
            print("❌ No more button found!")
            print("Available buttons on page:")
            all_buttons = driver.find_elements(By.CSS_SELECTOR, "button")
            for i, button in enumerate(all_buttons[:10]):  # Show first 10
                aria_label = button.get_attribute('aria-label') or 'No aria-label'
                text = button.text or 'No text'
                print(f"   {i+1}. Text: '{text}' | Aria-label: '{aria_label}'")
            return
        
        # Step 5: Click more button
        print("\n🔍 Step 5: Clicking more button...")
        try:
            driver.execute_script("arguments[0].click();", more_button)
            time.sleep(3)
            
            # Take screenshot after clicking more
            driver.save_screenshot("debug_after_more_click.png")
            print("📸 Screenshot saved: debug_after_more_click.png")
            
        except Exception as e:
            print(f"❌ Failed to click more button: {e}")
            return
        
        # Step 6: Look for credits option
        print("\n🔍 Step 6: Looking for credits option...")
        credits_options = [
            "View credits",
            "Show credits", 
            "Credits",
            "Song credits",
            "Show song credits",
            "View song credits",
        ]
        
        credits_found = False
        for credits_text in credits_options:
            try:
                # Look for exact text match
                elements = driver.find_elements(By.XPATH, f"//*[text()='{credits_text}']")
                if not elements:
                    # Look for partial text match
                    elements = driver.find_elements(By.XPATH, f"//*[contains(text(), '{credits_text}')]")
                
                if elements:
                    print(f"✅ Found credits option: '{credits_text}'")
                    element = elements[0]
                    print(f"   Element tag: {element.tag_name}")
                    print(f"   Element text: '{element.text}'")
                    
                    # Click it
                    driver.execute_script("arguments[0].click();", element)
                    credits_found = True
                    time.sleep(5)
                    break
            except Exception as e:
                print(f"❌ Credits option failed: {credits_text} - {e}")
        
        if not credits_found:
            print("❌ No credits option found!")
            print("Available text elements after clicking more:")
            try:
                # Look for any clickable elements with text
                clickable_elements = driver.find_elements(By.XPATH, "//*[@role='menuitem' or @role='button' or name()='button' or name()='a']")
                for i, elem in enumerate(clickable_elements[:15]):  # Show first 15
                    text = elem.text.strip() if elem.text else 'No text'
                    if text:
                        print(f"   {i+1}. {elem.tag_name}: '{text}'")
            except Exception as e:
                print(f"Error listing clickable elements: {e}")
            return
        
        # Step 7: Take screenshot of credits page
        print("\n🔍 Step 7: Credits page loaded...")
        driver.save_screenshot("debug_credits_page.png")
        print("📸 Screenshot saved: debug_credits_page.png")
        
        # Step 8: Analyze the credits page structure
        print("\n🔍 Step 8: Analyzing credits page structure...")
        
        # Look for common credit section patterns
        patterns_to_check = [
            "//dt[contains(text(), 'Written by')]/following-sibling::dd",
            "//dt[contains(text(), 'Produced by')]/following-sibling::dd",
            "//div[contains(text(), 'Written by')]/following-sibling::div",
            "//div[contains(text(), 'Produced by')]/following-sibling::div",
            "//span[contains(text(), 'Written by')]",
            "//span[contains(text(), 'Produced by')]",
        ]
        
        for pattern in patterns_to_check:
            try:
                elements = driver.find_elements(By.XPATH, pattern)
                if elements:
                    print(f"✅ Found elements with pattern: {pattern}")
                    for i, elem in enumerate(elements[:3]):  # Show first 3
                        print(f"   {i+1}. Text: '{elem.text}'")
                        print(f"      HTML: {elem.get_attribute('outerHTML')[:200]}...")
            except Exception as e:
                print(f"❌ Pattern failed: {pattern} - {e}")
        
        # Also check for any elements containing "Written" or "Produced"
        print("\n🔍 Looking for any elements containing 'Written' or 'Produced'...")
        try:
            written_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'Written')]")
            produced_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'Produced')]")
            
            print(f"Found {len(written_elements)} elements containing 'Written'")
            for i, elem in enumerate(written_elements[:5]):
                print(f"   {i+1}. {elem.tag_name}: '{elem.text.strip()}'")
            
            print(f"Found {len(produced_elements)} elements containing 'Produced'")
            for i, elem in enumerate(produced_elements[:5]):
                print(f"   {i+1}. {elem.tag_name}: '{elem.text.strip()}'")
                
        except Exception as e:
            print(f"Error searching for Written/Produced: {e}")
        
        # Check page source for debugging
        print("\n🔍 Checking page source for credit-related text...")
        page_source = driver.page_source.lower()
        
        if "written by" in page_source:
            print("✅ 'written by' found in page source")
        else:
            print("❌ 'written by' NOT found in page source")
            
        if "produced by" in page_source:
            print("✅ 'produced by' found in page source")
        else:
            print("❌ 'produced by' NOT found in page source")
        
        if "songwriter" in page_source:
            print("✅ 'songwriter' found in page source")
        else:
            print("❌ 'songwriter' NOT found in page source")
        
        if "producer" in page_source:
            print("✅ 'producer' found in page source")
        else:
            print("❌ 'producer' NOT found in page source")
        
        print("\n✅ Debug complete! Check the screenshots and output above.")
        
    except Exception as e:
        logger.error(f"Debug failed: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        time.sleep(2)
        driver.quit()

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python debug_spotify_credits.py 'Song Title' 'Artist Name'")
        print("Example: python debug_spotify_credits.py 'Watermelon Sugar' 'Harry Styles'")
        sys.exit(1)
    
    song_title = sys.argv[1]
    artist_name = sys.argv[2]
    
    debug_spotify_page(song_title, artist_name) 