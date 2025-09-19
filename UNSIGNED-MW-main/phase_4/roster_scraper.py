#!/usr/bin/env python3
"""
Generic Roster Scraper
======================

A flexible scraper that can handle different roster page formats:
- Electric Feel style (sections with headers)
- SongsYouLike style (simple lists)
- Other formats with roster/artist sections

Usage:
    python roster_scraper.py --url https://example.com/roster
    python roster_scraper.py --url https://example.com/roster --headless
"""

import time
import json
import logging
import os
import re
import argparse
from datetime import datetime
from typing import List, Dict, Any, Optional
from urllib.parse import urlparse
from collections import defaultdict

# Web scraping imports
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup

# Import database handler
from database import RosterDatabase

# ============================================================================
# LOGGING SETUP
# ============================================================================

def setup_logging():
    """Setup logging configuration"""
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(log_dir, f"roster_scraper_{timestamp}.log")
    
    return log_file

def log_message(message, level='INFO'):
    """Log a message to file and console"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] {level}: {message}"
    print(log_entry)
    
    # Also write to log file
    try:
        with open("logs/roster_scraper.log", "a", encoding="utf-8") as f:
            f.write(log_entry + "\n")
    except:
        pass

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def clean_text(text):
    """Clean and normalize text"""
    if not text:
        return ""
    return re.sub(r'\s+', ' ', text.strip())

def is_artist_name(text):
    """Check if text looks like an artist name (filtering only, do not lowercase for output)"""
    if not text or len(text) < 2 or len(text) > 50:
        return False
    
    # Skip common non-artist words
    skip_words = [
        'roster', 'artists', 'talent', 'team', 'about', 'contact', 'home', 
        'menu', 'search', 'music', 'management', 'publisher', 'records',
        'click', 'learn', 'more', 'view', 'all', 'news', 'events',
        'staff', 'info', 'rsvp', 'events', 'more', 'about', '©2023',
        'electric feel', 'electricfeel', 'ventures', 'studios',
        'song writers', 'recording artists', 'ef management', 'ef records',
        'ef publishing', 'ef eu', 'connect', 'subscribe', 'submit'
    ]
    
    text_lower = text.lower().strip()
    
    # Skip if it contains any of the skip words (using word boundaries)
    for skip_word in skip_words:
        if re.search(r'\b' + re.escape(skip_word) + r'\b', text_lower):
            return False
    
    # Skip if it's all uppercase and looks like a section header
    if text.isupper() and len(text) > 5 and any(header_word in text_lower for header_word in ['producers', 'writers', 'artists', 'management', 'records', 'publishing']):
        return False
    
    # Skip if it looks like a button or UI element
    if any(ui_word in text_lower for ui_word in ['button', 'link', 'tab', 'section', 'page']):
        return False
    
    # Skip if it's just punctuation or special characters
    if not re.search(r'[A-Za-z]', text):
        return False
    
    # Check if it looks like a name (has letters, reasonable length)
    if re.match(r'^[A-Za-z0-9\s\-\'\.\&]+$', text) and 1 <= len(text.split()) <= 4:
        # Additional check: should not be all the same character
        if len(set(text_lower)) < 3:
            return False
        return True
    
    return False

def extract_company_name(url: str, page_title: str) -> str:
    """Extract company name from URL or page title"""
    # Try to extract from domain
    domain = urlparse(url).netloc.lower()
    
    # Common domain patterns
    if 'electricfeel' in domain:
        return "Electric Feel"
    elif 'songsyoulike' in domain:
        return "SongsYouLike"
    elif 'electricfeelent.com' in domain:
        return "Electric Feel"
    
    # Try to extract from page title
    title_lower = page_title.lower()
    if 'electric feel' in title_lower:
        return "Electric Feel"
    elif 'songs you like' in title_lower:
        return "SongsYouLike"
    
    # Fallback: use domain name
    domain_parts = domain.split('.')
    if len(domain_parts) >= 2:
        return domain_parts[-2].title()
    
    return "Unknown Company"

# ============================================================================
# GENERIC ROSTER SCRAPER
# ============================================================================

class GenericRosterScraper:
    """Generic scraper that can handle different roster page formats"""
    
    def __init__(self, headless: bool = True, timeout: int = 10):
        """Initialize the scraper"""
        self.headless = headless
        self.timeout = timeout
        self.driver = None
        self.wait = None
        
        # Setup logging
        self.log_file = setup_logging()
        log_message("Initializing Generic Roster Scraper")
        
        self._setup_driver()
    
    def _setup_driver(self):
        """Setup Chrome WebDriver with appropriate options"""
        try:
            chrome_options = Options()
            
            if self.headless:
                chrome_options.add_argument("--headless")
            
            # Add other options for better performance
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            
            # Initialize WebDriver
            self.driver = webdriver.Chrome(options=chrome_options)
            
            # Set window size
            self.driver.set_window_size(1920, 1080)
            
            # Set page load timeout
            self.driver.set_page_load_timeout(self.timeout)
            
            # Initialize WebDriverWait
            self.wait = WebDriverWait(self.driver, self.timeout)
            
            log_message("✅ Chrome WebDriver initialized successfully")
            print("✅ Chrome WebDriver initialized")
            
        except Exception as e:
            error_msg = f"❌ Failed to initialize Chrome WebDriver: {str(e)}"
            log_message(error_msg, 'ERROR')
            print(error_msg)
            raise
    
    def navigate_to(self, url: str):
        """Navigate to a URL with error handling"""
        try:
            log_message(f"🌐 Navigating to: {url}")
            print(f"🌐 Navigating to: {url}")
            
            self.driver.get(url)
            
            # Wait for page to load
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            
            log_message("✅ Navigation successful")
            print("✅ Navigation successful")
            
        except TimeoutException:
            error_msg = f"❌ Timeout navigating to {url}"
            log_message(error_msg, 'ERROR')
            print(error_msg)
            raise
        except Exception as e:
            error_msg = f"❌ Error navigating to {url}: {str(e)}"
            log_message(error_msg, 'ERROR')
            print(error_msg)
            raise
    
    def detect_roster_format(self) -> str:
        """Detect the type of roster format on the page"""
        try:
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            page_text = soup.get_text().lower()
            
            # Check for Electric Feel style sections
            if any(keyword in page_text for keyword in ['ef management', 'ef records', 'ef publishing']):
                return 'electric_feel'
            
            # Check for SongsYouLike style (simple roster)
            if 'roster' in page_text and not any(keyword in page_text for keyword in ['ef management', 'ef records', 'ef publishing']):
                return 'songsyoulike'
            
            # Check for general roster sections
            if any(keyword in page_text for keyword in ['management', 'publishing', 'records', 'roster', 'artists']):
                return 'sectioned'
            
            # Default to simple format
            return 'simple'
            
        except Exception as e:
            print(f"❌ Error detecting roster format: {str(e)}")
            return 'simple'
    
    def find_roster_sections(self):
        """Find roster sections on the page based on detected format"""
        try:
            format_type = self.detect_roster_format()
            print(f"🔍 Detected format: {format_type}")
            
            if format_type == 'electric_feel':
                return self._find_electric_feel_sections()
            elif format_type == 'songsyoulike':
                return self._find_songsyoulike_sections()
            else:
                return self._find_general_sections()
                
        except Exception as e:
            print(f"❌ Error finding roster sections: {str(e)}")
            return []
    
    def _find_electric_feel_sections(self):
        """Find Electric Feel style roster sections"""
        roster_sections = []
        
        # Look for Electric Feel specific section headers
        ef_headers = self.driver.find_elements(By.CSS_SELECTOR, 'h1, h2, h3, h4, h5, h6')
        
        for header in ef_headers:
            text = clean_text(header.text).lower()
            
            # Look for specific Electric Feel roster section headers
            if any(keyword in text for keyword in ['ef management', 'ef records', 'ef publishing', 'management', 'records', 'publishing']):
                print(f"🎯 Found EF roster section: {header.text}")
                
                # Try to find the container that holds the artists for this section
                try:
                    parent = header.find_element(By.XPATH, './..')
                    if parent:
                        roster_sections.append(parent)
                        print(f"  📦 Added parent container for: {header.text}")
                except:
                    roster_sections.append(header)
                    print(f"  📋 Added header for: {header.text}")
        
        return roster_sections
    
    def _find_songsyoulike_sections(self):
        """Find SongsYouLike style roster sections (reverted: just use the body)"""
        body = self.driver.find_element(By.TAG_NAME, 'body')
        return [body]
    
    def _find_general_sections(self):
        """Find general roster sections"""
        roster_sections = []
        
        # Look for headers that might indicate roster sections
        headers = self.driver.find_elements(By.CSS_SELECTOR, 'h1, h2, h3, h4, h5, h6')
        
        for header in headers:
            text = clean_text(header.text).lower()
            
            if any(keyword in text for keyword in ['roster', 'artists', 'talent', 'management', 'publishing', 'records']):
                print(f"🎯 Found roster section: {header.text}")
                
                try:
                    parent = header.find_element(By.XPATH, './..')
                    if parent:
                        roster_sections.append(parent)
                except:
                    roster_sections.append(header)
        
        # If no specific sections found, return the body
        if not roster_sections:
            body = self.driver.find_element(By.TAG_NAME, 'body')
            roster_sections.append(body)
        
        return roster_sections
    
    def extract_artists_from_section(self, section_element):
        """Extract artist names for SongsYouLike by collecting lines after 'ROSTER' heading until next heading or end"""
        # Special handling for SongsYouLike: if section_element is the 'ROSTER' heading, get following siblings
        try:
            if section_element.text.strip().upper() == 'ROSTER':
                parent = section_element.find_element(By.XPATH, './..')
                # Get all children of the parent
                children = parent.find_elements(By.XPATH, './*')
                found_roster = False
                artists = []
                for child in children:
                    text = child.text.strip()
                    if not text:
                        continue
                    if text.upper() == 'ROSTER':
                        found_roster = True
                        continue
                    if found_roster:
                        # Stop if we hit another heading (e.g., all uppercase or bold)
                        if text.isupper() and len(text) < 20:
                            break
                        if is_artist_name(text):
                            artists.append(text)
                return artists
            else:
                # Fallback to original extraction for other sections
                artists = []
                text_elements = section_element.find_elements(By.CSS_SELECTOR, 'p, span, div, a, li')
                for element in text_elements:
                    text = element.text.strip()
                    if '\n' in text:
                        lines = text.split('\n')
                        for line in lines:
                            line = line.strip()
                            if is_artist_name(line):
                                artists.append(line)
                    else:
                        if is_artist_name(text):
                            artists.append(text)
                # Remove duplicates
                seen = set()
                unique_artists = []
                for artist in artists:
                    if artist not in seen:
                        seen.add(artist)
                        unique_artists.append(artist)
                return unique_artists
        except Exception as e:
            print(f"❌ Error extracting artists from SongsYouLike section: {str(e)}")
            return []
    
    def classify_roster_type(self, section_element, format_type: str):
        """Classify the type of roster section"""
        try:
            text = clean_text(section_element.text).lower()

            # For SongsYouLike format, if the section is the 'ROSTER' heading, return 'management'
            if format_type == 'songsyoulike' and text.strip() == 'roster':
                return 'management'
            
            # For Electric Feel format
            if format_type == 'electric_feel':
                if any(keyword in text for keyword in ['ef management', 'management']):
                    return 'management'
                if any(keyword in text for keyword in ['ef publishing', 'publishing', 'publisher']):
                    return 'publishing'
                if any(keyword in text for keyword in ['ef records', 'records', 'record label']):
                    return 'records'
            
            # For general formats
            else:
                if any(keyword in text for keyword in ['management', 'manage', 'manager']):
                    return 'management'
                if any(keyword in text for keyword in ['publishing', 'publisher', 'publish']):
                    return 'publishing'
                if any(keyword in text for keyword in ['records', 'record', 'label']):
                    return 'records'
            
            # If we can't determine, return None
            return None
            
        except Exception as e:
            print(f"❌ Error classifying roster type: {str(e)}")
            return None
    
    def scrape_roster(self, url: str) -> Dict[str, Any]:
        """Scrape roster data from any URL"""
        try:
            print("🕷️  Generic Roster Scraper")
            print("=" * 50)
            
            # Navigate to the roster page
            self.navigate_to(url)
            
            # Get page info
            page_title = self.driver.title
            print(f"📄 Page Title: {page_title}")
            
            # Extract company name
            company_name = extract_company_name(url, page_title)
            print(f"🏢 Company: {company_name}")
            
            # Wait a bit for dynamic content to load
            time.sleep(3)
            
            # Detect format and find roster sections
            format_type = self.detect_roster_format()
            roster_sections = self.find_roster_sections()
            
            # Initialize roster data
            roster_data = {
                "music_company": company_name,
                "management_roster": [],
                "publishing_roster": [],
                "records_roster": [],
                "scraped_at": datetime.now().isoformat(),
                "roster_url": url
            }
            
            # Process each roster section
            for i, section in enumerate(roster_sections):
                try:
                    # Classify the roster type
                    roster_type = self.classify_roster_type(section, format_type)
                    
                    # Skip sections we can't classify
                    if roster_type is None:
                        print(f"⚠️  Section {i+1}: Could not classify roster type, skipping")
                        continue
                    
                    # Extract artists from this section
                    artists = self.extract_artists_from_section(section)
                    
                    print(f"📋 Section {i+1} ({roster_type}): {len(artists)} artists")
                    
                    # Add artists to appropriate roster
                    if roster_type == 'management':
                        roster_data["management_roster"].extend(artists)
                    elif roster_type == 'publishing':
                        roster_data["publishing_roster"].extend(artists)
                    elif roster_type == 'records':
                        roster_data["records_roster"].extend(artists)
                    
                except Exception as e:
                    print(f"⚠️  Error processing section {i+1}: {str(e)}")
                    continue
            
            # Remove duplicates within each roster (but allow across rosters)
            roster_data["management_roster"] = list(dict.fromkeys(roster_data["management_roster"]))
            roster_data["publishing_roster"] = list(dict.fromkeys(roster_data["publishing_roster"]))
            roster_data["records_roster"] = list(dict.fromkeys(roster_data["records_roster"]))
            
            # Print summary
            print(f"\n📊 Roster Summary:")
            print(f"  Management: {len(roster_data['management_roster'])} artists")
            print(f"  Publishing: {len(roster_data['publishing_roster'])} artists")
            print(f"  Records: {len(roster_data['records_roster'])} artists")
            
            return roster_data
            
        except Exception as e:
            error_msg = f"❌ Error scraping roster: {str(e)}"
            log_message(error_msg, 'ERROR')
            print(error_msg)
            return {}
    
    def save_roster_data(self, roster_data: Dict[str, Any], filename: str = None):
        """Save roster data to JSON file, merging with existing data if present"""
        try:
            if not filename:
                filename = "roster.json"
            
            data_dir = "data"
            if not os.path.exists(data_dir):
                os.makedirs(data_dir)
            
            filepath = os.path.join(data_dir, filename)
            
            # Load existing data if file exists
            existing_data = []
            if os.path.exists(filepath):
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        loaded_data = json.load(f)
                    
                    # Handle both old format (single object) and new format (list)
                    if isinstance(loaded_data, list):
                        existing_data = loaded_data
                        print(f"📂 Loaded existing data with {len(existing_data)} companies")
                    elif isinstance(loaded_data, dict):
                        # Convert old single-object format to new list format
                        existing_data = [loaded_data]
                        print(f"📂 Converted old format to new format with 1 company")
                    else:
                        print("⚠️  Unexpected data format, starting fresh")
                        existing_data = []
                        
                except json.JSONDecodeError:
                    print("⚠️  Existing roster.json is invalid, starting fresh")
                    existing_data = []
            
            # Check if this company already exists
            company_name = roster_data.get("music_company", "Unknown")
            existing_company_index = None
            
            for i, company in enumerate(existing_data):
                if isinstance(company, dict) and company.get("music_company") == company_name:
                    existing_company_index = i
                    print(f"🔄 Updating existing company: {company_name}")
                    break
            
            # Update or add the company data
            if existing_company_index is not None:
                # Update existing company
                existing_data[existing_company_index] = roster_data
            else:
                # Add new company
                existing_data.append(roster_data)
                print(f"➕ Added new company: {company_name}")
            
            # Save the merged data
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(existing_data, f, indent=2, ensure_ascii=False)
            
            log_message(f"💾 Saved roster data to: {filepath}")
            print(f"💾 Saved roster data to: {filepath} (total companies: {len(existing_data)})")
            
            return filepath
            
        except Exception as e:
            error_msg = f"❌ Error saving: {str(e)}"
            log_message(error_msg, 'ERROR')
            print(error_msg)
            return None
    
    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()
            log_message("🔒 Browser closed")
            print("🔒 Browser closed")

# ============================================================================
# MAIN FUNCTION
# ============================================================================

def main():
    """Main function to run the generic roster scraper"""
    parser = argparse.ArgumentParser(description='Generic Roster Scraper for Music Companies')
    parser.add_argument('--url', required=True, help='URL to scrape')
    parser.add_argument('--headless', action='store_true', help='Run browser in headless mode')
    parser.add_argument('--output', help='Output filename (optional)')
    
    args = parser.parse_args()
    
    print("🎵 Generic Roster Scraper")
    print("=" * 50)
    
    # Initialize scraper
    scraper = GenericRosterScraper(headless=args.headless)
    
    try:
        # Scrape roster
        roster_data = scraper.scrape_roster(args.url)
        
        if roster_data:
            print(f"\n✅ Successfully scraped roster")
            
            # Save to JSON
            output_file = scraper.save_roster_data(roster_data, args.output)
            
            # Display the structured table
            print(f"\n📋 Roster Table:")
            print(f"music_company = {roster_data['music_company']}")
            print(f"management_roster = {', '.join(roster_data['management_roster'][:5])}{'...' if len(roster_data['management_roster']) > 5 else ''}")
            print(f"publishing_roster = {', '.join(roster_data['publishing_roster'][:5])}{'...' if len(roster_data['publishing_roster']) > 5 else ''}")
            print(f"records_roster = {', '.join(roster_data['records_roster'][:5])}{'...' if len(roster_data['records_roster']) > 5 else ''}")
            
            # Save to database
            try:
                db = RosterDatabase()
                # Convert to database format - now just pass the roster data directly
                db_entries = [roster_data]
                inserted = db.insert_roster_data(db_entries)
                print(f"🗄️  Inserted {inserted} roster entries into database")
            except Exception as e:
                print(f"⚠️  Database insertion failed: {str(e)}")
            
        else:
            print("❌ No roster data found")
    
    except KeyboardInterrupt:
        print("\n⏹️  Scraping interrupted by user")
    except Exception as e:
        print(f"❌ Error during scraping: {str(e)}")
    finally:
        scraper.close()

if __name__ == "__main__":
    main()


