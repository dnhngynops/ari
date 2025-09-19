#!/usr/bin/env python3
"""
Modern Spotify Credit Scraper
Updated for 2025 Spotify HTML structure with robust selector patterns
"""

import time
import logging
from typing import Dict, List, Optional
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

logger = logging.getLogger(__name__)

class ModernSpotifyCreditsExtractor:
    """Modern credit extractor for current Spotify HTML structure"""
    
    def extract_credits_from_page(self, driver) -> Dict:
        """
        Extract credits from current Spotify credits page
        
        Args:
            driver: Selenium WebDriver on the credits page
            
        Returns:
            Dict with writers, producers, and source
        """
        try:
            logger.info("🔍 Analyzing credits page with modern selectors...")
            
            # Modern patterns based on 2025 Spotify structure
            credits_data = {
                'writers': [],
                'producers': [],
                'source': 'spotify_modern'
            }
            
            # Extract Writers (look for "Written by" followed by <a> tags)
            writers = self._extract_writers(driver)
            if writers:
                credits_data['writers'] = writers
                logger.info(f"✅ Found {len(writers)} writers: {writers}")
            
            # Extract Producers (look for "Produced by" followed by <span> tags)
            producers = self._extract_producers(driver)
            if producers:
                credits_data['producers'] = producers
                logger.info(f"✅ Found {len(producers)} producers: {producers}")
            
            # Format result
            if writers or producers:
                return {
                    'writers': ', '.join(writers) if writers else 'Information not available',
                    'producers': ', '.join(producers) if producers else 'Information not available',
                    'source': 'spotify_modern'
                }
            else:
                logger.warning("❌ No credits found with modern selectors")
                return {
                    'writers': 'Information not available',
                    'producers': 'Information not available',
                    'source': 'spotify_modern_failed'
                }
                
        except Exception as e:
            logger.error(f"❌ Error extracting credits: {e}")
            return {
                'writers': 'Information not available',
                'producers': 'Information not available',
                'source': 'spotify_modern_error',
                'error': str(e)
            }
    
    def _extract_writers(self, driver) -> List[str]:
        """Extract writers using modern patterns"""
        writers = []
        
        # First try the dialog-based approach (most reliable for 2025)
        try:
            dialog = driver.find_element(By.CSS_SELECTOR, "dialog[aria-label='Credits']")
            if dialog:
                logger.debug("✅ Found credits dialog")
                
                # Find the "Written by" section
                section_xpath = "//dialog[@aria-label='Credits']//p[contains(text(), 'Written by')]/parent::*"
                sections = driver.find_elements(By.XPATH, section_xpath)
                
                for section in sections:
                    logger.debug("📝 Found 'Written by' section in dialog")
                    
                    # Get all <a> tags (linked credits)
                    links = section.find_elements(By.TAG_NAME, "a")
                    for link in links:
                        name = link.text.strip()
                        if name and len(name) > 1 and self._is_valid_name(name):
                            if not any(existing.lower() == name.lower() for existing in writers):
                                writers.append(name)
                                logger.debug(f"🔗 Dialog writer found: {name}")
                    
                    # Get all <span> tags with the specific class that contains credits
                    spans = section.find_elements(By.CSS_SELECTOR, "span.IpshWHA6nc9nJxRssAlb")
                    for span in spans:
                        name = span.text.strip()
                        if name and len(name) > 1 and self._is_valid_name(name):
                            if not any(existing.lower() == name.lower() for existing in writers):
                                writers.append(name)
                                logger.debug(f"📝 Dialog span writer found: {name}")
                
                if writers:
                    logger.info(f"✅ Writers found via dialog: {len(writers)} writers")
                    return writers
                    
        except Exception as e:
            logger.debug(f"Dialog extraction failed: {e}")
        
        # Fallback to original patterns if dialog method fails
        writer_patterns = [
            # Modern pattern: <p>Written by</p><a href="...">Name</a>
            "//p[contains(text(), 'Written by')]/following-sibling::a | //p[contains(text(), 'Written by')]/parent::*/following-sibling::*//a[contains(@href, 'songwriter')]",
            
            # Alternative pattern: Direct following elements
            "//p[contains(text(), 'Written by')]/following::a[contains(@href, 'songwriter')]",
            
            # Broader pattern for songwriter links
            "//a[contains(@href, 'songwriter')]",
            
            # Class-based pattern
            "//*[contains(text(), 'Written by')]/following::*//a[contains(@class, 'xd9f6OsP')]"
        ]
        
        for pattern in writer_patterns:
            try:
                elements = driver.find_elements(By.XPATH, pattern)
                for elem in elements:
                    try:
                        name = elem.text.strip()
                        if name and len(name) > 1 and name not in writers:
                            # Validate it's a real name
                            if self._is_valid_name(name):
                                writers.append(name)
                                logger.debug(f"   📝 Writer found: {name}")
                    except Exception as e:
                        continue
                
                if writers:
                    logger.info(f"✅ Writers found with pattern: {pattern[:50]}...")
                    break  # Found writers, don't need to try other patterns
                    
            except Exception as e:
                logger.debug(f"Pattern failed: {pattern[:30]}... - {e}")
                continue
        
        return writers
    
    def _extract_producers(self, driver) -> List[str]:
        """Extract producers using modern patterns"""
        producers = []
        
        # First try the dialog-based approach (most reliable for 2025)
        try:
            dialog = driver.find_element(By.CSS_SELECTOR, "dialog[aria-label='Credits']")
            if dialog:
                logger.debug("✅ Found credits dialog for producers")
                
                # Find the "Produced by" section
                section_xpath = "//dialog[@aria-label='Credits']//p[contains(text(), 'Produced by')]/parent::*"
                sections = driver.find_elements(By.XPATH, section_xpath)
                
                for section in sections:
                    logger.debug("📝 Found 'Produced by' section in dialog")
                    
                    # Get all <a> tags (linked credits)
                    links = section.find_elements(By.TAG_NAME, "a")
                    for link in links:
                        name = link.text.strip()
                        if name and len(name) > 1 and self._is_valid_name(name):
                            if not any(existing.lower() == name.lower() for existing in producers):
                                producers.append(name)
                                logger.debug(f"🔗 Dialog producer found: {name}")
                    
                    # Get all <span> tags with the specific class that contains credits
                    spans = section.find_elements(By.CSS_SELECTOR, "span.IpshWHA6nc9nJxRssAlb")
                    for span in spans:
                        name = span.text.strip()
                        if name and len(name) > 1 and self._is_valid_name(name):
                            if not any(existing.lower() == name.lower() for existing in producers):
                                producers.append(name)
                                logger.debug(f"📝 Dialog span producer found: {name}")
                
                if producers:
                    logger.info(f"✅ Producers found via dialog: {len(producers)} producers")
                    return producers
                    
        except Exception as e:
            logger.debug(f"Dialog producer extraction failed: {e}")
        
        # Fallback to original patterns if dialog method fails
        producer_patterns = [
            # Modern pattern: <p>Produced by</p><span>Name</span>
            "//p[contains(text(), 'Produced by')]/following-sibling::span | //p[contains(text(), 'Produced by')]/parent::*/following-sibling::*//span[contains(@class, 'encore-text')]",
            
            # Alternative pattern: Look for spans near "Produced by"
            "//p[contains(text(), 'Produced by')]/following::span[contains(@class, 'IpshWHA6nc9nJxRssAlb')]",
            
            # Broader span search around producer text
            "//*[contains(text(), 'Produced by')]/following::span[contains(@class, 'encore-text-body-small')]",
            
            # Even broader - any span with producer-like class near producer text
            "//*[contains(text(), 'Produced by')]/following::span"
        ]
        
        for pattern in producer_patterns:
            try:
                elements = driver.find_elements(By.XPATH, pattern)
                for elem in elements:
                    try:
                        name = elem.text.strip()
                        if name and len(name) > 1 and name not in producers:
                            # Validate it's a real name
                            if self._is_valid_name(name):
                                producers.append(name)
                                logger.debug(f"   🎵 Producer found: {name}")
                    except Exception as e:
                        continue
                
                if producers:
                    logger.info(f"✅ Producers found with pattern: {pattern[:50]}...")
                    break  # Found producers, don't need to try other patterns
                    
            except Exception as e:
                logger.debug(f"Pattern failed: {pattern[:30]}... - {e}")
                continue
        
        return producers
    
    def _is_valid_name(self, name: str) -> bool:
        """Validate if text looks like a real person name"""
        if not name or len(name.strip()) < 2:
            return False
        
        # Filter out common non-name text
        invalid_texts = {
            'written by', 'produced by', 'performed by', 'credits', 'spotify',
            'more', 'show all', 'view all', 'see more', 'additional',
            'information not available', 'n/a', 'unknown', 'various artists'
        }
        
        if name.lower().strip() in invalid_texts:
            return False
        
        # Basic name validation - should contain letters
        if not any(c.isalpha() for c in name):
            return False
        
        # Should not be too long (probably not a name)
        if len(name) > 100:
            return False
        
        return True
    
    def extract_from_track_url(self, driver, track_url: str) -> Dict:
        """
        Navigate to track, open credits, and extract
        
        Args:
            driver: Selenium WebDriver
            track_url: Spotify track URL
            
        Returns:
            Dict with credits or error info
        """
        try:
            logger.info(f"🎵 Navigating to track: {track_url}")
            
            # Navigate to track page
            driver.get(track_url)
            time.sleep(3)
            
            # Find and click more button
            more_button = None
            more_selectors = [
                "button[data-testid='more-button']",
                "button[aria-label='More']",
                "button[aria-label*='More']"
            ]
            
            for selector in more_selectors:
                try:
                    more_button = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    logger.info(f"✅ Found more button with: {selector}")
                    break
                except TimeoutException:
                    continue
            
            if not more_button:
                return {
                    'writers': 'Information not available',
                    'producers': 'Information not available',
                    'source': 'spotify_modern_error',
                    'error': 'More button not found'
                }
            
            # Click more button
            driver.execute_script("arguments[0].click();", more_button)
            time.sleep(2)
            
            # Find and click "View credits"
            credits_clicked = False
            credits_options = ["View credits", "Credits", "Song credits", "Show credits"]
            
            for credits_text in credits_options:
                try:
                    credits_element = WebDriverWait(driver, 3).until(
                        EC.element_to_be_clickable((By.XPATH, f"//*[contains(text(), '{credits_text}')]"))
                    )
                    driver.execute_script("arguments[0].click();", credits_element)
                    logger.info(f"✅ Clicked: {credits_text}")
                    credits_clicked = True
                    time.sleep(4)  # Wait for credits page to load
                    break
                except TimeoutException:
                    continue
            
            if not credits_clicked:
                return {
                    'writers': 'Information not available',
                    'producers': 'Information not available',
                    'source': 'spotify_modern_error',
                    'error': 'Credits option not found'
                }
            
            # Extract credits from the credits page
            return self.extract_credits_from_page(driver)
            
        except Exception as e:
            logger.error(f"❌ Error in track extraction: {e}")
            return {
                'writers': 'Information not available',
                'producers': 'Information not available',
                'source': 'spotify_modern_error',
                'error': str(e)
            }

def get_modern_spotify_credits(driver, track_url: str) -> Dict:
    """
    Main function to extract Spotify credits using modern selectors
    
    Args:
        driver: Selenium WebDriver instance
        track_url: Spotify track URL
        
    Returns:
        dict: {'writers': str, 'producers': str, 'source': str} or error info
    """
    extractor = ModernSpotifyCreditsExtractor()
    return extractor.extract_from_track_url(driver, track_url)

def get_modern_spotify_credits_authenticated(song_title: str, artist_name: str) -> Dict:
    """
    Get credits using authenticated modern Spotify scraper
    
    Args:
        song_title: Title of the song
        artist_name: Name of the artist
        
    Returns:
        Dict with credits or error info
    """
    from scrapers.spotify_auth import SpotifyAuthenticator
    
    auth = SpotifyAuthenticator()
    
    try:
        # Get authenticated driver
        driver = auth.get_authenticated_driver()
        if not driver:
            return {
                'writers': 'Authentication failed',
                'producers': 'Authentication failed',
                'source': 'spotify_auth_error',
                'error': 'Could not create authenticated Chrome driver'
            }
        
        logger.info(f"🎵 Searching for: {song_title} by {artist_name}")
        
        # Search for the song
        search_query = f"{song_title} {artist_name}".replace(" ", "%20")
        search_url = f"https://open.spotify.com/search/{search_query}"
        
        logger.info(f"🔍 Searching: {search_url}")
        driver.get(search_url)
        time.sleep(4)
        
        # Find track
        track_elements = driver.find_elements(By.CSS_SELECTOR, "a[href*='/track/']")
        
        if not track_elements:
            return {
                'writers': 'Song not found',
                'producers': 'Song not found',
                'source': 'spotify_search_error',
                'error': 'Could not find song in search results'
            }
        
        track_url = track_elements[0].get_attribute('href')
        logger.info(f"✅ Found track: {track_url}")
        
        # Extract credits using authenticated driver
        extractor = ModernSpotifyCreditsExtractor()
        return extractor.extract_from_track_url(driver, track_url)
        
    except Exception as e:
        logger.error(f"Error in authenticated Spotify credits: {e}")
        return {
            'writers': 'Error occurred',
            'producers': 'Error occurred',
            'source': 'spotify_auth_error',
            'error': str(e)
        }
    
    finally:
        auth.close()

# Test function
if __name__ == "__main__":
    print("🧪 Testing Modern Spotify Credit Extractor")
    print("This module provides modern selectors for current Spotify structure")
    print("Use get_modern_spotify_credits(driver, track_url) to extract credits") 