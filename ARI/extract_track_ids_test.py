#!/usr/bin/env python3
"""
Simple Track ID Extractor
Test script to extract Spotify track IDs from playlist HTML
"""

import os
import sys
import time
from datetime import datetime
from typing import List, Dict, Optional

# Selenium imports
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from core.utils.chrome_driver_manager import ChromeDriverManager

class SimpleTrackExtractor:
    """Simple track ID extractor for testing"""
    
    def __init__(self):
        self.driver = None
        self.wait = None
    
    def setup_driver(self):
        """Setup Chrome driver for Spotify access"""
        print("🚀 Setting up Chrome driver...")
        try:
            chrome_manager = ChromeDriverManager()
            self.driver = chrome_manager.get_driver()
            
            if self.driver is None:
                print("❌ Chrome driver is None")
                return False
                
            # Setup WebDriverWait
            self.wait = WebDriverWait(self.driver, 20)
                
            # Test the driver
            try:
                self.driver.get("https://www.google.com")
                print("✅ Chrome driver setup complete!")
                return True
            except Exception as e:
                print(f"❌ Chrome driver test failed: {e}")
                return False
                
        except Exception as e:
            print(f"❌ Failed to setup Chrome driver: {e}")
            self.driver = None
            return False
    
    def load_playlist(self, url):
        """Load the Spotify playlist page"""
        # Setup driver first if not already done
        if not hasattr(self, 'driver') or self.driver is None:
            if not self.setup_driver():
                return False
        
        print(f"🎵 Loading playlist: {url}")
        try:
            self.driver.get(url)
            time.sleep(5)  # Wait for page to load
            print("✅ Playlist loaded!")
            return True
        except Exception as e:
            print(f"❌ Failed to load playlist: {e}")
            return False
    
    def click_and_play_track(self, track_number):
        """Click on a specific track to play it WITHOUT navigating away from playlist"""
        try:
            print(f"   🎵 Playing track #{track_number} (staying on playlist page)...")
            
            tracks = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='tracklist-row']")
            if track_number <= len(tracks):
                target_track = tracks[track_number - 1]  # Convert to 0-based index
                
                # Store current URL to verify we don't navigate away
                original_url = self.driver.current_url
                
                # Method 1: Try to hover over the track to reveal play button
                try:
                    from selenium.webdriver.common.action_chains import ActionChains
                    actions = ActionChains(self.driver)
                    
                    # Hover over the track row to reveal play controls
                    actions.move_to_element(target_track).perform()
                    time.sleep(1)  # Wait for hover effects
                    
                    # Look for a play button that appears on hover
                    play_button_selectors = [
                        "[data-testid='play-button']",
                        "button[aria-label*='Play']",
                        ".play-button",
                        "[aria-label*='play']",
                        "button[title*='Play']"
                    ]
                    
                    for selector in play_button_selectors:
                        try:
                            play_button = target_track.find_element(By.CSS_SELECTOR, selector)
                            if play_button.is_displayed():
                                play_button.click()
                                print(f"   ✅ Clicked play button for track #{track_number}")
                                time.sleep(2)
                                
                                # Verify we didn't navigate away
                                if self.driver.current_url == original_url:
                                    return True
                                else:
                                    print(f"   ❌ Navigation detected! Returning to playlist...")
                                    self.driver.get(original_url)
                                    time.sleep(3)
                                    return False
                        except:
                            continue
                
                except Exception as e:
                    print(f"   ⚠️ Hover method failed: {e}")
                
                # Method 2: Try clicking the track number area (usually safe)
                try:
                    # Look for the track number column (usually doesn't navigate)
                    track_number_element = target_track.find_element(By.CSS_SELECTOR, "span:first-child")
                    if track_number_element.text.strip().isdigit():
                        track_number_element.click()
                        print(f"   ✅ Clicked track number for track #{track_number}")
                        time.sleep(2)
                        
                        # Verify we didn't navigate away
                        if self.driver.current_url == original_url:
                            return True
                        else:
                            print(f"   ❌ Navigation detected! Returning to playlist...")
                            self.driver.get(original_url)
                            time.sleep(3)
                            return False
                
                except Exception as e:
                    print(f"   ⚠️ Track number click failed: {e}")
                
                # Method 3: Try double-clicking the row (sometimes plays without navigating)
                try:
                    actions = ActionChains(self.driver)
                    actions.double_click(target_track).perform()
                    print(f"   ✅ Double-clicked track #{track_number}")
                    time.sleep(2)
                    
                    # Verify we didn't navigate away
                    if self.driver.current_url == original_url:
                        return True
                    else:
                        print(f"   ❌ Navigation detected! Returning to playlist...")
                        self.driver.get(original_url)
                        time.sleep(3)
                        return False
                
                except Exception as e:
                    print(f"   ⚠️ Double-click failed: {e}")
                
                # Method 4: Just scroll to the track without clicking (still simulates engagement)
                try:
                    self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", target_track)
                    print(f"   ✅ Scrolled to track #{track_number} (no-click engagement)")
                    time.sleep(2)
                    return True
                    
                except Exception as e:
                    print(f"   ⚠️ Scroll engagement failed: {e}")
                
                print(f"   ❌ All methods failed for track #{track_number}")
                return False
                    
            else:
                print(f"   ⚠️ Track #{track_number} not available (only {len(tracks)} tracks loaded)")
                return False
                
        except Exception as e:
            print(f"   ❌ Failed to interact with track #{track_number}: {e}")
            
            # Emergency: Make sure we're still on the playlist page
            try:
                if "playlist/37i9dQZF1DWWBHeXOYZf74" not in self.driver.current_url:
                    print("   🚨 EMERGENCY: Navigated away! Returning to playlist...")
                    self.driver.get("https://open.spotify.com/playlist/37i9dQZF1DWWBHeXOYZf74")
                    time.sleep(5)
            except:
                pass
            
            return False

    def human_like_scrolling_pause(self, pause_duration=20):
        """Pause like a human listening to music"""
        print(f"   ⏳ Pausing for {pause_duration} seconds (simulating human listening)...")
        
        # Break the pause into smaller chunks with progress updates
        for remaining in range(pause_duration, 0, -5):
            time.sleep(5)
            if remaining > 5:
                print(f"   ⏰ {remaining} seconds remaining...")
        
        print("   ✅ Pause complete - continuing...")

    def load_all_tracks_pure_slow_scroll(self):
        """Pure slow scrolling approach using the correct playlist container"""
        print("🐌 PURE SLOW SCROLLING APPROACH - CONTAINER VERSION")
        print("   Strategy: Sequential loading using correct scrollable container")
        print("   Container: [data-overlayscrollbars-viewport][2]")
        print("   Method: 500px increments (proven to load ~9 tracks each)")
        
        target_tracks = 185
        scroll_increment = 500  # Proven effective amount
        scroll_wait = 3  # 3 seconds between scrolls
        max_scroll_attempts = 30  # Should be enough for 185 tracks
        
        print(f"   📏 Scroll increment: {scroll_increment}px")
        print(f"   ⏱️  Wait between scrolls: {scroll_wait}s")
        print(f"   🔄 Max scroll attempts: {max_scroll_attempts}")
        
        # Find the correct scrollable container
        print("\n📍 Finding the playlist container...")
        try:
            containers = self.driver.find_elements(By.CSS_SELECTOR, "[data-overlayscrollbars-viewport]")
            if len(containers) < 3:
                print(f"❌ Expected at least 3 containers, found {len(containers)}")
                return 0
            
            playlist_container = containers[2]  # Index 2 as discovered
            print(f"✅ Found playlist container (index 2)")
            
            # Verify it's scrollable
            scroll_height = self.driver.execute_script("return arguments[0].scrollHeight;", playlist_container)
            client_height = self.driver.execute_script("return arguments[0].clientHeight;", playlist_container)
            scrollable_height = scroll_height - client_height
            
            print(f"   📊 Container scroll height: {scroll_height}px")
            print(f"   📊 Container client height: {client_height}px") 
            print(f"   📊 Scrollable space: {scrollable_height}px")
            
        except Exception as e:
            print(f"❌ Failed to find playlist container: {e}")
            return 0
        
        # Reset container to top
        print("\n📍 Resetting container to top...")
        self.driver.execute_script("arguments[0].scrollTop = 0;", playlist_container)
        time.sleep(2)
        
        # Track our progress
        previous_count = 0
        no_progress_streak = 0
        total_scrolls = 0
        
        for scroll_attempt in range(1, max_scroll_attempts + 1):
            # Check current track count
            current_tracks = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='tracklist-row']")
            current_count = len(current_tracks)
            
            # Get current scroll position
            current_scroll = self.driver.execute_script("return arguments[0].scrollTop;", playlist_container)
            
            # Progress update every 3 scrolls or when tracks change
            if scroll_attempt % 3 == 0 or current_count != previous_count:
                print(f"   📊 Scroll {scroll_attempt:2d}/{max_scroll_attempts}: {current_count} tracks loaded (scroll: {current_scroll}px)")
                
                # Check if we've reached our target
                if current_count >= target_tracks - 5:  # Within 5 of target
                    print(f"   🎉 SUCCESS! Loaded {current_count} tracks (target: {target_tracks})")
                    break
            
            # Track progress
            if current_count > previous_count:
                tracks_added = current_count - previous_count
                if tracks_added > 0:
                    print(f"   📈 +{tracks_added} tracks loaded (now {current_count} total)")
                no_progress_streak = 0
            else:
                no_progress_streak += 1
            
            # If no progress for too long, we might be done
            if no_progress_streak >= 8:  # 8 scrolls with no progress
                print(f"   🛑 No progress for {no_progress_streak} scrolls")
                
                # Check if we're at the bottom of the container
                max_scroll = self.driver.execute_script("return arguments[0].scrollHeight - arguments[0].clientHeight;", playlist_container)
                if current_scroll >= max_scroll - 100:  # Within 100px of bottom
                    print(f"   ✅ Reached bottom of container (scroll: {current_scroll}/{max_scroll})")
                    break
                else:
                    print(f"   🔄 Not at bottom yet, trying final push...")
                    # Jump to bottom to make sure we get everything
                    self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight;", playlist_container)
                    time.sleep(5)
                    
                    final_count = len(self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='tracklist-row']"))
                    if final_count > current_count:
                        print(f"   📈 Final push added {final_count - current_count} more tracks!")
                    break
            
            # Perform the container scroll
            self.driver.execute_script(f"arguments[0].scrollTop += {scroll_increment};", playlist_container)
            total_scrolls += 1
            
            # Wait between scrolls
            time.sleep(scroll_wait)
            
            previous_count = current_count
        
        final_count = len(self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='tracklist-row']"))
        final_scroll = self.driver.execute_script("return arguments[0].scrollTop;", playlist_container)
        
        print(f"\n🎯 CONTAINER SCROLLING COMPLETE!")
        print(f"   📊 Final track count: {final_count}")
        print(f"   🎯 Target: {target_tracks}")
        print(f"   📊 Success rate: {final_count/target_tracks*100:.1f}%")
        print(f"   🔄 Total scrolls performed: {total_scrolls}")
        print(f"   📏 Final scroll position: {final_scroll}px")
        print(f"   ⏱️  Total time: ~{total_scrolls * scroll_wait / 60:.1f} minutes")
        
        return final_count

    def load_all_tracks_progressive_extraction(self):
        """Progressive extraction approach - capture tracks from each virtual window"""
        print("🎯 PROGRESSIVE EXTRACTION APPROACH")
        print("   Strategy: Extract tracks after each scroll, before virtualization removes them")
        print("   Container: [data-overlayscrollbars-viewport][2]")
        print("   Method: 500px scrolls + immediate extraction")
        
        target_tracks = 185
        scroll_increment = 500
        scroll_wait = 3
        max_scroll_attempts = 25
        
        print(f"   📏 Scroll increment: {scroll_increment}px")
        print(f"   ⏱️  Wait between scrolls: {scroll_wait}s")
        print(f"   🔄 Max scroll attempts: {max_scroll_attempts}")
        
        # Find the playlist container
        print("\n📍 Finding the playlist container...")
        try:
            containers = self.driver.find_elements(By.CSS_SELECTOR, "[data-overlayscrollbars-viewport]")
            if len(containers) < 3:
                print(f"❌ Expected at least 3 containers, found {len(containers)}")
                return {}
            
            playlist_container = containers[2]
            print(f"✅ Found playlist container (index 2)")
            
        except Exception as e:
            print(f"❌ Failed to find playlist container: {e}")
            return {}
        
        # Reset to top
        self.driver.execute_script("arguments[0].scrollTop = 0;", playlist_container)
        time.sleep(2)
        
        # Track all extracted tracks (using position as key to avoid duplicates)
        all_tracks = {}  # position -> track_data
        scroll_position = 0
        
        for scroll_attempt in range(max_scroll_attempts):
            print(f"\n🔄 Scroll attempt {scroll_attempt + 1}/{max_scroll_attempts}")
            
            # Wait for content to load
            time.sleep(scroll_wait)
            
            # Extract all currently visible tracks
            try:
                track_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='tracklist-row']")
                print(f"   👁️  Visible tracks: {len(track_elements)}")
                
                # Extract data from each visible track
                tracks_extracted_this_round = 0
                for track_element in track_elements:
                    try:
                        # Get position number (more flexible approach)
                        position = None
                        try:
                            # Try different selectors for position
                            position_elem = track_element.find_element(By.CSS_SELECTOR, "span[class*='index']")
                            position_text = position_elem.text.strip()
                        except:
                            try:
                                # Alternative: look for any span with just numbers
                                spans = track_element.find_elements(By.TAG_NAME, "span")
                                for span in spans:
                                    text = span.text.strip()
                                    if text.isdigit() and 1 <= int(text) <= 200:
                                        position_text = text
                                        break
                                else:
                                    continue  # Skip if we can't find position
                            except:
                                continue
                        
                        if position_text.isdigit():
                            position = int(position_text)
                        else:
                            continue  # Skip if we can't get position
                        
                        # Skip if we already have this track
                        if position in all_tracks:
                            continue
                        
                        # Get track name (more flexible approach)
                        track_name = None
                        try:
                            # Try the selector we know works
                            name_elem = track_element.find_element(By.CSS_SELECTOR, "a[data-testid='internal-track-link'] div")
                            track_name = name_elem.text.strip()
                        except:
                            try:
                                # Alternative: look for any link that goes to /track/
                                links = track_element.find_elements(By.TAG_NAME, "a")
                                for link in links:
                                    href = link.get_attribute("href") or ""
                                    if "/track/" in href:
                                        track_name = link.text.strip()
                                        if track_name:
                                            break
                                else:
                                    track_name = "Unknown Track"
                            except:
                                track_name = "Unknown Track"
                        
                        # Get artist name (more flexible approach)
                        artist_name = None
                        try:
                            # Look for artist link or span
                            artist_links = track_element.find_elements(By.CSS_SELECTOR, "a[href*='/artist/']")
                            if artist_links:
                                artist_name = artist_links[0].text.strip()
                            else:
                                # Alternative: look for spans with artist-like text
                                spans = track_element.find_elements(By.TAG_NAME, "span")
                                for span in spans:
                                    text = span.text.strip()
                                    if text and not text.isdigit() and text != track_name:
                                        artist_name = text
                                        break
                                else:
                                    artist_name = "Unknown Artist"
                        except:
                            artist_name = "Unknown Artist"
                        
                        # Get Spotify URI/ID (more flexible approach)
                        track_id = None
                        try:
                            # Look for any link with /track/ in it
                            links = track_element.find_elements(By.TAG_NAME, "a")
                            for link in links:
                                href = link.get_attribute("href") or ""
                                if "/track/" in href:
                                    track_id = href.split('/track/')[-1].split('?')[0]
                                    break
                            else:
                                track_id = "unknown"
                        except:
                            track_id = "unknown"
                        
                        # Store the track data
                        all_tracks[position] = {
                            'position': position,
                            'name': track_name,
                            'artist': artist_name,
                            'spotify_id': track_id,
                            'spotify_uri': f'spotify:track:{track_id}',
                            'extracted_at_scroll': scroll_position
                        }
                        
                        tracks_extracted_this_round += 1
                        
                    except Exception as e:
                        continue  # Skip tracks we can't extract
                
                print(f"   📊 New tracks extracted: {tracks_extracted_this_round}")
                print(f"   📋 Total unique tracks: {len(all_tracks)}")
                
                # Show current range
                if all_tracks:
                    positions = sorted(all_tracks.keys())
                    print(f"   📍 Position range: {min(positions)} to {max(positions)}")
                
                # Check if we have enough tracks
                if len(all_tracks) >= target_tracks - 5:
                    print(f"   🎉 SUCCESS! Collected {len(all_tracks)} tracks (target: {target_tracks})")
                    break
                
                # Check if we're at the bottom
                max_scroll = self.driver.execute_script("return arguments[0].scrollHeight - arguments[0].clientHeight;", playlist_container)
                current_scroll = self.driver.execute_script("return arguments[0].scrollTop;", playlist_container)
                
                if current_scroll >= max_scroll - 100:
                    print(f"   🏁 Reached bottom of container")
                    break
                
            except Exception as e:
                print(f"   ❌ Error extracting tracks: {e}")
            
            # Scroll down for next batch
            self.driver.execute_script(f"arguments[0].scrollTop += {scroll_increment};", playlist_container)
            scroll_position += scroll_increment
            print(f"   📏 Scrolled to: {scroll_position}px")
        
        print(f"\n🎯 PROGRESSIVE EXTRACTION COMPLETE!")
        print(f"   📊 Total tracks collected: {len(all_tracks)}")
        print(f"   🎯 Target: {target_tracks}")
        
        if all_tracks:
            positions = sorted(all_tracks.keys())
            print(f"   📍 Position range: {min(positions)} to {max(positions)}")
            print(f"   📊 Success rate: {len(all_tracks)/target_tracks*100:.1f}%")
            
            # Check for gaps
            expected_positions = set(range(1, target_tracks + 1))
            actual_positions = set(all_tracks.keys())
            missing_positions = expected_positions - actual_positions
            
            if missing_positions:
                print(f"   ⚠️  Missing positions: {len(missing_positions)}")
                if len(missing_positions) <= 10:
                    print(f"   📋 Missing: {sorted(list(missing_positions))}")
            else:
                print(f"   ✅ No missing positions!")
        
        return all_tracks

    def load_all_tracks(self):
        """Use progressive extraction approach"""
        return self.load_all_tracks_progressive_extraction()
    
    def extract_track_data(self):
        """Extract track information from HTML with position numbers"""
        print("📋 Extracting track data from HTML (with position tracking)...")
        
        track_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='tracklist-row']")
        extracted_tracks = []
        
        print(f"   🔍 Processing {len(track_elements)} track elements...")
        
        for i, track_element in enumerate(track_elements, 1):
            try:
                # Extract playlist position number from HTML (first column)
                playlist_position = None
                try:
                    # Try multiple selectors for the track position number
                    position_selectors = [
                        "span:first-child",  # Often the first span contains the number
                        "[role='gridcell']:first-child span",
                        ".track-number",
                        "[data-testid='track-number']"
                    ]
                    
                    for selector in position_selectors:
                        try:
                            position_element = track_element.find_element(By.CSS_SELECTOR, selector)
                            position_text = position_element.text.strip()
                            if position_text.isdigit():
                                playlist_position = int(position_text)
                                break
                        except:
                            continue
                    
                    # If no position found, use our loop index as fallback
                    if playlist_position is None:
                        playlist_position = i
                        
                except Exception as e:
                    playlist_position = i  # Fallback to loop index
                
                # Extract track name
                track_name_element = track_element.find_element(By.CSS_SELECTOR, "[data-testid='internal-track-link']")
                track_name = track_name_element.text.strip()
                
                # Extract Spotify track ID from href
                track_id = ""
                try:
                    href = track_name_element.get_attribute("href")
                    if href and "/track/" in href:
                        track_id = href.split("/track/")[-1].split("?")[0]
                except:
                    track_id = "NOT_FOUND"
                
                # Extract artist names
                artist_name = ""
                try:
                    # Try multiple selectors for artist
                    artist_selectors = [
                        "a[href*='/artist/']",
                        "span:nth-of-type(2) a",
                        "div:nth-of-type(2) a"
                    ]
                    
                    for selector in artist_selectors:
                        artist_elements = track_element.find_elements(By.CSS_SELECTOR, selector)
                        if artist_elements:
                            artists = [elem.text.strip() for elem in artist_elements if elem.text.strip()]
                            artist_name = ", ".join(artists)
                            break
                    
                    if not artist_name:
                        artist_name = "ARTIST_NOT_FOUND"
                        
                except Exception as e:
                    artist_name = f"ERROR: {e}"
                
                track_data = {
                    'extraction_order': i,  # Order we extracted it
                    'playlist_position': playlist_position,  # Position from HTML
                    'name': track_name,
                    'artist': artist_name,
                    'track_id': track_id,
                    'spotify_uri': f"spotify:track:{track_id}" if track_id != "NOT_FOUND" else "URI_NOT_FOUND"
                }
                
                extracted_tracks.append(track_data)
                
                # Show first 10 tracks and every 10th after that, with position info
                if i <= 10 or i % 10 == 0:
                    print(f"   {i:3d}. [#{playlist_position:3d}] '{track_name}' by '{artist_name}' | ID: {track_id}")
                
            except Exception as e:
                print(f"   ❌ Failed to extract track {i}: {e}")
                continue
        
        # Analyze track order
        self.analyze_track_order(extracted_tracks)
        
        return extracted_tracks
    
    def analyze_track_order(self, tracks):
        """Analyze if tracks are in correct order and identify gaps"""
        print(f"\n📊 TRACK ORDER ANALYSIS:")
        
        if not tracks:
            print("   ❌ No tracks to analyze")
            return
        
        # Get position numbers from extracted tracks
        positions = [track['playlist_position'] for track in tracks if track['playlist_position']]
        
        if not positions:
            print("   ⚠️ No position numbers found in HTML")
            return
            
        min_pos = min(positions)
        max_pos = max(positions)
        expected_count = max_pos - min_pos + 1
        
        print(f"   📍 Position range: {min_pos} to {max_pos}")
        print(f"   🔢 Expected tracks in range: {expected_count}")
        print(f"   📋 Actually extracted: {len(positions)}")
        
        # Find gaps in sequence
        full_range = set(range(min_pos, max_pos + 1))
        extracted_positions = set(positions)
        missing_positions = sorted(full_range - extracted_positions)
        
        if missing_positions:
            print(f"   ⚠️ Missing positions: {missing_positions[:10]}{'...' if len(missing_positions) > 10 else ''}")
            print(f"   📊 Missing count: {len(missing_positions)}")
        else:
            print(f"   ✅ No gaps found in extracted range!")
        
        # Check for duplicates
        duplicates = []
        seen = set()
        for pos in positions:
            if pos in seen:
                duplicates.append(pos)
            seen.add(pos)
        
        if duplicates:
            print(f"   ⚠️ Duplicate positions found: {duplicates}")
        else:
            print(f"   ✅ No duplicate positions!")
        
        # Estimate total playlist size
        if max_pos >= 180:
            print(f"   🎯 Getting close to full playlist! (target ~185)")
        elif max_pos >= 100:
            print(f"   📈 Good progress - over halfway there!")
        else:
            print(f"   📉 Still need more tracks to reach full playlist")

    def save_results(self, all_tracks, filename='extracted_tracks.txt'):
        """Save extracted tracks to file - handles both list and dict formats"""
        print(f"💾 Saving results to {filename}...")
        
        try:
            with open(filename, 'w') as f:
                f.write("🎵 SPOTIFY TRACK EXTRACTION RESULTS\n")
                f.write("=" * 50 + "\n")
                f.write(f"Extraction Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Playlist: POLLEN (185 tracks expected)\n")
                
                # Handle both dict and list formats
                if isinstance(all_tracks, dict):
                    # Dictionary format from progressive extraction
                    f.write(f"Total Tracks Extracted: {len(all_tracks)}\n")
                    f.write(f"Extraction Method: Progressive (Virtual Window Capture)\n")
                    f.write("\n" + "=" * 50 + "\n")
                    f.write("TRACK DETAILS:\n")
                    f.write("=" * 50 + "\n")
                    
                    # Sort by position
                    sorted_positions = sorted(all_tracks.keys())
                    for position in sorted_positions:
                        track = all_tracks[position]
                        f.write(f"\nTrack #{position:3d}:\n")
                        f.write(f"  Title: {track['name']}\n")
                        f.write(f"  Artist: {track['artist']}\n")
                        f.write(f"  Spotify ID: {track['spotify_id']}\n")
                        f.write(f"  Spotify URI: {track['spotify_uri']}\n")
                        f.write(f"  Extracted at scroll: {track['extracted_at_scroll']}px\n")
                    
                    # Summary section
                    f.write("\n" + "=" * 50 + "\n")
                    f.write("EXTRACTION SUMMARY:\n")
                    f.write("=" * 50 + "\n")
                    f.write(f"Positions found: {min(sorted_positions)} to {max(sorted_positions)}\n")
                    f.write(f"Total tracks: {len(all_tracks)}\n")
                    f.write(f"Success rate: {len(all_tracks)/185*100:.1f}%\n")
                    
                    # Check for gaps
                    expected_positions = set(range(1, 186))  # 1 to 185
                    actual_positions = set(all_tracks.keys())
                    missing_positions = expected_positions - actual_positions
                    
                    if missing_positions:
                        f.write(f"Missing positions: {len(missing_positions)}\n")
                        if len(missing_positions) <= 20:
                            f.write(f"Missing: {sorted(list(missing_positions))}\n")
                    else:
                        f.write("Missing positions: None! ✅\n")
                    
                else:
                    # List format from old methods
                    f.write(f"Total Tracks Extracted: {len(all_tracks)}\n")
                    f.write(f"Extraction Method: Legacy\n")
                    f.write("\n" + "=" * 50 + "\n")
                    f.write("TRACK DETAILS:\n")
                    f.write("=" * 50 + "\n")
                    
                    for i, track in enumerate(all_tracks, 1):
                        f.write(f"\n{i:3d}. {track.get('name', 'Unknown')} by {track.get('artist', 'Unknown')}\n")
                        f.write(f"     Spotify ID: {track.get('spotify_id', 'unknown')}\n")
                        if 'playlist_position' in track:
                            f.write(f"     Playlist Position: {track['playlist_position']}\n")
                        if 'extraction_order' in track:
                            f.write(f"     Extraction Order: {track['extraction_order']}\n")
            
            print(f"✅ Results saved to {filename}")
            return True
            
        except Exception as e:
            print(f"❌ Error saving results: {e}")
            return False
    
    def close(self):
        """Close the browser"""
        if self.driver:
            print("🔚 Closing browser...")
            self.driver.quit()

def main():
    """Main execution function"""
    
    print("🎵 SPOTIFY TRACK ID EXTRACTION TEST")
    print("=" * 50)
    print("This script will:")
    print("1. Load the POLLEN playlist")
    print("2. Use progressive extraction to capture all tracks")
    print("3. Extract track names, artists, and Spotify IDs")
    print("4. Save results to a text file")
    
    extractor = SimpleTrackExtractor()
    
    try:
        # Load the playlist
        pollen_url = "https://open.spotify.com/playlist/37i9dQZF1DWWBHeXOYZf74"
        if not extractor.load_playlist(pollen_url):
            print("❌ Failed to load playlist")
            return
        
        # Extract all tracks using progressive approach
        print(f"\n🎯 Starting progressive extraction...")
        all_tracks = extractor.load_all_tracks()
        
        # Check results
        if isinstance(all_tracks, dict):
            track_count = len(all_tracks)
            print(f"\n📊 PROGRESSIVE EXTRACTION RESULTS:")
            print(f"   📋 Total tracks extracted: {track_count}")
            
            if track_count > 0:
                positions = sorted(all_tracks.keys())
                print(f"   📍 Position range: {min(positions)} to {max(positions)}")
                print(f"   🎯 Target: 185 tracks")
                print(f"   📊 Success rate: {track_count/185*100:.1f}%")
                
                # Quick sample of extracted tracks
                print(f"\n📋 Sample tracks extracted:")
                sample_positions = positions[:3] + positions[-3:] if len(positions) > 6 else positions
                for pos in sample_positions:
                    track = all_tracks[pos]
                    print(f"   [{pos:3d}] '{track['name']}' by '{track['artist']}' | ID: {track['spotify_id']}")
                
                # Check for completeness
                if track_count >= 180:
                    print(f"   🎉 EXCELLENT! Got {track_count}/185 tracks!")
                elif track_count >= 150:
                    print(f"   👍 GOOD! Got {track_count}/185 tracks")
                elif track_count >= 100:
                    print(f"   🤔 PARTIAL: Got {track_count}/185 tracks")
                else:
                    print(f"   ❌ LOW: Only got {track_count}/185 tracks")
                
                # Save results
                extractor.save_results(all_tracks)
                
            else:
                print("   ❌ No tracks extracted!")
                
        else:
            print("   ❌ Unexpected return format from extraction")
        
    except Exception as e:
        print(f"❌ Error during extraction: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Always close the browser
        print("🔚 Closing browser...")
        extractor.close()
        print("✅ EXTRACTION TEST COMPLETE!")
        if 'all_tracks' in locals() and isinstance(all_tracks, dict) and len(all_tracks) > 0:
            print("Check 'extracted_tracks.txt' for full results")
        else:
            print("❌ No results to save")

if __name__ == "__main__":
    main() 