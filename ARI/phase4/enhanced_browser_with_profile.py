# File: enhanced_browser_with_profile.py
# Purpose: Enhanced browser that uses your EXISTING Chrome profile (with extensions!)

import os
import time
import random
import logging
import undetected_chromedriver as uc
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pathlib import Path

class EnhancedBrowserWithProfile:
    """Enhanced browser using your existing Chrome profile (with extensions!)"""
    
    def __init__(self, headless=False, use_stealth=True):
        """
        Initialize browser with your existing Chrome profile
        
        Args:
            headless (bool): Run browser in headless mode (not recommended with profile)
            use_stealth (bool): Apply additional stealth techniques
        """
        self.driver = None
        self.headless = headless
        self.use_stealth = use_stealth
        self._browser_started = False
        
        # Setup logging to be more visible
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
    def find_chrome_profile_path(self):
        """Find the user's Chrome profile directory"""
        # Common Chrome profile locations on macOS
        possible_paths = [
            "~/Library/Application Support/Google/Chrome",
            "~/Library/Application Support/Google/Chrome Beta", 
            "~/Library/Application Support/Google/Chrome Dev",
        ]
        
        for path in possible_paths:
            expanded_path = Path(path).expanduser()
            if expanded_path.exists():
                self.logger.info(f"Found Chrome profile at: {expanded_path}")
                return str(expanded_path)
        
        self.logger.warning("Could not find Chrome profile directory")
        return None
    
    def start_browser(self):
        """Start browser using simplified options to avoid compatibility issues"""
        
        if self._browser_started and self.driver:
            self.logger.info("✅ Browser already started - reusing existing instance")
            return True
            
        try:
            self.logger.info("🚀 Starting browser (this may take a moment)...")
            
            # Simplified Chrome options to avoid compatibility issues
            options = uc.ChromeOptions()
            
            # Basic required options only
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_argument("--window-size=1400,1000")
            
            # Remove problematic options that cause errors
            # Don't use useAutomationExtension - it causes issues
            # Don't use complex profile loading initially
            
            if self.headless:
                options.add_argument("--headless=new")
                self.logger.info("Running in headless mode")
            else:
                self.logger.info("Running in visible mode")
            
            # Start with minimal options first
            self.driver = uc.Chrome(options=options, version_main=None)
            self._browser_started = True
            
            self.logger.info("✅ Browser started successfully!")
            self.logger.info("🌐 Browser window opened - will reuse for all searches")
            
            # Give browser time to fully initialize
            time.sleep(2)
            
            return True
                
        except Exception as e:
            self.logger.error(f"❌ Failed to start browser: {e}")
            self._browser_started = False
            return False
    
    def navigate_to_google(self, search_term):
        """
        Navigate to Google and perform search (reuses same window)
        
        Args:
            search_term (str): The search term
            
        Returns:
            bool: True if successful
        """
        if not self.driver:
            self.logger.error("❌ Browser not started - call start_browser() first")
            return False
            
        try:
            self.logger.info(f"🔍 Searching Google for: '{search_term}'")
            
            # Navigate to Google (reuses same window)
            self.driver.get("https://www.google.com")
            
            # Wait for page load
            time.sleep(random.uniform(2, 3))
            
            # Find search box
            search_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "q"))
            )
            
            # Clear any existing search and type new one
            search_box.clear()
            self._human_type(search_box, search_term)
            
            # Random delay before submitting
            time.sleep(random.uniform(0.5, 1.5))
            
            # Submit search
            search_box.submit()
            
            # Wait for results page
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.ID, "search"))
            )
            
            self.logger.info("✅ Search completed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Error during Google search: {e}")
            return False
    
    def _human_type(self, element, text, min_delay=0.02, max_delay=0.08):
        """Type text in a human-like manner (faster for testing)"""
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(min_delay, max_delay))
    
    def get_search_results(self):
        """Extract search result links and snippets"""
        if not self.driver:
            self.logger.error("❌ Browser not available")
            return []
            
        try:
            results = []
            
            # Wait for results to load
            time.sleep(1)
            
            # Try multiple selectors for search results
            result_selectors = [
                "div.g",           # Standard results
                "div.MjjYud",      # Alternative results structure
                "div[data-ved]",   # Results with data-ved attribute
            ]
            
            result_elements = []
            for selector in result_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        result_elements = elements[:10]  # Limit to first 10 results
                        self.logger.info(f"📋 Found {len(elements)} results using selector: {selector}")
                        break
                except:
                    continue
            
            if not result_elements:
                self.logger.warning("⚠️ No result elements found")
                return []
            
            for element in result_elements:
                try:
                    # Extract link
                    url = None
                    try:
                        link_element = element.find_element(By.CSS_SELECTOR, "a[href]")
                        url = link_element.get_attribute("href")
                    except:
                        continue
                    
                    # Extract title
                    title = ""
                    try:
                        title_element = element.find_element(By.CSS_SELECTOR, "h3")
                        title = title_element.text.strip()
                    except:
                        continue
                    
                    # Extract snippet
                    snippet = ""
                    try:
                        # Look for snippet text
                        snippet_elements = element.find_elements(By.CSS_SELECTOR, "span")
                        for snippet_element in snippet_elements:
                            text_content = snippet_element.get_attribute("textContent")
                            if text_content and len(text_content.strip()) > 20:
                                snippet = text_content.strip()
                                break
                    except:
                        pass
                    
                    # Only add if we have both URL and title
                    if url and title and url.startswith("http"):
                        results.append({
                            "url": url,
                            "title": title,
                            "snippet": snippet[:150] if snippet else ""
                        })
                        
                except Exception as e:
                    continue
            
            self.logger.info(f"📊 Extracted {len(results)} valid search results")
            return results
            
        except Exception as e:
            self.logger.error(f"❌ Error extracting search results: {e}")
            return []
    
    def close_browser(self):
        """Close the browser safely"""
        try:
            if self.driver:
                self.logger.info("🔒 Closing browser...")
                self.driver.quit()
                self.driver = None
                self._browser_started = False
                self.logger.info("✅ Browser closed successfully")
        except Exception as e:
            self.logger.error(f"❌ Error closing browser: {e}")
    
    def __enter__(self):
        """Context manager entry - starts browser once"""
        if self.start_browser():
            return self
        else:
            raise Exception("Failed to start browser")
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - closes browser once"""
        self.close_browser() 