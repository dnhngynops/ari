#!/usr/bin/env python3
"""
Spotify Playlist Automation - Manual Process Replication
Mimics exact manual steps: click first song, scroll to bottom, shift+click last, right-click, add to playlist
"""

import os
import sys
import time
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from core.utils.chrome_driver_manager import ChromeDriverManager

class SpotifyPlaylistReplicator:
    """Replicates exact manual process for copying Spotify playlists"""
    
    def __init__(self, headless=False):
        self.headless = headless
        self.driver = None
        self.wait = None
        
    def setup_driver(self):
        """Set up Chrome driver with user profile"""
        print("🚀 Setting up Chrome driver with user profile...")
        
        try:
            # Use ChromeDriverManager for profile handling (don't be too aggressive with process killing)
            chrome_manager = ChromeDriverManager(headless=self.headless, use_project_profile=True)
            
            # Get the configured driver from ChromeDriverManager
            self.driver = chrome_manager.get_driver()
            
            if not self.driver:
                print("❌ Failed to get Chrome driver from ChromeDriverManager")
                return False
            
            # Test that the driver is working
            print("🔍 Testing driver functionality...")
            try:
                self.driver.get("https://www.google.com")
                time.sleep(2)
                print("✅ Driver test successful!")
            except Exception as e:
                print(f"❌ Driver test failed: {e}")
                return False
            
            self.wait = WebDriverWait(self.driver, 20)
            
            print("✅ Chrome driver setup complete!")
            return True
            
        except Exception as e:
            print(f"❌ Failed to setup Chrome driver: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def navigate_to_playlist(self, playlist_url):
        """Navigate to the editorial playlist"""
        print(f"🎵 Navigating to playlist: {playlist_url}")
        
        try:
            # Check if driver is still active
            if not self.driver:
                print("❌ Driver is not available")
                return False
            
            # Navigate to the playlist
            print("🌐 Loading Spotify playlist page...")
            self.driver.get(playlist_url)
            
            # Wait for page to load and tracks to appear
            print("⏳ Waiting for playlist to load...")
            
            # First wait for basic page load
            time.sleep(5)
            
            # Then wait for track elements to appear
            try:
                self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='tracklist-row']")))
                print("✅ Track list elements found!")
            except Exception as e:
                print(f"⚠️ Tracks not found with primary selector, trying fallback...")
                # Try alternative selectors
                try:
                    self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "[role='row']")))
                    print("✅ Track elements found with fallback selector!")
                except Exception as e2:
                    print(f"❌ No track elements found: {e2}")
                    return False
            
            # Additional wait for full page load
            time.sleep(3)
            
            # Verify we can see some tracks
            track_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='tracklist-row']")
            if len(track_elements) == 0:
                track_elements = self.driver.find_elements(By.CSS_SELECTOR, "[role='row']")
            
            print(f"📊 Found {len(track_elements)} initial track elements")
            
            if len(track_elements) == 0:
                print("❌ No tracks found on the page")
                return False
            
            print("✅ Playlist loaded successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Failed to navigate to playlist: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def perform_manual_copy_process(self, target_playlist_name):
        """NEW HYBRID APPROACH: Extract track data from HTML, then use API to add tracks"""
        print("🎯 Starting HYBRID APPROACH...")
        print("   🌐 Step 1: Use Selenium to extract track data from HTML")
        print("   🎵 Step 2: Use Spotify API to add tracks directly to playlist")
        
        try:
            # STEP 1: Load all tracks and extract data from HTML
            print("\n1️⃣ EXTRACTING TRACK DATA FROM HTML...")
            
            # First, ensure all tracks are loaded
            print("   🔄 Loading all tracks...")
            initial_count = len(self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='tracklist-row']"))
            print(f"   📊 Starting with {initial_count} tracks")
            
            # Aggressive loading to get ALL tracks
            previous_count = 0
            current_count = initial_count
            max_attempts = 15
            
            for attempt in range(1, max_attempts + 1):
                print(f"   🔄 Loading attempt {attempt}/{max_attempts}...")
                
                # Multiple scroll methods
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)
                
                current_count = len(self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='tracklist-row']"))
                print(f"   📈 Now showing {current_count} tracks")
                
                if current_count == previous_count:
                    consecutive_same = getattr(self, '_consecutive_same_count', 0) + 1
                    self._consecutive_same_count = consecutive_same
                    if consecutive_same >= 3:
                        print(f"   ✅ All tracks loaded! Final count: {current_count}")
                        break
                else:
                    self._consecutive_same_count = 0
                
                previous_count = current_count
            
            # STEP 2: Extract track information from HTML
            print(f"\n2️⃣ PARSING {current_count} TRACKS FROM HTML...")
            
            track_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='tracklist-row']")
            extracted_tracks = []
            
            for i, track_element in enumerate(track_elements, 1):
                try:
                    # Extract track name
                    track_name_element = track_element.find_element(By.CSS_SELECTOR, "[data-testid='internal-track-link']")
                    track_name = track_name_element.text.strip()
                    
                    # Extract artist name - try multiple selectors
                    artist_name = ""
                    artist_selectors = [
                        "[data-testid='internal-track-link'] + span a",
                        "a[href*='/artist/']",
                        "span:nth-of-type(2) a",
                        "div:nth-of-type(2) a"
                    ]
                    
                    for selector in artist_selectors:
                        try:
                            artist_elements = track_element.find_elements(By.CSS_SELECTOR, selector)
                            if artist_elements:
                                # Handle multiple artists
                                artists = [elem.text.strip() for elem in artist_elements if elem.text.strip()]
                                artist_name = ", ".join(artists)
                                break
                        except:
                            continue
                    
                    # Try to extract Spotify URI if available (faster than search)
                    spotify_uri = ""
                    try:
                        # Look for track URI in data attributes or href
                        track_link = track_element.find_element(By.CSS_SELECTOR, "[data-testid='internal-track-link']")
                        href = track_link.get_attribute("href")
                        if href and "/track/" in href:
                            track_id = href.split("/track/")[-1].split("?")[0]
                            spotify_uri = f"spotify:track:{track_id}"
                    except:
                        pass
                    
                    if track_name and artist_name:
                        track_data = {
                            'name': track_name,
                            'artist': artist_name,
                            'spotify_uri': spotify_uri,
                            'position': i
                        }
                        extracted_tracks.append(track_data)
                        
                        if i <= 5 or i % 20 == 0:  # Show first 5 and every 20th
                            print(f"   📋 Track {i:2d}: '{track_name}' by '{artist_name}'")
                    
                except Exception as e:
                    print(f"   ⚠️ Failed to extract track {i}: {e}")
                    continue
            
            print(f"   ✅ Successfully extracted {len(extracted_tracks)} tracks from HTML!")
            
            if len(extracted_tracks) == 0:
                print("   ❌ No tracks extracted - cannot proceed")
                return False, 0
            
            # STEP 3: Use Spotify API to add tracks to target playlist
            print(f"\n3️⃣ ADDING {len(extracted_tracks)} TRACKS VIA SPOTIFY API...")
            
            # Find the target playlist ID
            target_playlist_id = None
            playlists = self.api_manager.sp.current_user_playlists(limit=50)
            
            for playlist in playlists['items']:
                if playlist['name'] == target_playlist_name:
                    target_playlist_id = playlist['id']
                    break
            
            if not target_playlist_id:
                print(f"   ❌ Target playlist '{target_playlist_name}' not found")
                return False, 0
            
            print(f"   ✅ Found target playlist: {target_playlist_id}")
            
            # Resolve tracks to Spotify URIs (for those we don't have)
            resolved_uris = []
            search_needed = 0
            direct_uris = 0
            
            for track in extracted_tracks:
                if track['spotify_uri']:
                    # We already have the URI from the HTML
                    resolved_uris.append(track['spotify_uri'])
                    direct_uris += 1
                else:
                    # Need to search for the track
                    search_needed += 1
                    try:
                        search_query = f"track:\"{track['name']}\" artist:\"{track['artist']}\""
                        results = self.api_manager.sp.search(search_query, type='track', limit=1)
                        
                        if results['tracks']['items']:
                            track_uri = results['tracks']['items'][0]['uri']
                            resolved_uris.append(track_uri)
                            
                            if search_needed <= 3:  # Show first few searches
                                print(f"   🔍 Found: '{track['name']}' -> {track_uri}")
                        else:
                            print(f"   ❌ Not found: '{track['name']}' by '{track['artist']}'")
                    
                    except Exception as e:
                        print(f"   ⚠️ Search failed for '{track['name']}': {e}")
            
            print(f"   📊 Track Resolution Summary:")
            print(f"       Direct URIs: {direct_uris}")
            print(f"       Searched: {search_needed}")
            print(f"       Resolved: {len(resolved_uris)}")
            
            # Add tracks to playlist in batches (Spotify API limit is 100 per request)
            if resolved_uris:
                batch_size = 100
                added_count = 0
                
                for i in range(0, len(resolved_uris), batch_size):
                    batch = resolved_uris[i:i + batch_size]
                    
                    try:
                        self.api_manager.sp.playlist_add_items(target_playlist_id, batch)
                        added_count += len(batch)
                        print(f"   ✅ Added batch {i//batch_size + 1}: {len(batch)} tracks")
                        
                        # Brief pause between batches
                        if len(resolved_uris) > batch_size:
                            time.sleep(0.5)
                    
                    except Exception as e:
                        print(f"   ❌ Failed to add batch {i//batch_size + 1}: {e}")
                
                print(f"\n🎉 HYBRID APPROACH COMPLETE!")
                print(f"   📋 Extracted: {len(extracted_tracks)} tracks from HTML")
                print(f"   ✅ Added: {added_count} tracks to '{target_playlist_name}'")
                
                return True, added_count
            
            else:
                print("   ❌ No tracks resolved - cannot add to playlist")
                return False, 0
                
        except Exception as e:
            print(f"❌ Hybrid approach failed: {e}")
            import traceback
            traceback.print_exc()
            return False, 0
    
    def _continue_with_playlist_menu(self, target_playlist_name, selected_count):
        """Helper to continue the process after selecting all tracks"""
        try:
            # STEP 5: Click "Add to playlist"
            print("\n5️⃣ Looking for 'Add to playlist' option...")
            
            # Wait for context menu and find "Add to playlist"
            add_to_playlist = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), 'Add to playlist')]")))
            
            # Hover over "Add to playlist" to show submenu
            actions = ActionChains(self.driver)
            actions.move_to_element(add_to_playlist).perform()
            time.sleep(2)
            
            print("   ✅ 'Add to playlist' menu opened!")
            
            # STEP 6: Find and click target playlist
            print(f"\n6️⃣ Looking for target playlist: '{target_playlist_name}'...")
            
            # Wait for submenu with playlists
            time.sleep(3)
            
            # Find target playlist and click it
            playlist_text = self.wait.until(EC.element_to_be_clickable((By.XPATH, f"//span[contains(text(), '{target_playlist_name}')]")))
            
            # Try JavaScript click (most reliable)
            self.driver.execute_script("arguments[0].click();", playlist_text)
            print(f"   ✅ Clicked '{target_playlist_name}'!")
            
            # Wait for operation to complete
            time.sleep(5)
            
            print("\n🎉 MANUAL PROCESS REPLICATION COMPLETE!")
            print(f"   📋 ALL {selected_count} songs copied to '{target_playlist_name}'")
            
            return True, selected_count
            
        except Exception as e:
            print(f"❌ Menu navigation failed: {e}")
            return False, 0
    
    def close(self):
        """Close the browser"""
        if self.driver:
            print("🔚 Closing browser...")
            self.driver.quit()


class SpotifyAPIManager:
    """Manage Spotify API operations"""
    
    def __init__(self):
        load_dotenv()
        self.sp = None
        self.setup_spotify()
    
    def setup_spotify(self):
        """Set up Spotify API client"""
        print("🎵 Setting up Spotify API...")
        
        client_id = os.getenv('SPOTIFY_CLIENT_ID')
        client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
        redirect_uri = "http://localhost:8888/callback"
        
        if not client_id or not client_secret:
            raise ValueError("Missing Spotify credentials in .env file")
        
        scope = "playlist-modify-public playlist-modify-private playlist-read-private"
        
        auth_manager = SpotifyOAuth(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
            scope=scope
        )
        
        self.sp = spotipy.Spotify(auth_manager=auth_manager)
        print("✅ Spotify API setup complete!")
    
    def get_or_create_playlist(self, playlist_name):
        """Find existing playlist or create new one"""
        print(f"🔍 Looking for playlist: '{playlist_name}'...")
        
        # Get user's playlists
        user_playlists = self.sp.current_user_playlists()
        
        # Check if playlist already exists
        for playlist in user_playlists['items']:
            if playlist['name'] == playlist_name:
                print(f"✅ Found existing playlist: '{playlist_name}' ({playlist['id']})")
                return playlist['id']
        
        # Create new playlist if not found
        print(f"➕ Creating new playlist: '{playlist_name}'...")
        user_id = self.sp.current_user()['id']
        
        new_playlist = self.sp.user_playlist_create(
            user_id,
            playlist_name,
            description=f"Auto-created from POLLEN editorial playlist on {datetime.now().strftime('%Y-%m-%d')}"
        )
        
        print(f"✅ Created new playlist: '{playlist_name}' ({new_playlist['id']})")
        return new_playlist['id']
    
    def get_playlist_track_count(self, playlist_id):
        """Get current track count of playlist"""
        playlist = self.sp.playlist(playlist_id)
        return playlist['tracks']['total']


def main():
    """Main automation function"""
    print("🤖 SPOTIFY PLAYLIST MANUAL PROCESS AUTOMATION")
    print("=" * 60)
    print("🎯 Replicating your exact manual steps:")
    print("   1. Click first song")
    print("   2. Scroll to bottom (loads all tracks)")
    print("   3. Shift+click last song (selects all)")
    print("   4. Right-click for context menu")
    print("   5. Add to playlist")
    print("=" * 60)
    
    # Configuration
    editorial_playlist_url = "https://open.spotify.com/playlist/37i9dQZF1DWWBHeXOYZf74"  # POLLEN
    timestamp = datetime.now().strftime('%H%M%S')  # Add timestamp for uniqueness
    target_playlist_name = f"pollen-test-{timestamp}"  # Fresh playlist each time
    
    print(f"📋 Source: POLLEN Editorial Playlist")
    print(f"🎯 Target: '{target_playlist_name}'")
    
    # Initialize components
    api_manager = SpotifyAPIManager()
    replicator = SpotifyPlaylistReplicator(headless=False)  # Keep visible to watch process
    
    try:
        # Set up browser
        if not replicator.setup_driver():
            print("❌ Failed to setup browser")
            return False
        
        # Ensure target playlist exists
        playlist_id = api_manager.get_or_create_playlist(target_playlist_name)
        initial_count = api_manager.get_playlist_track_count(playlist_id)
        print(f"📊 Target playlist current track count: {initial_count}")
        
        # Navigate to editorial playlist
        if not replicator.navigate_to_playlist(editorial_playlist_url):
            print("❌ Failed to navigate to playlist")
            return False
        
        # Perform the manual replication process
        success, tracks_copied = replicator.perform_manual_copy_process(target_playlist_name)
        
        if success:
            # Verify results
            time.sleep(5)  # Wait for Spotify to process
            final_count = api_manager.get_playlist_track_count(playlist_id)
            new_tracks = final_count - initial_count
            
            print(f"\n📊 RESULTS:")
            print(f"   🎵 Tracks processed: {tracks_copied}")
            print(f"   📈 Playlist before: {initial_count} tracks")
            print(f"   📈 Playlist after: {final_count} tracks")
            print(f"   ➕ New tracks added: {new_tracks}")
            
            if new_tracks > 0:
                print(f"\n🎉 SUCCESS! Manual process automation complete!")
                print(f"   ✅ {new_tracks} tracks successfully copied")
                print(f"   📋 Target playlist: '{target_playlist_name}'")
            else:
                print(f"\n⚠️ No new tracks added - playlist may already contain these songs")
        else:
            print(f"\n❌ Manual process replication failed")
        
        return success
        
    except Exception as e:
        print(f"❌ Automation failed: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        replicator.close()


if __name__ == "__main__":
    success = main()
    if success:
        print(f"\n🎯 NEXT STEPS:")
        print("1. ✅ Manual process successfully automated!")
        print("2. 🔄 Test with other editorial playlists")
        print("3. 📅 Schedule for Friday playlist updates")
        print("4. 🚀 Scale to all 19 curated playlists")
    else:
        print(f"\n❌ Automation failed. Check errors above.") 