#!/usr/bin/env python3
"""
Find Playlist Container
Identify and test the correct scrollable container for Spotify playlist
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

class PlaylistContainerFinder:
    """Find the correct scrollable container for Spotify playlist"""
    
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
    
    def find_scrollable_containers(self):
        """Find all potentially scrollable containers"""
        print("\n🔍 Searching for scrollable containers...")
        
        # Common selectors for Spotify playlist containers
        container_selectors = [
            "[data-testid='playlist-tracklist']",
            "[data-testid='tracklist']",
            "[role='table']",
            "[role='grid']",
            ".tracklist",
            ".main-view",
            ".main-view-container",
            "[data-testid='main']",
            "[data-overlayscrollbars-viewport]",
            ".os-viewport",
        ]
        
        found_containers = []
        
        for selector in container_selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                for i, element in enumerate(elements):
                    # Check if element has scroll capability
                    has_overflow = self.driver.execute_script("""
                        var el = arguments[0];
                        var style = window.getComputedStyle(el);
                        return style.overflow === 'scroll' || style.overflow === 'auto' || 
                               style.overflowY === 'scroll' || style.overflowY === 'auto' ||
                               el.scrollHeight > el.clientHeight;
                    """, element)
                    
                    if has_overflow:
                        scroll_height = self.driver.execute_script("return arguments[0].scrollHeight;", element)
                        client_height = self.driver.execute_script("return arguments[0].clientHeight;", element)
                        
                        container_info = {
                            'selector': selector,
                            'index': i,
                            'element': element,
                            'scroll_height': scroll_height,
                            'client_height': client_height,
                            'scrollable_height': scroll_height - client_height
                        }
                        found_containers.append(container_info)
                        
                        print(f"   ✅ Found: {selector}[{i}] - Scrollable height: {container_info['scrollable_height']}px")
                        
            except Exception as e:
                continue
        
        print(f"\n📊 Found {len(found_containers)} scrollable containers")
        return found_containers
    
    def test_container_scroll(self, container_info, scroll_amount=500):
        """Test scrolling a specific container"""
        print(f"\n🧪 Testing scroll on: {container_info['selector']}[{container_info['index']}]")
        
        element = container_info['element']
        
        # Get initial scroll position
        initial_scroll = self.driver.execute_script("return arguments[0].scrollTop;", element)
        
        # Get initial track count
        initial_tracks = len(self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='tracklist-row']"))
        
        print(f"   📍 Initial scroll: {initial_scroll}px")
        print(f"   📋 Initial tracks: {initial_tracks}")
        
        # Perform scroll
        self.driver.execute_script(f"arguments[0].scrollTop += {scroll_amount};", element)
        time.sleep(3)  # Wait for potential loading
        
        # Get new scroll position
        new_scroll = self.driver.execute_script("return arguments[0].scrollTop;", element)
        
        # Get new track count
        new_tracks = len(self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='tracklist-row']"))
        
        scroll_change = new_scroll - initial_scroll
        track_change = new_tracks - initial_tracks
        
        print(f"   📈 Scroll moved: {scroll_change}px")
        print(f"   📋 New tracks: +{track_change} (now {new_tracks} total)")
        
        # Check if first/last visible tracks changed
        try:
            tracks = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='tracklist-row']")
            if tracks:
                first_track_num = "?"
                last_track_num = "?"
                
                try:
                    first_span = tracks[0].find_element(By.CSS_SELECTOR, "span:first-child")
                    first_text = first_span.text.strip()
                    if first_text.isdigit():
                        first_track_num = first_text
                except:
                    pass
                
                try:
                    last_span = tracks[-1].find_element(By.CSS_SELECTOR, "span:first-child")
                    last_text = last_span.text.strip()
                    if last_text.isdigit():
                        last_track_num = last_text
                except:
                    pass
                
                print(f"   🎵 Visible tracks: #{first_track_num} to #{last_track_num}")
        except:
            pass
        
        success = scroll_change > 0 or track_change > 0
        print(f"   {'✅' if success else '❌'} Scroll test: {'SUCCESS' if success else 'FAILED'}")
        
        return {
            'scroll_change': scroll_change,
            'track_change': track_change,
            'success': success
        }
    
    def find_best_container(self):
        """Find and test all containers to identify the best one"""
        print("\n🎯 FINDING BEST SCROLLABLE CONTAINER")
        print("=" * 50)
        
        containers = self.find_scrollable_containers()
        
        if not containers:
            print("❌ No scrollable containers found!")
            return None
        
        best_container = None
        best_score = 0
        
        for container in containers:
            print(f"\n" + "-" * 40)
            test_result = self.test_container_scroll(container)
            
            # Score based on scroll movement and track loading
            score = 0
            if test_result['scroll_change'] > 0:
                score += 2
            if test_result['track_change'] > 0:
                score += 3
            
            print(f"   🏆 Score: {score}/5")
            
            if score > best_score:
                best_score = score
                best_container = container
        
        if best_container:
            print(f"\n🎉 BEST CONTAINER FOUND!")
            print(f"   Selector: {best_container['selector']}[{best_container['index']}]")
            print(f"   Score: {best_score}/5")
            print(f"   Scrollable Height: {best_container['scrollable_height']}px")
        else:
            print(f"\n❌ No working container found")
        
        return best_container
    
    def close(self):
        """Close the browser"""
        if self.driver:
            print("\n🔚 Closing browser...")
            self.driver.quit()

def main():
    """Main container finding function"""
    print("🔍 PLAYLIST CONTAINER FINDER")
    print("=" * 40)
    print("Finding the correct scrollable container for Spotify playlist")
    print()
    
    finder = PlaylistContainerFinder()
    
    try:
        # Set up browser
        if not finder.setup_driver():
            return
        
        # Load playlist
        if not finder.load_playlist():
            return
        
        # Find the best container
        best_container = finder.find_best_container()
        
        if best_container:
            print(f"\n🎯 RECOMMENDATION:")
            print(f"Use this selector for scrolling: {best_container['selector']}")
            print(f"Index: {best_container['index']}")
            print(f"Scroll with: element.scrollTop += pixels")
        
    except Exception as e:
        print(f"❌ Container finding failed: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        finder.close()

if __name__ == "__main__":
    main() 