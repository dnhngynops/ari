import re
import time
import logging
from datetime import datetime
from urllib.parse import urlparse
from collections import defaultdict
import traceback
import sys
import os

# Add project root and phase4 to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
phase4_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)
sys.path.insert(0, phase4_dir)

from bs4 import BeautifulSoup
import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException, NoSuchElementException

# Import our working browser and Phase 4 utilities!
from enhanced_browser_with_profile import EnhancedBrowserWithProfile
from publisher_data import PublisherData
from json_utils import ensure_data_dir
from producer_data_model import ProducerDataModel

# ============================================================================
# LOGGING SETUP
# ============================================================================

def setup_logging():
    """Set up logging configuration"""
    logging.basicConfig(
        filename='publisher_search.log', 
        level=logging.INFO,
        format='%(asctime)s - %(message)s', 
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    return 'publisher_search.log'

def log_message(message, level='INFO'):
    """Log a message with the specified level"""
    if level == 'ARTIST':
        logging.info("\n" + "=" * 80)
        logging.info(" " * 4 + "SEARCHING FOR ARTIST:".center(72))
        logging.info(" " * 4 + message.center(72))
        logging.info("=" * 80 + "\n")
    else:
        logging.info(" " * 4 + message)

# ============================================================================
# PUBLISHER EXTRACTOR CLASS (same as before)
# ============================================================================

class PublisherExtractor:
    """Class to handle publisher extraction from various sources"""
    
    def __init__(self, publisher_data):
        self.publisher_data = publisher_data
    
    def extract_from_text(self, text):
        """Extract publisher name from text by looking for known publisher names"""
        for publisher, variations in self.publisher_data.all_publishers.items():
            for variation in variations:
                if variation.lower() in text.lower():
                    return publisher
        return None
    
    def extract_from_domain(self, url):
        """Extract publisher from a domain name"""
        parsed_url = urlparse(url)
        domain = parsed_url.netloc.lower()
        
        # Remove www. and common TLDs
        domain = re.sub(r'^www\.', '', domain)
        domain = re.sub(r'\.(com|net|org|co|io)$', '', domain)
        
        # Split by dots and dashes
        parts = re.split(r'[.\-]', domain)
        
        for publisher, variations in self.publisher_data.all_publishers.items():
            for variation in variations:
                variation_lower = variation.lower()
                variation_concatenated = re.sub(r'\s+', '', variation_lower)
                variation_hyphenated = re.sub(r'\s+', '-', variation_lower)
                
                if variation_lower in domain or variation_concatenated in domain or variation_hyphenated in domain:
                    return publisher
        
        return None
    
    def extract_relevant_publisher(self, soup, artist_name):
        """Extract publisher mention that appears in the same context as the artist name"""
        artist_name_lower = artist_name.lower()
        first_name = artist_name.split()[0].lower()
        last_name = artist_name.split()[-1].lower() if len(artist_name.split()) > 1 else first_name
        
        log_message(f"Looking for publishers in content with artist: {artist_name} (first: {first_name}, last: {last_name})")
        
        # Find all potential publisher mentions
        publisher_mentions = []
        for publisher, variations in self.publisher_data.all_publishers.items():
            for variation in variations:
                # Find any element containing this publisher variation
                try:
                    # Handle possessive forms by looking for variation followed by apostrophe
                    # Use a more flexible regex pattern
                    pattern = re.compile(r'\b' + re.escape(variation) + r"(?:'s|\s+|\b)", re.I)
                    elements = soup.find_all(string=pattern)
                    if elements:
                        log_message(f"Found {len(elements)} mentions of '{variation}' (publisher: {publisher})")
                        for element in elements:
                            publisher_mentions.append((element, publisher))
                except Exception as e:
                    # Skip any regex compilation errors
                    log_message(f"Error with regex for {variation}: {str(e)}")
                    continue
        
        if not publisher_mentions:
            log_message("No publisher mentions found in content")
            return None
            
        log_message(f"Found {len(publisher_mentions)} total publisher mentions")
        
        # First look for close proximity between publisher and full artist name
        for mention, publisher in publisher_mentions:
            # Define the context as the parent element and its siblings
            context = mention.parent
            if not context:
                continue
                
            # Expand context to include grandparent and its siblings for wider scope
            context_elements = [
                str(context),
                str(context.next_sibling) if context.next_sibling else '',
                str(context.previous_sibling) if context.previous_sibling else ''
            ]
            
            # Add grandparent context if available
            if context.parent:
                context_elements.extend([
                    str(context.parent),
                    str(context.parent.next_sibling) if context.parent and context.parent.next_sibling else '',
                    str(context.parent.previous_sibling) if context.parent and context.parent.previous_sibling else ''
                ])
                
            context_text = ' '.join(context_elements)
            
            # Check if the artist name is in the same context
            if artist_name_lower in context_text.lower():
                log_message(f"Found publisher {publisher} in same context as full artist name")
                return publisher
        
        # If no match with full name, try matching with first name or last name
        for mention, publisher in publisher_mentions:
            context = mention.parent
            if not context:
                continue
                
            # Build context same as above
            context_elements = [
                str(context),
                str(context.next_sibling) if context.next_sibling else '',
                str(context.previous_sibling) if context.previous_sibling else ''
            ]
            
            if context.parent:
                context_elements.extend([
                    str(context.parent),
                    str(context.parent.next_sibling) if context.parent and context.parent.next_sibling else '',
                    str(context.parent.previous_sibling) if context.parent and context.parent.previous_sibling else ''
                ])
                
            context_text = ' '.join(context_elements)
            
            # Look for context with just first or last name - sometimes articles use only one
            context_lower = context_text.lower()
            if first_name in context_lower or last_name in context_lower:
                log_message(f"Found publisher {publisher} in same context as artist first/last name")
                return publisher
        
        log_message("No publisher found in same context as artist")
        return None
    
    def find_publisher_mentions(self, soup):
        """Find all publisher mentions in a BeautifulSoup object and return a count dictionary"""
        publisher_mentions = defaultdict(int)
        
        for publisher, variations in self.publisher_data.all_publishers.items():
            for variation in variations:
                try:
                    # Use a more flexible regex pattern
                    pattern = re.compile(r'\b' + re.escape(variation) + r"(?:'s|\s+|\b)", re.I)
                    elements = soup.find_all(string=pattern)
                    if elements:
                        publisher_mentions[publisher] += len(elements)
                        log_message(f"Found {len(elements)} mentions of '{variation}' (publisher: {publisher})")
                except Exception as e:
                    # Skip any regex compilation errors
                    log_message(f"Error with regex for {variation}: {str(e)}")
                    continue
        
        return dict(publisher_mentions)

# ============================================================================
# URL CLASSIFIER CLASS - NEW: Captures valuable URLs during publisher search
# ============================================================================

class URLClassifier:
    """Classify and capture valuable URLs found during publisher searches"""
    
    def __init__(self):
        self.captured_urls = {
            'wikipedia': [],
            'official_website': [],
            'roster_page': [],
            'spotify_songwriter': [],
            'instagram': [],
            'genius': [],
            'other_valuable': []
        }
    
    def classify_and_capture_url(self, url, title="", snippet=""):
        """Classify a URL and capture it if valuable"""
        url_lower = url.lower()
        title_lower = title.lower()
        
        # 1. Wikipedia pages
        if 'wikipedia.org' in url_lower:
            self.captured_urls['wikipedia'].append({
                'url': url,
                'title': title,
                'snippet': snippet,
                'type': 'wikipedia'
            })
            return 'wikipedia'
        
        # 2. Official Spotify songwriter pages
        if 'artists.spotify.com/songwriter' in url_lower or 'artists.spotify.com/c/' in url_lower:
            self.captured_urls['spotify_songwriter'].append({
                'url': url,
                'title': title,
                'snippet': snippet,
                'type': 'spotify_songwriter'
            })
            return 'spotify_songwriter'
        
        # 3. Instagram profiles
        if 'instagram.com' in url_lower and '/p/' not in url_lower:  # Exclude individual posts
            self.captured_urls['instagram'].append({
                'url': url,
                'title': title,
                'snippet': snippet,
                'type': 'instagram'
            })
            return 'instagram'
        
        # 4. Genius profiles and pages
        if 'genius.com' in url_lower:
            # Look for artist/producer profiles rather than song pages
            if '/artists/' in url_lower or '/producers/' in url_lower or 'producer' in title_lower:
                self.captured_urls['genius'].append({
                    'url': url,
                    'title': title,
                    'snippet': snippet,
                    'type': 'genius'
                })
                return 'genius'
        
        # 5. Publishing company roster pages
        roster_indicators = ['roster', 'artists', 'writers', 'songwriters', 'composers']
        publishing_domains = ['universalmusic', 'sonymusic', 'warnermusic', 'bmg', 'concord', 'kobalt']
        
        if any(indicator in url_lower for indicator in roster_indicators):
            if any(domain in url_lower for domain in publishing_domains):
                self.captured_urls['roster_page'].append({
                    'url': url,
                    'title': title,
                    'snippet': snippet,
                    'type': 'roster_page'
                })
                return 'roster_page'
        
        # 6. Official artist/producer websites
        # Look for official domains (usually artist name + .com, .net, .org)
        official_indicators = ['.com', '.net', '.org', '.io']
        unofficial_indicators = ['wikipedia', 'facebook', 'twitter', 'instagram', 'youtube', 'spotify', 'genius', 'allmusic']
        
        if any(indicator in url_lower for indicator in official_indicators):
            if not any(unofficial in url_lower for unofficial in unofficial_indicators):
                # Additional check: title should contain words like "official", "home", or artist name
                if any(word in title_lower for word in ['official', 'home', 'music', 'producer', 'songwriter']):
                    self.captured_urls['official_website'].append({
                        'url': url,
                        'title': title,
                        'snippet': snippet,
                        'type': 'official_website'
                    })
                    return 'official_website'
        
        # 7. Other valuable URLs (music industry sites, interviews, etc.)
        valuable_domains = ['billboard.com', 'variety.com', 'rollingstone.com', 'pitchfork.com', 
                           'musicbusinessworldwide.com', 'hypebot.com', 'digitalmusicnews.com']
        
        if any(domain in url_lower for domain in valuable_domains):
            self.captured_urls['other_valuable'].append({
                'url': url,
                'title': title,
                'snippet': snippet,
                'type': 'industry_publication'
            })
            return 'industry_publication'
        
        return None
    
    def get_captured_urls(self):
        """Get all captured URLs"""
        return self.captured_urls
    
    def get_summary(self):
        """Get a summary of captured URLs"""
        summary = {}
        total_captured = 0
        
        for category, urls in self.captured_urls.items():
            count = len(urls)
            summary[category] = count
            total_captured += count
        
        summary['total_captured'] = total_captured
        return summary

# ============================================================================
# PAGE CHECKER CLASS (same as before)
# ============================================================================

class PageChecker:
    """Class to handle checking and analyzing web pages for publisher information"""
    
    def __init__(self, publisher_data, extractor):
        self.publisher_data = publisher_data
        self.extractor = extractor
    
    def is_potential_roster_page(self, url, artist):
        """Check if a URL might be a publisher's artist roster page"""
        # Add logic for detecting roster pages
        return False
    
    def check_roster_page(self, url, artist):
        """Check a publisher's roster page for the artist"""
        return None, 0, None
    
    def check_spotify_artist_page(self, url):
        """Check Spotify songwriter page for publisher information"""
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Look for publisher information in Spotify's songwriter pages
                publisher_info = soup.find(string=re.compile(r"published|publisher", re.I))
                if publisher_info:
                    publisher = self.extractor.extract_from_text(publisher_info)
                    if publisher:
                        return publisher, 0.8, None
                        
            return None, 0, None
        except Exception as e:
            log_message(f"Error checking Spotify page {url}: {str(e)}")
            return None, 0, None
    
    def check_music_publication_page(self, url, artist):
        """Check a music publication page for publisher information about the artist"""
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Get publication date
                pub_date = self.get_publication_date(soup)
                
                # Look for publisher information
                publisher = self.extractor.extract_relevant_publisher(soup, artist)
                if publisher:
                    # Higher confidence for music publications
                    confidence = 0.9 if publisher in self.publisher_data.major_publishers else 0.95
                    return publisher, confidence, pub_date
                    
            return None, 0, None
        except Exception as e:
            log_message(f"Error checking music publication {url}: {str(e)}")
            return None, 0, None
    
    def check_general_page(self, url, artist):
        """Check a general web page for publisher information"""
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Get publication date
                pub_date = self.get_publication_date(soup)
                
                # Look for publisher information
                publisher = self.extractor.extract_relevant_publisher(soup, artist)
                if publisher:
                    confidence = 0.7 if publisher in self.publisher_data.major_publishers else 0.8
                    return publisher, confidence, pub_date
                    
            return None, 0, None
        except Exception as e:
            log_message(f"Error checking general page {url}: {str(e)}")
            return None, 0, None
    
    def get_publication_date(self, soup):
        """Extract publication date from page"""
        # Look for various date formats
        date_patterns = [
            r'\b(\d{1,2}/\d{1,2}/\d{4})\b',
            r'\b(\d{1,2}-\d{1,2}-\d{4})\b',
            r'\b(\d{4}-\d{1,2}-\d{1,2})\b'
        ]
        
        page_text = soup.get_text()
        for pattern in date_patterns:
            matches = re.findall(pattern, page_text)
            if matches:
                try:
                    return datetime.strptime(matches[0], '%m/%d/%Y')
                except:
                    try:
                        return datetime.strptime(matches[0], '%m-%d-%Y')
                    except:
                        try:
                            return datetime.strptime(matches[0], '%Y-%m-%d')
                        except:
                            continue
        return None
    
    def get_publication_date_from_url(self, url):
        """Extract publication date from URL"""
        # Look for date patterns in URL
        date_patterns = [
            r'/(\d{4})/(\d{1,2})/(\d{1,2})/',
            r'/(\d{4})-(\d{1,2})-(\d{1,2})/',
            r'/(\d{4})(\d{2})(\d{2})/'
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, url)
            if match:
                try:
                    year, month, day = match.groups()
                    return datetime(int(year), int(month), int(day))
                except:
                    continue
        return None
    
    @staticmethod
    def clean_publisher_name(name):
        """Clean up publisher name"""
        return name.strip()

# ============================================================================
# MAIN PUBLISHER SEARCH CLASS - UPDATED TO USE NEW BROWSER!
# ============================================================================

class PublisherSearch:
    """Main class for searching and finding publisher information"""
    
    def __init__(self, headless=False, db_path="../data/music_industry_production.db"):
        # Initialize publisher data
        self.publisher_data = PublisherData()
        self.extractor = PublisherExtractor(self.publisher_data)
        self.page_checker = PageChecker(self.publisher_data, self.extractor)
        self.headless = headless  # Store headless setting
        # NEW: URL classifier for capturing valuable URLs
        self.url_classifier = URLClassifier()
        # NEW: Producer data model for storing complex relationships
        self.producer_model = ProducerDataModel(db_path)
    
    def search_google(self, query, artist, max_pages=3, timeout=60, min_confidence=0.8):
        """
        🎯 UPDATED: Now uses our working Chrome profile browser!
        Search Google for publisher information about an artist
        """
        
        log_message(f"Starting Google search for: {query} (artist: {artist})")
        publishers_score = defaultdict(lambda: {'score': 0, 'occurrences': 0, 'date': None, 'url': None})  

        # 🚀 NEW: Use our working browser with Chrome profile!
        with EnhancedBrowserWithProfile(headless=self.headless) as browser:
            
            log_message("✅ Using Chrome profile browser - no CAPTCHA issues!")
            
            # Use the query directly - no more "near Los Angeles"!
            search_term = query
            log_message(f"Searching: {search_term}")
            
            # Navigate to Google and search
            success = browser.navigate_to_google(search_term)
            
            if not success:
                log_message("❌ Failed to perform Google search")
                return []
            
            log_message("✅ Google search successful!")
            
            # Process search results for multiple pages
            page_num = 1
            while page_num <= max_pages:
                log_message(f"Processing page {page_num}")
                
                # Get search results from our working browser
                search_results_data = browser.get_search_results()
                log_message(f"Found {len(search_results_data)} search results on page {page_num}")
                
                if not search_results_data and page_num == 1:
                    log_message("No search results found on first page")
                    break
                
                # Convert search results to URLs for processing
                result_urls = []
                for result in search_results_data:
                    url = result.get('url', '')
                    title = result.get('title', '')
                    snippet = result.get('snippet', '')
                    
                    # Check snippet for publisher mentions first
                    log_message(f"Examining result: {title}")
                    if snippet:
                        log_message(f"Snippet: {snippet[:100]}...")
                        
                        # Enhanced publisher detection in snippets
                        for publisher, variations in self.publisher_data.all_publishers.items():
                            for variation in variations:
                                if variation.lower() in snippet.lower():
                                    log_message(f"Found publisher '{variation}' in search snippet!")
                                    
                                    # Give snippet mentions high confidence
                                    base_score = 1.5
                                    confidence = base_score
                                    
                                    publishers_score[publisher]['score'] = max(publishers_score[publisher]['score'], confidence)
                                    publishers_score[publisher]['occurrences'] += 1
                                    publishers_score[publisher]['date'] = "From Google snippet"
                                    publishers_score[publisher]['url'] = url
                                    publishers_score[publisher]['source'] = "Google snippet"
                    
                    # Add URL for further processing
                    if url and url.startswith('http'):
                        result_urls.append(url)
                
                # Process the URLs
                potential_music_pubs = []
                other_urls = []
                
                for url in result_urls:
                    # Skip excluded domains
                    if self.publisher_data.is_domain_excluded(url):
                        log_message(f"Skipping excluded domain: {url}")
                        continue
                    
                    # Categorize URLs
                    log_message(f"Analyzing URL: {url}")
                    
                    # Check if it's a known music publication
                    if self.publisher_data.is_music_publication(url):
                        log_message(f"  → Identified as known music publication")
                        potential_music_pubs.append(url)
                        continue
                    
                    # Check if it might be a music publication
                    if self.publisher_data.detect_potential_music_publication(url):
                        log_message(f"  → Detected as potential music publication")
                        potential_music_pubs.append(url)
                        continue
                        
                    # Not a music publication, add to other URLs
                    log_message(f"  → Adding to general URLs")
                    other_urls.append(url)

                # Process music publications first
                for url in potential_music_pubs:
                    log_message(f"Checking music publication: {url}")
                    publisher, confidence, pub_date = self.page_checker.check_music_publication_page(url, artist)
                    if publisher:
                        publishers_score[publisher]['score'] = max(publishers_score[publisher]['score'], confidence)
                        publishers_score[publisher]['occurrences'] += 1
                        publishers_score[publisher]['date'] = pub_date
                        publishers_score[publisher]['url'] = url
                        publishers_score[publisher]['source'] = "Music Publication"

                # Then process other URLs
                for url in other_urls:
                    log_message(f"Checking general URL: {url}")
                    
                    # Check for Spotify for Songwriters page
                    if "artists.spotify.com/songwriter" in url:
                        log_message(f"Found Spotify Songwriter's page: {url}")
                        publisher, confidence, pub_date = self.page_checker.check_spotify_artist_page(url)
                        if publisher:
                            confidence_score = 0.75 if publisher in self.publisher_data.major_publishers else 1.0
                            publishers_score[publisher]['score'] = max(publishers_score[publisher]['score'], confidence_score)
                            publishers_score[publisher]['occurrences'] += 1
                            publishers_score[publisher]['date'] = pub_date or "Not found"
                            publishers_score[publisher]['url'] = url
                            publishers_score[publisher]['source'] = "Spotify"
                    else:
                        # Check general pages
                        publisher, confidence, pub_date = self.page_checker.check_general_page(url, artist)
                        if publisher:
                            publishers_score[publisher]['score'] = max(publishers_score[publisher]['score'], confidence)
                            publishers_score[publisher]['occurrences'] += 1
                            publishers_score[publisher]['date'] = pub_date
                            publishers_score[publisher]['url'] = url
                            publishers_score[publisher]['source'] = "General page"

                # For multiple pages, we'd need to navigate to next page
                # For now, just process the first page
                break

        # Filter and rank results
        log_message("Analyzing results...")
        valid_publishers = []
        
        for publisher, data in publishers_score.items():
            if data['score'] >= min_confidence:
                log_message(f"Publisher: {publisher}, Score: {data['score']:.2f}, Occurrences: {data['occurrences']}")
                valid_publishers.append({
                    'publisher': publisher,
                    'confidence': data['score'],
                    'occurrences': data['occurrences'],
                    'date': data['date'],
                    'url': data['url'],
                    'source': data.get('source', 'Unknown')
                })
        
        # Sort by confidence score
        valid_publishers.sort(key=lambda x: x['confidence'], reverse=True)
        
        log_message(f"Found {len(valid_publishers)} publishers above confidence threshold")
        return valid_publishers

    def search_for_artist(self, artist_name):
        """Search for publisher information for a specific producer"""
        log_message(artist_name, 'PRODUCER')
        
        # Reset URL classifier for this search
        self.url_classifier = URLClassifier()
        
        # Correct common misspellings/variations
        corrected_name = self._correct_artist_name(artist_name)
        if corrected_name != artist_name:
            log_message(f"Corrected producer name: {artist_name} → {corrected_name}")
            artist_name = corrected_name
        
        # Try different search strategies - UPDATED FOR COMPREHENSIVE DATA COLLECTION!
        search_queries = [
            f'{artist_name} producer',
            f'{artist_name} producer publisher',
            f'{artist_name} music producer publisher',
            f'{artist_name} producer publishing deal',
            f'{artist_name} producer manager'
        ]
        
        all_results = []
        
        # 🚀 IMPROVED: Open ONE browser window and do all searches in the same window
        print(f"\n🔍 Searching for producer publisher info: {artist_name}")
        print(f"📝 Will try {len(search_queries)} different search strategies...")
        print(f"📊 Also capturing: Wikipedia, official sites, roster pages, Spotify pages, Instagram, Genius")
        
        log_message("🚀 Opening browser for all searches...")
        with EnhancedBrowserWithProfile(headless=self.headless) as browser:
            log_message("✅ Browser opened - will perform multiple searches in SAME window")
            print("✅ Browser window opened - reusing for all searches")
            
            for i, query in enumerate(search_queries, 1):
                print(f"\n   🔍 Search {i}/{len(search_queries)}: {query}")
                log_message(f"Trying search query {i}/{len(search_queries)}: {query}")
                
                # Use the existing browser for this search (same window)
                results = self._search_google_with_browser(browser, query, artist_name, max_pages=2, min_confidence=0.7)
                
                if results:
                    print(f"      ✅ Found {len(results)} results")
                    log_message(f"Found {len(results)} results for query: {query}")
                    all_results.extend(results)
                    # If we found good results, we can stop trying other queries
                    if any(r['confidence'] > 0.9 for r in results):
                        print(f"      🎯 High confidence result found - stopping search")
                        log_message("Found high-confidence results, stopping search")
                        break
                else:
                    print(f"      ❌ No results")
                    log_message(f"No results for query: {query}")
                
                # Small delay between searches to be more human-like
                if i < len(search_queries):  # Don't wait after last search
                    print(f"      ⏱️ Waiting 2 seconds before next search...")
                    time.sleep(2)
        
        print("✅ Browser window closed after all searches completed")
        log_message("🔒 Browser closed after all searches completed")
        
        # Deduplicate and merge results
        final_results = {}
        for result in all_results:
            publisher = result['publisher']
            if publisher not in final_results or result['confidence'] > final_results[publisher]['confidence']:
                final_results[publisher] = result
        
        # Add captured URLs summary to results
        captured_urls = self.url_classifier.get_captured_urls()
        url_summary = self.url_classifier.get_summary()
        
        print(f"\n📊 URL Capture Summary:")
        print(f"   🔗 Total URLs captured: {url_summary['total_captured']}")
        print(f"   📖 Wikipedia: {url_summary['wikipedia']}")
        print(f"   🏠 Official websites: {url_summary['official_website']}")
        print(f"   📋 Roster pages: {url_summary['roster_page']}")
        print(f"   🎵 Spotify songwriter: {url_summary['spotify_songwriter']}")
        print(f"   📷 Instagram: {url_summary['instagram']}")
        print(f"   🎤 Genius: {url_summary['genius']}")
        print(f"   📰 Industry publications: {url_summary['other_valuable']}")
        
        # Prepare results for database storage
        search_results = {
            'publishers': list(final_results.values()),
            'captured_urls': captured_urls,
            'url_summary': url_summary
        }
        
        # NEW: Store results in database with complex relationship handling
        try:
            storage_result = self.producer_model.store_producer_search_results(artist_name, search_results)
            
            print(f"\n💾 DATABASE STORAGE:")
            print(f"   🆔 Producer ID: {storage_result['producer_id']}")
            print(f"   🎭 Producer Type: {storage_result['producer_type']}")
            if storage_result['producer_type'] == 'group' and storage_result['members']:
                print(f"   👥 Group Members: {len(storage_result['members'])}")
                for member in storage_result['members']:
                    print(f"      • {member['name']}")
            
            log_message(f"Stored producer data in database: {storage_result}")
            
        except Exception as e:
            print(f"\n⚠️  Database storage failed: {e}")
            log_message(f"Error storing producer data: {e}")
        
        # Return enhanced results with captured URLs
        return search_results

    def _search_google_with_browser(self, browser, query, artist, max_pages=3, timeout=60, min_confidence=0.8):
        """
        🎯 NEW: Search Google using an existing browser instance
        """
        
        log_message(f"Starting Google search for: {query} (artist: {artist})")
        publishers_score = defaultdict(lambda: {'score': 0, 'occurrences': 0, 'date': None, 'url': None})  

        log_message("✅ Using existing browser instance - more efficient!")
        
        # Use the query directly - no more "near Los Angeles"!
        search_term = query
        log_message(f"Searching: {search_term}")
        
        # Navigate to Google and search using existing browser
        success = browser.navigate_to_google(search_term)
        
        if not success:
            log_message("❌ Failed to perform Google search")
            return []
        
        log_message("✅ Google search successful!")
        
        # Process search results for multiple pages
        page_num = 1
        while page_num <= max_pages:
            log_message(f"Processing page {page_num}")
            
            # Get search results from our working browser
            search_results_data = browser.get_search_results()
            log_message(f"Found {len(search_results_data)} search results on page {page_num}")
            
            if not search_results_data and page_num == 1:
                log_message("No search results found on first page")
                break
            
            # Convert search results to URLs for processing
            result_urls = []
            for result in search_results_data:
                url = result.get('url', '')
                title = result.get('title', '')
                snippet = result.get('snippet', '')
                
                # NEW: Capture valuable URLs while processing
                if url and url.startswith('http'):
                    url_type = self.url_classifier.classify_and_capture_url(url, title, snippet)
                    if url_type:
                        log_message(f"🔗 Captured {url_type} URL: {title}")
                
                # Check snippet for publisher mentions first
                log_message(f"Examining result: {title}")
                if snippet:
                    log_message(f"Snippet: {snippet[:100]}...")
                    
                    # Enhanced publisher detection in snippets
                    for publisher, variations in self.publisher_data.all_publishers.items():
                        for variation in variations:
                            if variation.lower() in snippet.lower():
                                log_message(f"Found publisher '{variation}' in search snippet!")
                                
                                # Give snippet mentions high confidence
                                base_score = 1.5
                                confidence = base_score
                                
                                publishers_score[publisher]['score'] = max(publishers_score[publisher]['score'], confidence)
                                publishers_score[publisher]['occurrences'] += 1
                                publishers_score[publisher]['date'] = "From Google snippet"
                                publishers_score[publisher]['url'] = url
                                publishers_score[publisher]['source'] = "Google snippet"
                
                # Add URL for further processing
                if url and url.startswith('http'):
                    result_urls.append(url)
            
            # Process the URLs
            potential_music_pubs = []
            other_urls = []
            
            for url in result_urls:
                # Skip excluded domains
                if self.publisher_data.is_domain_excluded(url):
                    log_message(f"Skipping excluded domain: {url}")
                    continue
                
                # Categorize URLs
                log_message(f"Analyzing URL: {url}")
                
                # Check if it's a known music publication
                if self.publisher_data.is_music_publication(url):
                    log_message(f"  → Identified as known music publication")
                    potential_music_pubs.append(url)
                    continue
                
                # Check if it might be a music publication
                if self.publisher_data.detect_potential_music_publication(url):
                    log_message(f"  → Detected as potential music publication")
                    potential_music_pubs.append(url)
                    continue
                    
                # Not a music publication, add to other URLs
                log_message(f"  → Adding to general URLs")
                other_urls.append(url)

            # Process music publications first
            for url in potential_music_pubs:
                log_message(f"Checking music publication: {url}")
                publisher, confidence, pub_date = self.page_checker.check_music_publication_page(url, artist)
                if publisher:
                    publishers_score[publisher]['score'] = max(publishers_score[publisher]['score'], confidence)
                    publishers_score[publisher]['occurrences'] += 1
                    publishers_score[publisher]['date'] = pub_date
                    publishers_score[publisher]['url'] = url
                    publishers_score[publisher]['source'] = "Music Publication"

            # Then process other URLs
            for url in other_urls:
                log_message(f"Checking general URL: {url}")
                
                # Check for Spotify for Songwriters page
                if "artists.spotify.com/songwriter" in url:
                    log_message(f"Found Spotify Songwriter's page: {url}")
                    publisher, confidence, pub_date = self.page_checker.check_spotify_artist_page(url)
                    if publisher:
                        confidence_score = 0.75 if publisher in self.publisher_data.major_publishers else 1.0
                        publishers_score[publisher]['score'] = max(publishers_score[publisher]['score'], confidence_score)
                        publishers_score[publisher]['occurrences'] += 1
                        publishers_score[publisher]['date'] = pub_date or "Not found"
                        publishers_score[publisher]['url'] = url
                        publishers_score[publisher]['source'] = "Spotify"
                else:
                    # Check general pages
                    publisher, confidence, pub_date = self.page_checker.check_general_page(url, artist)
                    if publisher:
                        publishers_score[publisher]['score'] = max(publishers_score[publisher]['score'], confidence)
                        publishers_score[publisher]['occurrences'] += 1
                        publishers_score[publisher]['date'] = pub_date
                        publishers_score[publisher]['url'] = url
                        publishers_score[publisher]['source'] = "General page"

            # For multiple pages, we'd need to navigate to next page
            # For now, just process the first page
            break

        # Filter and rank results
        log_message("Analyzing results...")
        valid_publishers = []
        
        for publisher, data in publishers_score.items():
            if data['score'] >= min_confidence:
                log_message(f"Publisher: {publisher}, Score: {data['score']:.2f}, Occurrences: {data['occurrences']}")
                valid_publishers.append({
                    'publisher': publisher,
                    'confidence': data['score'],
                    'occurrences': data['occurrences'],
                    'date': data['date'],
                    'url': data['url'],
                    'source': data.get('source', 'Unknown')
                })
        
        # Sort by confidence score
        valid_publishers.sort(key=lambda x: x['confidence'], reverse=True)
        
        log_message(f"Found {len(valid_publishers)} publishers above confidence threshold")
        return valid_publishers

    def _correct_artist_name(self, name):
        """Correct common misspellings or variations in artist names"""
        # Add common corrections here
        corrections = {
            # Add any known corrections
        }
        return corrections.get(name.lower(), name)

def main():
    """Main function to run the publisher search"""
    
    # Setup logging
    log_file = setup_logging()
    print(f"🎯 Publisher Finder v2.0 - Now with working CAPTCHA-free browser!")
    print(f"📝 Logging to: {log_file}")
    
    # 🎯 EASY HEADLESS CONTROL - Change this to True to run invisibly!
    HEADLESS_MODE = False  # Set to True for headless (invisible) browser
    
    if HEADLESS_MODE:
        print("🔇 Running in HEADLESS mode (browser invisible)")
    else:
        print("👁️  Running in VISIBLE mode (you can see the browser)")
    
    # Initialize search with headless setting
    search = PublisherSearch(headless=HEADLESS_MODE)
    
    # Test with a known artist (or allow user input)
    import sys
    if len(sys.argv) > 1:
        test_artist = sys.argv[1]
    else:
        test_artist = "Taylor Swift"  # Default test artist
    
    print(f"\n🔍 Testing with: {test_artist}")
    
    try:
        results = search.search_for_artist(test_artist)
        
        if results:
            print(f"\n✅ Found {len(results)} publisher(s) for {test_artist}:")
            for i, result in enumerate(results, 1):
                print(f"\n{i}. {result['publisher']}")
                print(f"   Confidence: {result['confidence']:.2f}")
                print(f"   Source: {result['source']}")
                print(f"   URL: {result['url']}")
                if result['date']:
                    print(f"   Date: {result['date']}")
        else:
            print(f"\n❌ No publishers found for {test_artist}")
            
    except Exception as e:
        print(f"\n❌ Error during search: {e}")
        log_message(f"Error in main: {e}")
        print(f"Check {log_file} for detailed logs")

if __name__ == "__main__":
    main() 