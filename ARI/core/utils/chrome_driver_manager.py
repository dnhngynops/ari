#!/usr/bin/env python3
"""
Chrome Driver Manager
Centralized Chrome driver management for consistent behavior across the project
"""

import os
import sys
import time
import logging
import psutil
from typing import Optional
from pathlib import Path
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger(__name__)


class ChromeDriverManager:
    """
    🎯 CENTRALIZED Chrome driver management
    
    Use this class throughout your project for consistent Chrome behavior:
    - Single authenticated window
    - Proper profile handling  
    - No CAPTCHA issues
    - Clean cleanup
    """
    
    def __init__(self, headless: bool = False, use_project_profile: bool = True):
        self.driver = None
        self.headless = headless
        self.use_project_profile = use_project_profile
        self.chrome_profile_path = None
        
    def kill_chrome_processes(self):
        """Kill existing Chrome processes for clean state"""
        try:
            killed_count = 0
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    if proc.info['name'] and 'chrome' in proc.info['name'].lower():
                        logger.info(f"🔧 Killing Chrome process: {proc.info['pid']}")
                        proc.kill()
                        killed_count += 1
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            if killed_count > 0:
                logger.info(f"🔧 Killed {killed_count} Chrome processes")
                time.sleep(2)  # Give time for cleanup
                
        except Exception as e:
            logger.warning(f"Error killing Chrome processes: {e}")
    
    def find_chrome_profile_path(self) -> Optional[str]:
        """Find the best Chrome profile to use"""
        
        if self.use_project_profile:
            # Try project-specific profile first
            project_root = Path(__file__).parent.parent.parent
            project_profile = project_root / "chrome_profiles" / "chrome_profile_ari"
            
            if project_profile.exists():
                logger.info(f"✅ Using project Chrome profile: {project_profile}")
                return str(project_profile)
        
        # Fallback to system Chrome profile
        possible_paths = [
            "~/Library/Application Support/Google/Chrome",
            "~/Library/Application Support/Google/Chrome Beta",
            "~/Library/Application Support/Google/Chrome Dev",
        ]
        
        for path in possible_paths:
            expanded_path = Path(path).expanduser()
            if expanded_path.exists():
                default_profile = expanded_path / "Default"
                if default_profile.exists():
                    logger.info(f"✅ Using system Chrome profile: {expanded_path}")
                    return str(expanded_path)
        
        logger.warning("⚠️ No Chrome profile found")
        return None
    
    def create_driver(self) -> Optional[uc.Chrome]:
        """Create a properly configured Chrome driver"""
        
        # Clean slate
        self.kill_chrome_processes()
        
        # Find profile
        self.chrome_profile_path = self.find_chrome_profile_path()
        
        try:
            options = uc.ChromeOptions()
            
            # Profile configuration
            if self.chrome_profile_path:
                options.add_argument(f"--user-data-dir={self.chrome_profile_path}")
                options.add_argument("--profile-directory=Default")
                logger.info("🔧 Using Chrome profile for authentication")
            else:
                logger.warning("🔧 No profile - will need manual login")
            
            # Essential options for stability (minimal set)
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--window-size=1920,1080")
            
            # Prevent multiple windows
            options.add_argument("--no-first-run")
            options.add_argument("--no-default-browser-check")
            
            # Random debug port to avoid conflicts
            import random
            debug_port = random.randint(9000, 9999)
            options.add_argument(f"--remote-debugging-port={debug_port}")
            
            if self.headless:
                options.add_argument("--headless=new")
            
            # Create driver with minimal options - let undetected_chromedriver auto-detect
            driver = uc.Chrome(options=options)
            driver.set_page_load_timeout(30)
            
            logger.info("✅ Chrome driver created successfully!")
            return driver
            
        except Exception as e:
            logger.error(f"❌ Failed to create Chrome driver: {e}")
            return None
    
    def get_driver(self) -> Optional[uc.Chrome]:
        """Get or create the driver instance"""
        if self.driver is None:
            self.driver = self.create_driver()
        return self.driver
    
    def check_spotify_login(self, driver: uc.Chrome) -> bool:
        """Check if logged into Spotify"""
        try:
            driver.get("https://open.spotify.com")
            time.sleep(4)
            
            page_source = driver.page_source.lower()
            
            login_indicators = ["log in to spotify", "sign up for free"]
            logout_indicators = ["your library", "recently played", "profile-menu"]
            
            found_login = any(indicator in page_source for indicator in login_indicators)
            found_logout = any(indicator in page_source for indicator in logout_indicators)
            
            return found_logout and not found_login
            
        except Exception as e:
            logger.error(f"Error checking Spotify login: {e}")
            return False
    
    def check_google_login(self, driver: uc.Chrome) -> bool:
        """Check if logged into Google (for CAPTCHA avoidance) - ACCURATE detection"""
        try:
            driver.get("https://www.google.com")
            time.sleep(4)
            
            # Check for actual login indicators
            page_source = driver.page_source.lower()
            
            # Positive indicators of being logged in
            logged_in_indicators = [
                "accounts.google.com/signout",  # Signout link present
                "myaccount.google.com",         # My Account link
                '"gb_"',                        # Google bar element when logged in
                "data-ved=",                    # Google's tracking parameters when logged in
                '"gb_',                         # Google apps menu
            ]
            
            # Negative indicators (definitely not logged in)
            not_logged_in_indicators = [
                "sign in",
                "sign up", 
                "create account",
                "accounts.google.com/signin",
            ]
            
            # Check for positive indicators
            has_login_indicators = any(indicator in page_source for indicator in logged_in_indicators)
            has_logout_indicators = any(indicator in page_source for indicator in not_logged_in_indicators)
            
            # More strict logic
            if has_login_indicators and not has_logout_indicators:
                logger.info("✅ Detected Google login indicators")
                return True
            elif has_logout_indicators:
                logger.info("❌ Detected 'sign in' requirements")
                return False
            else:
                logger.warning("🤔 Unclear Google login status - assuming NOT logged in")
                return False
                
        except Exception as e:
            logger.error(f"Error checking Google login: {e}")
            return False
    
    def test_captcha_resistance(self, driver: uc.Chrome) -> bool:
        """Test if we get CAPTCHA on Google search - ACCURATE detection"""
        try:
            driver.get("https://www.google.com")
            time.sleep(3)
            
            # Look for search box
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            
            search_box = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.NAME, "q"))
            )
            search_box.clear()
            search_box.send_keys("test search selenium automation")
            search_box.submit()
            
            time.sleep(4)  # Give more time for potential CAPTCHA
            
            # Check current URL and page content
            current_url = driver.current_url
            page_source = driver.page_source.lower()
            
            # Explicit CAPTCHA indicators
            captcha_indicators = [
                "sorry, we just need to make sure you're not a robot",
                "unusual traffic from your computer network",
                "captcha",
                "verify you are human",
                "robot",
                "/sorry/",
                "recaptcha",
                "i'm not a robot"
            ]
            
            # Search result indicators (good)
            search_result_indicators = [
                "search results",
                "about ",
                "results (",
                "web results",
                '"search"'
            ]
            
            has_captcha = any(indicator in page_source or indicator in current_url for indicator in captcha_indicators)
            has_results = any(indicator in page_source for indicator in search_result_indicators)
            
            if has_captcha:
                logger.warning("❌ CAPTCHA detected in search results")
                return False
            elif has_results:
                logger.info("✅ Search results found - no CAPTCHA")
                return True
            else:
                logger.warning("🤔 Unclear search results - assuming CAPTCHA present")
                return False
                
        except Exception as e:
            logger.error(f"Error testing CAPTCHA resistance: {e}")
            return False
    
    def close(self):
        """Clean up resources properly"""
        if self.driver:
            try:
                logger.info("🧹 Closing Chrome driver...")
                self.driver.quit()
                logger.info("✅ Chrome driver closed")
            except Exception as e:
                logger.error(f"Error closing driver: {e}")
            finally:
                self.driver = None
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - ensures cleanup"""
        self.close()


# 🎯 CONVENIENCE FUNCTIONS for easy use across your project

def create_authenticated_driver(headless: bool = False) -> Optional[uc.Chrome]:
    """
    Quick function to create an authenticated Chrome driver
    Use this in your scrapers for consistency
    """
    manager = ChromeDriverManager(headless=headless, use_project_profile=True)
    return manager.get_driver()


def test_driver_health(driver: uc.Chrome) -> dict:
    """
    Test if a driver is working properly
    Returns a health report
    """
    manager = ChromeDriverManager()
    
    return {
        'spotify_login': manager.check_spotify_login(driver),
        'google_login': manager.check_google_login(driver),
        'captcha_resistant': manager.test_captcha_resistance(driver),
        'window_count': len(driver.window_handles)
    }


if __name__ == "__main__":
    # Quick test
    print("🧪 Testing Chrome Driver Manager...")
    
    with ChromeDriverManager() as manager:
        driver = manager.get_driver()
        
        if driver:
            health = test_driver_health(driver)
            print(f"📊 Driver Health Report: {health}")
        else:
            print("❌ Failed to create driver") 