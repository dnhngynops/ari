#!/usr/bin/env python3
"""
Spotify Authentication Module
Handles Chrome profile access and automated login for Spotify credit scraping
"""

import os
import time
import logging
import psutil
from pathlib import Path
from typing import Optional
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.keys import Keys

logger = logging.getLogger(__name__)

class SpotifyAuthenticator:
    """Handles Spotify authentication for credit scraping"""
    
    def __init__(self):
        self.driver = None
        self.authenticated = False
        
    def kill_chrome_processes(self):
        """Kill existing Chrome processes to avoid profile conflicts"""
        try:
            killed_count = 0
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    if proc.info['name'] and 'chrome' in proc.info['name'].lower():
                        cmdline = ' '.join(proc.info['cmdline'] or [])
                        # Only kill Chrome processes, not other Chromium-based apps
                        if 'Google Chrome' in cmdline or 'google-chrome' in cmdline:
                            logger.info(f"🔧 Killing Chrome process: {proc.info['pid']}")
                            proc.kill()
                            killed_count += 1
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            if killed_count > 0:
                logger.info(f"🔧 Killed {killed_count} Chrome processes")
                time.sleep(3)  # Wait for cleanup
                
        except Exception as e:
            logger.warning(f"Could not kill Chrome processes: {e}")
    
    def find_chrome_profile_path(self) -> Optional[str]:
        """Find Chrome profile directory"""
        # Check environment variable first
        env_profile = os.getenv('CHROME_PROFILE_PATH')
        if env_profile and Path(env_profile).exists():
            logger.info(f"✅ Using Chrome profile from env: {env_profile}")
            return env_profile
        
        # Default paths
        possible_paths = [
            "~/Library/Application Support/Google/Chrome",  # macOS
            "~/.config/google-chrome",                       # Linux
            "~/AppData/Local/Google/Chrome/User Data",       # Windows
        ]
        
        for path in possible_paths:
            expanded_path = Path(path).expanduser()
            if expanded_path.exists():
                default_profile = expanded_path / "Default"
                if default_profile.exists():
                    logger.info(f"✅ Found Chrome profile: {expanded_path}")
                    return str(expanded_path)
        
        logger.warning("⚠️ No Chrome profile found")
        return None
    
    def create_driver_with_profile(self) -> Optional[uc.Chrome]:
        """Create Chrome driver using existing profile (with login session)"""
        profile_path = self.find_chrome_profile_path()
        
        if not profile_path:
            logger.warning("No Chrome profile found")
            return None
        
        try:
            # Kill existing Chrome to avoid conflicts
            self.kill_chrome_processes()
            
            options = uc.ChromeOptions()
            options.add_argument(f"--user-data-dir={profile_path}")
            options.add_argument("--profile-directory=Default")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_argument("--window-size=1920,1080")
            
            # Try different debug ports to avoid conflicts
            for port in [9222, 9223, 9224, 9225]:
                try:
                    options.add_argument(f"--remote-debugging-port={port}")
                    logger.info(f"🔧 Creating Chrome driver with profile (port {port})...")
                    
                    driver = uc.Chrome(options=options, version_main=None)
                    driver.set_page_load_timeout(30)
                    
                    logger.info("✅ Chrome driver with profile created!")
                    return driver
                    
                except Exception as e:
                    logger.debug(f"Port {port} failed: {e}")
                    continue
            
            logger.warning("All debug ports failed")
            return None
            
        except Exception as e:
            logger.warning(f"Failed to create driver with profile: {e}")
            return None
    
    def create_driver_without_profile(self) -> Optional[uc.Chrome]:
        """Create Chrome driver without profile (will need to login)"""
        try:
            options = uc.ChromeOptions()
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_argument("--window-size=1920,1080")
            
            logger.info("🔧 Creating Chrome driver without profile...")
            driver = uc.Chrome(options=options, version_main=None)
            driver.set_page_load_timeout(30)
            
            logger.info("✅ Chrome driver created (no profile)")
            return driver
            
        except Exception as e:
            logger.error(f"❌ Failed to create Chrome driver: {e}")
            return None
    
    def check_spotify_login(self, driver) -> bool:
        """Check if already logged into Spotify"""
        try:
            logger.info("🔍 Checking Spotify login status...")
            driver.get("https://open.spotify.com")
            time.sleep(4)
            
            # Look for login indicators
            page_source = driver.page_source.lower()
            
            # If we see profile/library elements, we're logged in
            login_indicators = [
                'data-testid="user-widget"',
                'aria-label="profile"',
                'your library',
                '/user/',
                'recently played'
            ]
            
            logged_in = any(indicator in page_source for indicator in login_indicators)
            
            if logged_in:
                logger.info("✅ Already logged into Spotify!")
                self.authenticated = True
                return True
            else:
                logger.info("❌ Not logged into Spotify")
                return False
                
        except Exception as e:
            logger.error(f"Error checking Spotify login: {e}")
            return False
    
    def login_to_spotify(self, driver, username: str, password: str) -> bool:
        """Login to Spotify using credentials"""
        try:
            logger.info("🔐 Attempting to login to Spotify...")
            
            # Go to Spotify
            driver.get("https://open.spotify.com")
            time.sleep(3)
            
            # Look for login button
            login_selectors = [
                "button[data-testid='login-button']",
                "a[href*='login']",
                "button:contains('Log in')",
                "[data-testid='login-button']"
            ]
            
            login_clicked = False
            for selector in login_selectors:
                try:
                    login_btn = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    driver.execute_script("arguments[0].click();", login_btn)
                    logger.info(f"✅ Clicked login with selector: {selector}")
                    login_clicked = True
                    break
                except TimeoutException:
                    continue
            
            if not login_clicked:
                # Try finding by text
                try:
                    login_btn = driver.find_element(By.XPATH, "//*[contains(text(), 'Log in') or contains(text(), 'Sign in')]")
                    driver.execute_script("arguments[0].click();", login_btn)
                    logger.info("✅ Clicked login by text")
                    login_clicked = True
                except:
                    pass
            
            if not login_clicked:
                logger.error("❌ Could not find login button")
                return False
            
            time.sleep(3)
            
            # Fill in credentials
            try:
                # Username field
                username_field = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.ID, "login-username"))
                )
                username_field.clear()
                username_field.send_keys(username)
                logger.info("✅ Entered username")
                
                # Password field
                password_field = driver.find_element(By.ID, "login-password")
                password_field.clear()
                password_field.send_keys(password)
                logger.info("✅ Entered password")
                
                # Submit
                login_submit = driver.find_element(By.ID, "login-button")
                driver.execute_script("arguments[0].click();", login_submit)
                logger.info("✅ Clicked login submit")
                
                # Wait for login to complete
                time.sleep(5)
                
                # Check if login successful
                if self.check_spotify_login(driver):
                    logger.info("🎉 Successfully logged into Spotify!")
                    self.authenticated = True
                    return True
                else:
                    logger.error("❌ Login appears to have failed")
                    return False
                    
            except Exception as e:
                logger.error(f"❌ Error during login form: {e}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error during Spotify login: {e}")
            return False
    
    def get_authenticated_driver(self) -> Optional[uc.Chrome]:
        """Get Chrome driver that's authenticated with Spotify"""
        try:
            # Method 1: Try with existing profile (if logged in)
            logger.info("🔧 Method 1: Trying Chrome profile with existing login...")
            driver = self.create_driver_with_profile()
            
            if driver:
                if self.check_spotify_login(driver):
                    logger.info("✅ Using profile with existing Spotify login!")
                    self.driver = driver
                    return driver
                else:
                    # Profile exists but not logged in, close and try method 2
                    logger.info("⚠️ Profile found but not logged into Spotify")
                    driver.quit()
            
            # Method 2: Create new driver and login with credentials
            logger.info("🔧 Method 2: Creating new driver and logging in...")
            driver = self.create_driver_without_profile()
            
            if not driver:
                logger.error("❌ Could not create any Chrome driver")
                return None
            
            # Check if already logged in (unlikely but possible)
            if self.check_spotify_login(driver):
                logger.info("✅ Already logged in!")
                self.driver = driver
                return driver
            
            # Try to login with credentials
            username = os.getenv('SPOTIFY_USERNAME')
            password = os.getenv('SPOTIFY_PASSWORD')
            
            if not username or not password:
                logger.error("❌ SPOTIFY_USERNAME and SPOTIFY_PASSWORD must be set in .env")
                logger.error("💡 Add these to your .env file:")
                logger.error("   SPOTIFY_USERNAME=your_email@example.com")
                logger.error("   SPOTIFY_PASSWORD=your_password")
                driver.quit()
                return None
            
            if self.login_to_spotify(driver, username, password):
                logger.info("✅ Successfully authenticated with Spotify!")
                self.driver = driver
                return driver
            else:
                logger.error("❌ Failed to login to Spotify")
                driver.quit()
                return None
                
        except Exception as e:
            logger.error(f"❌ Error getting authenticated driver: {e}")
            return None
    
    def close(self):
        """Close the driver"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("✅ Closed Chrome driver")
            except Exception as e:
                logger.error(f"Error closing driver: {e}")
            finally:
                self.driver = None
                self.authenticated = False

# Convenience function
def get_authenticated_spotify_driver() -> Optional[uc.Chrome]:
    """Get an authenticated Spotify Chrome driver"""
    auth = SpotifyAuthenticator()
    return auth.get_authenticated_driver()

if __name__ == "__main__":
    print("🧪 Testing Spotify Authentication")
    print("=" * 50)
    
    auth = SpotifyAuthenticator()
    driver = auth.get_authenticated_driver()
    
    if driver:
        print("✅ Successfully got authenticated driver!")
        print("🧹 Cleaning up...")
        auth.close()
    else:
        print("❌ Failed to get authenticated driver") 