#!/usr/bin/env python3
"""
Fixed Spotify Automation with ChromeDriverManager
Uses the proven ChromeDriverManager for consistent single-window authenticated browsing
"""

import os
import time
import logging
from pathlib import Path

# Import our proven ChromeDriverManager
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from ..utils.chrome_driver_manager import ChromeDriverManager

# Selenium imports for existing functionality
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

logger = logging.getLogger(__name__)

class SpotifyAutomation:
    """🎯 IMPROVED Spotify automation using ChromeDriverManager for consistent behavior"""
    
    def __init__(self):
        self.chrome_manager = ChromeDriverManager(use_project_profile=True)
        self.driver = None
        
    def get_driver(self):
        """Get or create the driver instance using ChromeDriverManager"""
        if self.driver is None:
            self.driver = self.chrome_manager.get_driver()
        return self.driver
    
    def check_spotify_login(self):
        """Check if we're logged into Spotify"""
        driver = self.get_driver()
        if not driver:
            return False
        return self.chrome_manager.check_spotify_login(driver)
    
    def test_spotify_credits(self, title, artist):
        """Test getting Spotify credits with the persistent login"""
        driver = self.get_driver()
        if not driver:
            return {"error": "No driver available"}
        
        try:
            # Search for song
            search_query = f"{title} {artist}".replace(" ", "%20")
            search_url = f"https://open.spotify.com/search/{search_query}"
            
            print(f"🔍 Searching: {search_url}")
            driver.get(search_url)
            time.sleep(4)
            
            # Find first track
            track_elements = driver.find_elements(By.CSS_SELECTOR, "a[href*='/track/']")
            if not track_elements:
                return {"error": "No tracks found"}
            
            track_url = track_elements[0].get_attribute('href')
            print(f"🎵 Opening track: {track_url}")
            
            driver.get(track_url)
            time.sleep(4)
            
            # Look for more button
            more_buttons = driver.find_elements(By.CSS_SELECTOR, "button[data-testid='more-button']")
            if not more_buttons:
                return {"error": "No more button found"}
            
            print("🔘 Clicking more button...")
            driver.execute_script("arguments[0].click();", more_buttons[0])
            time.sleep(3)
            
            # Look for credits option
            body_text = driver.find_element(By.TAG_NAME, "body").text.lower()
            if "view credits" in body_text or "show credits" in body_text or "credits" in body_text:
                print("✅ Found credits option!")
                
                # Try to click credits
                try:
                    credits_element = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, "//*[contains(text(), 'View credits') or contains(text(), 'Show credits') or contains(text(), 'Credits')]"))
                    )
                    driver.execute_script("arguments[0].click();", credits_element)
                    time.sleep(5)
                    
                    # Check if we got to credits page
                    final_text = driver.find_element(By.TAG_NAME, "body").text
                    if "written by" in final_text.lower() or "produced by" in final_text.lower():
                        print("✅ Successfully accessed credits page!")
                        return {"success": True, "message": "Credits page accessible"}
                    else:
                        return {"error": "Credits click worked but no credits visible"}
                        
                except TimeoutException:
                    return {"error": "Found credits option but couldn't click it"}
            else:
                return {"error": "No credits option found in dropdown"}
                
        except Exception as e:
            return {"error": str(e)}
    
    def close(self):
        """Close the driver using ChromeDriverManager's cleanup"""
        try:
            if self.chrome_manager:
                self.chrome_manager.close()
                print("✅ Closed Chrome driver via ChromeDriverManager")
        except:
            pass

def main():
    """Main function to test the automation"""
    automation = SpotifyAutomation()
    
    # Test the automation
    print("\n🧪 Testing Spotify automation...")
    result = automation.test_spotify_credits("Anti-Hero", "Taylor Swift")
    
    print(f"\n🏆 Test Result: {result}")
    
    automation.close()

if __name__ == "__main__":
    main() 