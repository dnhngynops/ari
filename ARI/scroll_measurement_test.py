#!/usr/bin/env python3
"""
Scroll Measurement Test
Interactive script to help figure out the right scroll distance for POLLEN playlist
"""

import os
import sys
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, "core"))

from core.utils.chrome_driver_manager import ChromeDriverManager

class ScrollMeasurementTester:
    """Interactive scroll measurement tool"""
    
    def __init__(self):
        self.driver = None
        self.wait = None
    
    def setup_driver(self):
        """Set up Chrome driver"""
        print("🚀 Setting up Chrome driver...")
        
        try:
            chrome_manager = ChromeDriverManager(headless=False, use_project_profile=True)
            self.driver = chrome_manager.get_driver()
            
            if not self.driver:
                print("❌ Failed to get Chrome driver")
                return False
            
            self.wait = WebDriverWait(self.driver, 20)
            print("✅ Chrome driver setup complete!")
            return True
            
        except Exception as e:
            print(f"❌ Failed to setup Chrome driver: {e}")
            return False
    
    def load_playlist(self):
        """Load POLLEN playlist"""
        playlist_url = "https://open.spotify.com/playlist/37i9dQZF1DWWBHeXOYZf74"
        print(f"🎵 Loading POLLEN playlist...")
        
        try:
            self.driver.get(playlist_url)
            time.sleep(5)
            
            # Wait for tracks to appear
            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='tracklist-row']")))
            print("✅ Playlist loaded!")
            return True
            
        except Exception as e:
            print(f"❌ Failed to load playlist: {e}")
            return False
    
    def get_scroll_info(self):
        """Get current scroll position and visible tracks"""
        try:
            # Get scroll position
            scroll_y = self.driver.execute_script("return window.pageYOffset;")
            
            # Get visible tracks
            tracks = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='tracklist-row']")
            
            # Try to get track numbers for first and last visible tracks
            first_track_num = "?"
            last_track_num = "?"
            
            if tracks:
                try:
                    # First track
                    first_span = tracks[0].find_element(By.CSS_SELECTOR, "span:first-child")
                    first_text = first_span.text.strip()
                    if first_text.isdigit():
                        first_track_num = first_text
                    
                    # Last track
                    last_span = tracks[-1].find_element(By.CSS_SELECTOR, "span:first-child")
                    last_text = last_span.text.strip()
                    if last_text.isdigit():
                        last_track_num = last_text
                except:
                    pass
            
            return {
                'scroll_y': scroll_y,
                'total_tracks': len(tracks),
                'first_track': first_track_num,
                'last_track': last_track_num
            }
            
        except Exception as e:
            print(f"❌ Error getting scroll info: {e}")
            return None
    
    def show_current_state(self):
        """Show current scroll state"""
        info = self.get_scroll_info()
        if info:
            print(f"📊 CURRENT STATE:")
            print(f"   🖱️  Scroll Position: {info['scroll_y']}px")
            print(f"   📋 Total Tracks Loaded: {info['total_tracks']}")
            print(f"   🔝 First Visible Track: #{info['first_track']}")
            print(f"   🔽 Last Visible Track: #{info['last_track']}")
        return info
    
    def test_scroll_amount(self, pixels):
        """Test scrolling by specific pixel amount"""
        print(f"\n🔄 Testing scroll by {pixels}px...")
        
        print("BEFORE scroll:")
        before_info = self.show_current_state()
        
        # Perform the scroll
        self.driver.execute_script(f"window.scrollBy(0, {pixels});")
        time.sleep(3)  # Wait for any loading
        
        print("\nAFTER scroll:")
        after_info = self.show_current_state()
        
        if before_info and after_info:
            scroll_change = after_info['scroll_y'] - before_info['scroll_y']
            track_change = after_info['total_tracks'] - before_info['total_tracks']
            
            print(f"\n📈 CHANGES:")
            print(f"   🖱️  Scroll moved: {scroll_change}px")
            print(f"   📋 New tracks loaded: +{track_change}")
            print(f"   🎯 First track changed: #{before_info['first_track']} → #{after_info['first_track']}")
        
        return after_info
    
    def interactive_test(self):
        """Interactive scroll testing"""
        print("\n🧪 INTERACTIVE SCROLL TESTING")
        print("=" * 50)
        print("We'll test different scroll amounts to find the sweet spot!")
        
        # Show initial state
        print("\n📍 STARTING STATE:")
        self.show_current_state()
        
        # Test different scroll amounts
        test_amounts = [300, 500, 800, 1000, 1200, 1500]
        
        for pixels in test_amounts:
            print(f"\n" + "="*60)
            input(f"Press ENTER to test scrolling by {pixels}px...")
            
            info = self.test_scroll_amount(pixels)
            
            response = input(f"\n❓ Can you see track #27 at the top now? (y/n/s to stop): ").lower()
            
            if response == 'y':
                print(f"🎉 SUCCESS! {pixels}px seems to be the right amount!")
                print(f"🎯 RECOMMENDATION: Use {pixels}px scroll increments")
                break
            elif response == 's':
                print("🛑 Stopping test...")
                break
            else:
                print("🔄 Continuing to next test amount...")
        
        print(f"\n📊 FINAL STATE:")
        self.show_current_state()
    
    def close(self):
        """Close the browser"""
        if self.driver:
            print("🔚 Closing browser...")
            self.driver.quit()

def main():
    """Main interactive testing"""
    print("🔍 SCROLL MEASUREMENT TESTER")
    print("=" * 40)
    print("This will help us figure out the right scroll distance!")
    print()
    
    tester = ScrollMeasurementTester()
    
    try:
        # Set up browser
        if not tester.setup_driver():
            return
        
        # Load playlist
        if not tester.load_playlist():
            return
        
        # Run interactive test
        tester.interactive_test()
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        tester.close()

if __name__ == "__main__":
    main() 