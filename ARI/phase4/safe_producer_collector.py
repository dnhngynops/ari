#!/usr/bin/env python3
"""
Safe Producer Collector - Enhanced URL Collection and Discovery System
=====================================================================

Now includes advanced discovery capabilities:
- Enhanced publisher name extraction with better patterns
- Known roster pages tracking and pattern recognition  
- Publication authority scoring and categorization
- Self-learning knowledge base that grows over time
"""

import sqlite3
import json
import time
import random
import logging
import re
from datetime import datetime
from typing import Dict, List, Optional, Set
from urllib.parse import urlparse
import sys
import os

# Add current directory to path for enhanced discovery system
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from selenium.webdriver.chrome.options import Options
import undetected_chromedriver as uc

# Web scraping imports
from bs4 import BeautifulSoup

# Import enhanced discovery system
from enhance_discovery_system import EnhancedDiscoverySystem

class SafeProducerCollector:
    """Enhanced producer URL collector with advanced discovery capabilities"""

    def __init__(self, db_path: str = None):
        if db_path is None:
            # Use memory reference to point to the correct database location
            self.db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"  # [[memory:3237126]]
        else:
            self.db_path = db_path
        
        self.setup_logging()
        self.setup_database()
        self.load_publication_domains()
        
        # Initialize enhanced discovery system
        self.discovery_system = EnhancedDiscoverySystem(self.db_path)
        self.logger.info("🚀 Enhanced Discovery System initialized")
        
    def setup_logging(self):
        """Setup comprehensive logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/safe_producer_collection.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def setup_database(self):
        """Setup database tables and verify schema - Enhanced Version"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Core Phase 4 tables
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS producer_urls (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_name TEXT NOT NULL,
                    producer_id INTEGER,
                    url TEXT NOT NULL,
                    url_category TEXT NOT NULL,
                    title TEXT,
                    snippet TEXT,
                    capture_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    search_query TEXT,
                    active BOOLEAN DEFAULT TRUE,
                    processed BOOLEAN DEFAULT FALSE,
                    confidence_score REAL DEFAULT 0.0,
                    verified BOOLEAN DEFAULT FALSE,
                    metadata TEXT
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS producer_raw_content (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_name TEXT NOT NULL,
                    url TEXT NOT NULL,
                    source_type TEXT NOT NULL,
                    raw_html TEXT,
                    cleaned_text TEXT,
                    page_title TEXT,
                    meta_description TEXT,
                    page_meta TEXT,
                    content_length INTEGER DEFAULT 0,
                    processing_status TEXT DEFAULT 'pending',
                    capture_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS producer_extracted_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_name TEXT NOT NULL,
                    url TEXT NOT NULL,
                    real_name TEXT,
                    aliases TEXT,
                    publisher TEXT,
                    birth_date TEXT,
                    birth_location TEXT,
                    genres TEXT,
                    associated_acts TEXT,
                    years_active TEXT,
                    labels TEXT,
                    confidence_score REAL DEFAULT 0.0,
                    extraction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    verified BOOLEAN DEFAULT FALSE
                )
            """)
            
            # Create indexes for performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_urls_name ON producer_urls(producer_name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_urls_category ON producer_urls(url_category)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_raw_content_name ON producer_raw_content(producer_name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_extracted_data_name ON producer_extracted_data(producer_name)")
            
            conn.commit()
            self.logger.info("✅ Enhanced database schema verified/created")
        
    def verify_database(self):
        """Verify main database exists and has our Phase 4 tables"""
        if not os.path.exists(self.db_path):
            raise FileNotFoundError(f"Main database not found at {self.db_path}")
            
        # Verify Phase 4 tables exist
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            required_tables = [
                'producer_urls', 
                'producer_raw_content', 
                'producer_extracted_data',
                'producer_profiles_enhanced'
            ]
            
            for table in required_tables:
                cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
                if not cursor.fetchone():
                    raise Exception(f"Required table {table} not found in database")
                    
        self.logger.info(f"✅ Database verified at {self.db_path}")
    
    def collect_and_extract_producer_data(self, producer_name: str) -> Dict:
        """
        SAFE collection and extraction for a single producer
        Stores everything directly in main database with transaction safety
        """
        start_time = time.time()
        session_data = {
            'producer_name': producer_name,
            'urls_collected': 0,
            'urls_processed': 0,
            'text_chunks_stored': 0,
            'data_points_extracted': 0,
            'ai_summaries_found': 0,
            'errors': []
        }
        
        # Initialize AI summary storage
        self._session_ai_summaries = []
        
        self.logger.info(f"🚀 Starting SAFE collection for: {producer_name}")
        
        try:
            # Step 1: Collect URLs using Google search
            urls_collected = self._collect_urls_safe(producer_name)
            session_data['urls_collected'] = len(urls_collected)
            
            # Step 2: Process each URL and extract text
            for url_data in urls_collected:
                try:
                    text_data = self._extract_text_from_url(url_data['url'])
                    if text_data:
                        # Store everything in one transaction
                        self._store_url_and_text_safe(producer_name, url_data, text_data)
                        session_data['urls_processed'] += 1
                        session_data['text_chunks_stored'] += 1
                        
                except Exception as e:
                    error_msg = f"Error processing {url_data['url']}: {e}"
                    session_data['errors'].append(error_msg)
                    self.logger.warning(error_msg)
        
        except Exception as e:
            error_msg = f"Collection error for {producer_name}: {e}"
            session_data['errors'].append(error_msg)
            self.logger.error(error_msg)
        
        # Store session summary
        session_data['duration'] = time.time() - start_time
        session_data['ai_summaries_found'] = len(self._session_ai_summaries)
        
        # Store AI summaries in database
        self._store_ai_summaries(producer_name)
        
        self._store_session_summary(session_data)
        
        self.logger.info(f"✅ SAFE collection complete for {producer_name}")
        self.logger.info(f"   URLs: {session_data['urls_collected']}, Processed: {session_data['urls_processed']}, AI Summaries: {session_data['ai_summaries_found']}")
        
        return session_data
    
    def collect_urls_only(self, producer_name: str) -> Dict:
        """
        FAST URL-only collection for a single producer
        Collects URLs but skips text extraction for fast batch processing
        """
        start_time = time.time()
        session_data = {
            'producer_name': producer_name,
            'urls_collected': 0,
            'urls_stored': 0,
            'ai_summaries_found': 0,
            'errors': []
        }
        
        # Initialize AI summary storage
        self._session_ai_summaries = []
        
        self.logger.info(f"⚡ Starting FAST URL-only collection for: {producer_name}")
        
        try:
            # Step 1: Collect URLs using Google search (same as before)
            urls_collected = self._collect_urls_safe(producer_name)
            session_data['urls_collected'] = len(urls_collected)
            
            # Step 2: Store URLs directly to database (skip text extraction)
            for url_data in urls_collected:
                try:
                    self._store_url_only(producer_name, url_data)
                    session_data['urls_stored'] += 1
                        
                except Exception as e:
                    error_msg = f"Error storing URL {url_data['url']}: {e}"
                    session_data['errors'].append(error_msg)
                    self.logger.warning(error_msg)
        
        except Exception as e:
            error_msg = f"URL collection error for {producer_name}: {e}"
            session_data['errors'].append(error_msg)
            self.logger.error(error_msg)
        
        # Store session summary
        session_data['duration'] = time.time() - start_time
        session_data['ai_summaries_found'] = len(self._session_ai_summaries)
        
        # Store AI summaries in database
        self._store_ai_summaries(producer_name)
        
        self.logger.info(f"✅ FAST URL collection complete for {producer_name}")
        self.logger.info(f"   URLs collected: {session_data['urls_collected']}, URLs stored: {session_data['urls_stored']}, AI Summaries: {session_data['ai_summaries_found']}")
        
        return session_data
    
    def setup_url_patterns(self):
        """Setup comprehensive URL classification patterns"""
        # Artist domain patterns for personal website detection
        self.artist_domain_patterns = [
            r'metroboomin\.com',
            r'zaytoven\.com', 
            r'mikewillmadeit\.com',
            r'mustard\.com',
            r'teddywaltonproducer\.com'
        ]
        
        # ENHANCED: Domains/patterns to EXCLUDE (clearly unhelpful)
        self.excluded_url_patterns = [
            # Medical/Health
            r'justdial\.com.*doctor',
            r'practo\.com',
            r'.*medical.*center',
            r'.*hospital.*',
            r'.*clinic.*',
            
            # Generic Business Directories  
            r'dnb\.com/business-directory',
            r'dnb\.com/contact-directory.*cashier',
            r'dnb\.com/contact-directory.*accountant',
            r'glassdoor\.com/.*layoff',
            r'yelp\.com/biz/.*restaurant',
            r'yellowpages\.com',
            
            # Wrong Entertainment (TV Shows, deceased actors)
            r'imdb\.com/title/tt\d+',  # TV shows/movies instead of person pages
            r'imdb\.com/name/nm\d+.*\(19\d\d-', # Deceased people from early era
            
            # Sports/Non-Music Radio
            r'.*sports.*radio',
            r'tsn.*sports',
            r'espn\.com',
            r'nfl\.com',
            r'nba\.com',
            
            # Generic Reddit discussions (keep specific producer mentions)
            r'reddit\.com/r/musicindustry/.*how.*to.*get.*publishing',
            r'reddit\.com/r/musicbusiness/.*should.*take.*deal',
            
            # Clearly wrong professions in LinkedIn titles
            r'linkedin\.com/in/.*accountant',
            r'linkedin\.com/in/.*lawyer', 
            r'linkedin\.com/in/.*doctor',
            r'linkedin\.com/in/.*cashier',
            
            # Generic job postings
            r'linkedin\.com/jobs/view/.*producer.*at.*(?!music|record|sound)',
            
            # Unrelated news/business
            r'247sports\.com',
            r'bloomberg\.com/.*(?!music|entertainment)',
            r'reuters\.com/.*(?!entertainment|music)',
        ]
        
        # High-value domains to PRIORITIZE
        self.high_priority_domains = [
            'en.wikipedia.org',
            'genius.com', 
            'credits.muso.ai',
            'www.ascap.com',
            'www.bmi.com',
            'soundbetter.com',
            'concord.com',
            'www.musicbusinessworldwide.com',
            'variety.com/music',
            'www.billboard.com',
            'musicrow.com',
        ]
        
        # URL classification patterns (mapped to database categories)
        self.url_patterns = {
            'social_media': {
                'instagram': [
                    r'instagram\.com/[^/\?]+',                # Basic profiles: instagram.com/username  
                    r'instagram\.com/p/',                     # Post URLs: /p/...
                    r'instagram\.com/reel/',                  # Reel URLs: /reel/... 
                    r'instagram\.com/[^/\?]+/reels',          # Profile reels: /username/reels
                ],
                'twitter': [
                    r'twitter\.com/[^/\?]+',              # Twitter profiles
                    r'x\.com/[^/\?]+',                    # X.com profiles
                ],
                'youtube': [
                    r'youtube\.com/watch',                    # Video URLs: /watch?v=...
                    r'youtube\.com/channel/',                 # Channel URLs
                    r'youtube\.com/c/',                       # Custom channel URLs  
                    r'youtube\.com/@',                        # Handle-based channels
                    r'youtube\.com/playlist',                 # Playlists
                    r'youtube\.com/user/',                    # Legacy user channels
                ],
                'tiktok': [
                    r'tiktok\.com/@[^/\?]+',              # TikTok profiles
                    r'tiktok\.com/[^/\?]+/video/[^/\?]+', # Individual videos
                ],
                'facebook': [
                    r'facebook\.com/[^/\?]+',                 # Facebook pages/profiles  
                    r'facebook\.com/pages/',                  # Facebook pages format
                ]
            },
            'credit_source': {
                'genius': [r'genius\.com/artists/([^/]+)', r'genius\.com/([^/]+)'],
                'discogs': [r'discogs\.com/artist/([^/]+)'],
                'allmusic': [r'allmusic\.com/artist/([^/]+)'],
                'musicbrainz': [r'musicbrainz\.org/artist/([^/]+)']
            },
            'official_website': {
                'producer_site': self.artist_domain_patterns
            },
            'publication': {
                'articles': [], # Handled by publication analysis
            },
            'other': {
                'marketplace': [r'soundbetter\.com', r'www\.soundbetter\.com'],
                'service_platform': []
            },
            'dsp_platform': {
                'spotify_artist': [r'open\.spotify\.com/artist/([^/]+)'],
                'spotify_playlist': [r'open\.spotify\.com/playlist/([^/]+)'],
                'apple_music': [r'music\.apple\.com/.*'],
                'soundcloud': [r'soundcloud\.com/([^/]+)']
            },
            'wikipedia': {
                'main': [r'en\.wikipedia\.org/wiki/([^/]+)'],
                'discography': [r'en\.wikipedia\.org/wiki/.*discography']
            },
            'roster_pages': {
                'publishing_roster': [], # Handled by roster analysis
                'management_roster': [], # Handled by roster analysis
                'label_roster': [] # Handled by roster analysis
            }
        }

    def load_publication_domains(self):
        """Load known music publication domains from database and add discovery capability"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Load existing discovered publications
                cursor.execute("""
                    SELECT domain, confidence_score, times_seen 
                    FROM discovered_publications 
                    WHERE confidence_score >= 0.5
                    ORDER BY times_seen DESC
                """)
                
                publications = cursor.fetchall()
                self.known_publication_domains = [pub[0] for pub in publications]
                
                # Store publication metadata for confidence scoring
                self.publication_metadata = {
                    pub[0]: {'confidence': pub[1], 'times_seen': pub[2]} 
                    for pub in publications
                }
                
                self.logger.info(f"✅ Loaded {len(self.known_publication_domains)} discovered publications from database")
                
        except Exception as e:
            self.logger.warning(f"Could not load publications from database: {e}")
            # Fallback to basic list
            self.known_publication_domains = [
                'pitchfork.com', 'rollingstone.com', 'billboard.com', 'variety.com'
            ]
        
        # Publisher/roster domains for roster page detection (from database)
        self._load_publisher_domains()
        
    def _load_publisher_domains(self):
        """Load publisher domains from database for roster detection"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Load publisher websites for roster detection
                cursor.execute("SELECT DISTINCT website FROM publishers WHERE website IS NOT NULL")
                websites = cursor.fetchall()
                
                self.roster_domains = []
                for website in websites:
                    if website[0]:
                        # Extract domain from full website URL
                        domain = website[0].replace('http://', '').replace('https://', '').replace('www.', '')
                        if '/' in domain:
                            domain = domain.split('/')[0]
                        self.roster_domains.append(domain)
                        
                self.logger.info(f"✅ Loaded {len(self.roster_domains)} publisher domains for roster detection")
                
        except Exception as e:
            self.logger.warning(f"Could not load publisher domains: {e}")
            # Fallback roster domains
            self.roster_domains = [
                'umusicpub.com', 'sonymusic.com', 'warnerchappell.com',
                'bmg.com', 'kobaltmusic.com'
            ]
        
    def load_publishers(self):
        """Load known publisher information from database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Load publishers by type
                cursor.execute("""
                    SELECT name, publisher_type, website, parent_company
                    FROM publishers 
                    ORDER BY publisher_type, name
                """)
                
                publishers = cursor.fetchall()
                self.known_publishers = {'major': [], 'indie': [], 'other': []}
                
                for name, pub_type, website, parent in publishers:
                    category = pub_type.lower() if pub_type in ['major', 'indie'] else 'other'
                    self.known_publishers[category].append({
                        'name': name,
                        'website': website,
                        'parent': parent
                    })
                
                total_publishers = sum(len(pubs) for pubs in self.known_publishers.values())
                self.logger.info(f"✅ Loaded {total_publishers} publishers from database")
                
        except Exception as e:
            self.logger.warning(f"Could not load publishers from database: {e}")
            # Fallback publisher data
            self.known_publishers = {
                'major': [{'name': 'Universal Music Publishing'}, {'name': 'Sony Music Publishing'}],
                'indie': [{'name': 'Kobalt'}, {'name': 'BMG'}]
            }

    def _add_discovered_publication(self, domain: str, confidence: float = 0.6, context: str = "", 
                                   title: str = "", snippet: str = ""):
        """Enhanced publication discovery with categorization using discovery system"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Check if domain already exists
                cursor.execute("SELECT id, times_seen FROM discovered_publications WHERE domain = ?", (domain,))
                existing = cursor.fetchone()
                
                if existing:
                    # Update existing record - increment times_seen and update last_seen
                    cursor.execute("""
                        UPDATE discovered_publications 
                        SET times_seen = times_seen + 1, 
                            last_seen = CURRENT_TIMESTAMP,
                            confidence_score = MAX(confidence_score, ?)
                        WHERE domain = ?
                    """, (confidence, domain))
                    self.logger.info(f"📈 Updated publication {domain} (times_seen: {existing[1] + 1})")
                else:
                    # Add new discovery
                    cursor.execute("""
                        INSERT INTO discovered_publications 
                        (domain, confidence_score, source_context, discovery_date, last_seen)
                        VALUES (?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                    """, (domain, confidence, context))
                    
                    # Add to our runtime list
                    self.known_publication_domains.append(domain)
                    self.publication_metadata[domain] = {'confidence': confidence, 'times_seen': 1}
                    
                    self.logger.info(f"🆕 Discovered new publication: {domain} (confidence: {confidence:.2f})")
                    
                    # Enhanced: Add publication categorization if we have content
                    if title or snippet:
                        try:
                            categorization = self.discovery_system.categorize_publication(domain, title, snippet)
                            
                            # Store categorization in publication_categories table
                            cursor.execute("""
                                INSERT OR REPLACE INTO publication_categories
                                (publication_domain, category, subcategory, authority_score, 
                                 specialization, verified)
                                VALUES (?, ?, ?, ?, ?, ?)
                            """, (
                                domain, 
                                categorization['category'],
                                None,  # subcategory
                                categorization['authority_score'],
                                categorization['specialization'],
                                categorization['verified']
                            ))
                            
                            self.logger.info(f"📊 Categorized {domain}: {categorization['specialization']} {categorization['category']} "
                                          f"(authority: {categorization['authority_score']:.2f})")
                                          
                        except Exception as e:
                            self.logger.warning(f"Could not categorize publication {domain}: {e}")
                
        except Exception as e:
            self.logger.error(f"Error adding discovered publication {domain}: {e}")

    def _add_discovered_publisher(self, name: str, website: str = "", context: str = ""):
        """Add newly discovered publisher to database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Check if publisher already exists
                cursor.execute("SELECT id FROM publishers WHERE name = ? OR normalized_name = ?", 
                             (name, name.lower().strip()))
                existing = cursor.fetchone()
                
                if not existing:
                    # Add new publisher
                    cursor.execute("""
                        INSERT INTO publishers 
                        (name, normalized_name, website, description, publisher_type)
                        VALUES (?, ?, ?, ?, ?)
                    """, (name, name.lower().strip(), website, f"Auto-discovered: {context}", 'unknown'))
                    
                    self.logger.info(f"🆕 Discovered new publisher: {name}")
                    
                    # Add to runtime data
                    if website:
                        domain = website.replace('http://', '').replace('https://', '').replace('www.', '')
                        if '/' in domain:
                            domain = domain.split('/')[0]
                        self.roster_domains.append(domain)
                
        except Exception as e:
            self.logger.error(f"Error adding discovered publisher {name}: {e}")
    
    def _collect_urls_safe(self, producer_name: str) -> List[Dict]:
        """Collect URLs using safe search patterns"""
        # Using the proven Google queries from original Phase 4 development
        search_queries = [
            f"{producer_name} producer",
            f"{producer_name} producer publisher", 
            f"{producer_name} music producer publisher",
            f"{producer_name} producer publishing deal",
            f"{producer_name} producer manager"
        ]
        
        collected_urls = []
        
        try:
            with EnhancedBrowserWithProfile() as browser:
                for query in search_queries:
                    self.logger.info(f"🔍 Searching: {query}")
                    
                    try:
                        # Use the proven Google search method
                        success = browser.navigate_to_google(query)
                        if not success:
                            self.logger.warning(f"Failed to navigate to Google for query: {query}")
                            continue
                        
                        time.sleep(2)  # Let search results load
                        
                        # FIRST: Extract Google AI Summary (if present)
                        ai_summary = self._extract_google_ai_summary(browser, producer_name, query)
                        if ai_summary:
                            # Store AI summary in session data for later database storage
                            if not hasattr(self, '_session_ai_summaries'):
                                self._session_ai_summaries = []
                            self._session_ai_summaries.append(ai_summary)
                        
                        # SECOND: Use the proven search results extraction method
                        search_results = browser.get_search_results()
                        
                        for result in search_results:  # Process all results
                            try:
                                url = result.get('url', '')
                                title = result.get('title', '')
                                snippet = result.get('snippet', '')
                                
                                if url and url.startswith("http") and not url.startswith("https://translate.google"):
                                    
                                    # Comprehensive URL classification
                                    classification = self._classify_url_comprehensive(url, title, snippet)
                                    category = classification['category']
                                    
                                    # SKIP excluded URLs (unhelpful ones)
                                    if category == 'excluded':
                                        self.logger.debug(f"🚫 Skipping excluded URL: {url[:100]}...")
                                        continue
                                    
                                    collected_urls.append({
                                        'url': url,
                                        'title': title,
                                        'snippet': snippet,
                                        'category': category,
                                        'search_query': query,
                                        'confidence': self._calculate_url_confidence(url, title, snippet)
                                    })
                                    
                            except Exception as e:
                                self.logger.debug(f"Error processing search result: {e}")
                                continue
                        
                        time.sleep(2)  # Respectful delay between queries
                        
                    except Exception as e:
                        self.logger.warning(f"Search error for '{query}': {e}")
                        continue
                        
        except Exception as e:
            self.logger.error(f"Browser error: {e}")
        
        # Remove duplicates
        seen_urls = set()
        unique_urls = []
        for url_data in collected_urls:
            if url_data['url'] not in seen_urls:
                seen_urls.add(url_data['url'])
                unique_urls.append(url_data)
        
        self.logger.info(f"📊 Collected {len(unique_urls)} unique URLs")
        return unique_urls
    
    def _extract_text_from_url(self, url: str) -> Optional[Dict]:
        """Extract comprehensive text from a URL for ML training"""
        try:
            with EnhancedBrowserWithProfile() as browser:
                browser.driver.get(url)
                time.sleep(2)
                
                # Get raw HTML
                raw_html = browser.driver.page_source
                page_title = browser.driver.title or ""
                
                # Parse with BeautifulSoup for clean text extraction
                soup = BeautifulSoup(raw_html, 'html.parser')
                
                # Remove scripts, styles, and other non-content elements
                for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
                    element.decompose()
                
                # Extract different text sections for ML training
                text_data = {
                    'raw_html': raw_html,
                    'page_title': page_title,
                    'full_text': soup.get_text(),
                    'paragraphs': [],
                    'headings': [],
                    'lists': [],
                    'metadata': self._extract_metadata(soup)
                }
                
                # Extract structured text sections
                for p in soup.find_all('p'):
                    if p.get_text().strip():
                        text_data['paragraphs'].append(p.get_text().strip())
                
                for h in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
                    if h.get_text().strip():
                        text_data['headings'].append(h.get_text().strip())
                
                for ul in soup.find_all(['ul', 'ol']):
                    list_items = [li.get_text().strip() for li in ul.find_all('li')]
                    if list_items:
                        text_data['lists'].extend(list_items)
                
                # Clean up full text
                text_data['full_text'] = re.sub(r'\s+', ' ', text_data['full_text']).strip()
                
                return text_data
                
        except Exception as e:
            self.logger.warning(f"Text extraction error for {url}: {e}")
            return None
    
    def _extract_metadata(self, soup: BeautifulSoup) -> Dict:
        """Extract page metadata for ML features"""
        metadata = {}
        
        # Meta tags
        for meta in soup.find_all('meta'):
            name = meta.get('name') or meta.get('property')
            content = meta.get('content')
            if name and content:
                metadata[name] = content
        
        # OpenGraph tags
        for og in soup.find_all('meta', property=re.compile(r'^og:')):
            prop = og.get('property')
            content = og.get('content')
            if prop and content:
                metadata[prop] = content
        
        return metadata
    
    def _store_url_and_text_safe(self, producer_name: str, url_data: Dict, text_data: Dict):
        """
        SAFE storage - everything in one transaction
        No temp databases, no risky merges!
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Start transaction
                conn.execute("BEGIN TRANSACTION")
                
                # 1. Store URL information (fixed to match actual schema)
                cursor.execute("""
                    INSERT OR IGNORE INTO producer_urls 
                    (producer_name, url, url_category, title, snippet, 
                     search_query, capture_date, active, processed)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    producer_name,
                    url_data['url'],
                    url_data['category'],
                    url_data['title'],
                    url_data['snippet'],
                    url_data['search_query'],
                    datetime.now().isoformat(),
                    True,
                    True
                ))
                
                # 2. Store raw content for ML training
                cursor.execute("""
                    INSERT OR IGNORE INTO producer_raw_content
                    (producer_name, url, source_type, raw_html, cleaned_text, 
                     page_title, meta_description, page_meta, content_length, processing_status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    producer_name,
                    url_data['url'],
                    url_data['category'],
                    text_data['raw_html'],
                    text_data['full_text'],
                    text_data['page_title'],
                    text_data['metadata'].get('description', ''),
                    json.dumps(text_data['metadata']),
                    len(text_data['full_text']),
                    'processed'
                ))
                
                # 3. Store structured text sections for ML training
                for i, paragraph in enumerate(text_data['paragraphs']):
                    cursor.execute("""
                        INSERT INTO producer_extracted_data
                        (producer_name, source_url, data_type, extracted_value, 
                         confidence_score, extraction_method, context)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        producer_name,
                        url_data['url'],
                        'text_paragraph',
                        paragraph,
                        0.5,  # Default confidence for raw text
                        'html_parsing',
                        json.dumps({'paragraph_index': i, 'source_section': 'paragraphs'})
                    ))
                
                # Commit transaction - all or nothing!
                conn.execute("COMMIT")
                
        except Exception as e:
            self.logger.error(f"Storage error: {e}")
            # Rollback on any error
            try:
                conn.execute("ROLLBACK")
            except:
                pass
            raise e
    
    def _store_url_only(self, producer_name: str, url_data: Dict):
        """Store URL with metadata directly to database (no text extraction)"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get or create producer_id
                cursor.execute("SELECT id FROM producers WHERE name = ?", (producer_name,))
                producer_row = cursor.fetchone()
                producer_id = producer_row[0] if producer_row else None
                
                if not producer_id:
                    cursor.execute("INSERT OR IGNORE INTO producers (name, created_at) VALUES (?, ?)",
                                 (producer_name, datetime.now().isoformat()))
                    cursor.execute("SELECT id FROM producers WHERE name = ?", (producer_name,))
                    producer_row = cursor.fetchone()
                    producer_id = producer_row[0] if producer_row else None
                
                # Store URL with metadata
                cursor.execute("""
                    INSERT OR IGNORE INTO producer_urls 
                    (producer_name, producer_id, url, url_category, title, snippet, 
                     search_query, capture_date, active, processed)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    producer_name,
                    producer_id,
                    url_data['url'],
                    url_data['category'],
                    url_data['title'],
                    url_data['snippet'],
                    url_data['search_query'],
                    datetime.now().isoformat(),
                    True,  # active
                    False  # not processed for text extraction yet
                ))
                
        except Exception as e:
            self.logger.error(f"Error storing URL for {producer_name}: {e}")
            raise
    
    def _classify_url_comprehensive(self, url: str, title: str = "", snippet: str = "") -> Dict:
        """Comprehensive URL classification system with roster and publication detection"""
        
        url_lower = url.lower()
        title_lower = title.lower() 
        snippet_lower = snippet.lower()
        
        # FIRST: Check exclusion patterns - reject clearly unhelpful URLs
        full_context = f"{url_lower} {title_lower} {snippet_lower}"
        for exclusion_pattern in self.excluded_url_patterns:
            if re.search(exclusion_pattern, full_context):
                self.logger.debug(f"🚫 Excluding URL due to pattern '{exclusion_pattern}': {url}")
                return {
                    'category': 'excluded',
                    'subcategory': 'unhelpful',
                    'confidence': 1.0,
                    'metadata': {'exclusion_reason': exclusion_pattern}
                }
        
        classification = {
            'category': None,
            'subcategory': None,
            'confidence': 0.0,
            'metadata': {}
        }
        
        # 1. SOCIAL MEDIA DETECTION (highest priority) - Simple string matching
        self.logger.debug(f"🔍 Classifying URL: {url}")
        self.logger.debug(f"🔍 URL lowercase: {url_lower}")
        
        # Skip social media classification for known publication domains
        if any(domain in url_lower for domain in ['hiphopdx.com', 'complexmedia.com', 'complex.com', 'pitchfork.com', 'rollingstone.com']):
            self.logger.debug(f"🚫 Skipping social media check for publication domain: {url}")
        elif 'instagram.com' in url_lower:
            self.logger.debug(f"✅ Matched Instagram: {url}")
            classification['category'] = 'social_media'
            classification['subcategory'] = 'instagram'
            classification['confidence'] = 0.95
            return classification
        elif 'youtube.com' in url_lower:
            self.logger.debug(f"✅ Matched YouTube: {url}")
            classification['category'] = 'social_media'
            classification['subcategory'] = 'youtube'
            classification['confidence'] = 0.95
            return classification
        elif 'tiktok.com' in url_lower:
            self.logger.debug(f"✅ Matched TikTok: {url}")
            classification['category'] = 'social_media'
            classification['subcategory'] = 'tiktok'
            classification['confidence'] = 0.95
            return classification
        elif 'facebook.com' in url_lower:
            self.logger.debug(f"✅ Matched Facebook: {url}")
            classification['category'] = 'social_media'
            classification['subcategory'] = 'facebook'
            classification['confidence'] = 0.95
            return classification
        elif 'twitter.com' in url_lower or 'x.com' in url_lower:
            self.logger.debug(f"✅ Matched Twitter/X: {url}")
            classification['category'] = 'social_media'
            classification['subcategory'] = 'twitter'
            classification['confidence'] = 0.95
            return classification
        
        self.logger.debug(f"❌ No social media match for: {url}")
        
        # 2. ROSTER PAGE DETECTION (after social media)
        if self._is_roster_page(url, title, snippet):
            self.logger.debug(f"✅ Matched roster page: {url}")
            classification['category'] = 'roster_pages'
            classification['subcategory'] = 'company_roster'
            classification['confidence'] = 0.9
            classification['metadata']['roster_type'] = self._detect_roster_type(url, title)
            return classification

        # 3. PUBLICATION DETECTION (enhanced)  
        if self._is_publication_url(url, title, snippet):
            classification['category'] = 'publication'
            classification['subcategory'] = 'article'
            classification['confidence'] = 0.8
            classification['metadata']['publication_domain'] = self._extract_domain(url)
            return classification
        
        # 4. PATTERN-BASED CLASSIFICATION
        for category, subcategories in self.url_patterns.items():
            for subcategory, patterns in subcategories.items():
                for pattern in patterns:
                    if re.search(pattern, url_lower):
                        classification['category'] = category
                        classification['subcategory'] = subcategory
                        classification['confidence'] = 1.0
                        
                        # Extract metadata
                        if subcategory == 'instagram':
                            username_match = re.search(r'instagram\.com/([^/\?]+)', url_lower)
                            if username_match:
                                classification['metadata']['username'] = username_match.group(1)
                        elif subcategory == 'twitter':
                            username_match = re.search(r'(?:twitter|x)\.com/([^/\?]+)', url_lower)
                            if username_match:
                                classification['metadata']['username'] = username_match.group(1)
                        elif subcategory == 'youtube':
                            video_match = re.search(r'watch\?v=([^&]+)', url)
                            if video_match:
                                classification['metadata']['video_id'] = video_match.group(1)
                                
                        return classification
        
        # 5. FALLBACK CLASSIFICATION
        classification['category'] = 'publication'  # Default to publication for unknown URLs
        classification['confidence'] = 0.3
        return classification
    
    def _is_roster_page(self, url: str, title: str, snippet: str) -> bool:
        """Detect if URL is a company roster page and discover new publishers"""
        url_lower = url.lower()
        title_lower = title.lower()
        snippet_lower = snippet.lower()
        
        # Check for roster domains
        roster_indicators = [
            'roster', 'artists', 'talent', 'writers', 'producers',
            'publishing', 'management', 'label'
        ]
        
        # Check known publisher/roster domains
        if any(domain in url_lower for domain in self.roster_domains):
            # Try to extract publisher info for discovery
            self._detect_publisher_from_roster(url, title, snippet)
            return True
            
        # Check URL path and title for roster indicators
        combined_text = f"{url_lower} {title_lower} {snippet_lower}"
        indicator_count = sum(indicator in combined_text for indicator in roster_indicators)
        
        if indicator_count >= 2:
            # This looks like a roster page - try to discover the publisher
            self._detect_publisher_from_roster(url, title, snippet)
            return True
            
        return False
    
    def _detect_roster_type(self, url: str, title: str) -> str:
        """Detect the type of roster page"""
        combined = f"{url.lower()} {title.lower()}"
        
        if any(word in combined for word in ['publishing', 'songwriter', 'writer']):
            return 'publishing_roster'
        elif any(word in combined for word in ['management', 'manager']):
            return 'management_roster'
        elif any(word in combined for word in ['label', 'artist', 'recording']):
            return 'label_roster'
        else:
            return 'company_roster'
    
    def _is_publication_url(self, url: str, title: str, snippet: str) -> bool:
        """Enhanced publication detection with automatic discovery"""
        url_lower = url.lower()
        domain = self._extract_domain(url)
        
        # Known publication domains
        if any(known_domain in url_lower for known_domain in self.known_publication_domains):
            return True
            
        # Publication indicators in domain or content
        publication_indicators = [
            'news', 'magazine', 'blog', 'music', 'hip-hop', 'interview',
            'review', 'article', 'report', 'exclusive', 'media'
        ]
        
        # Check domain for publication indicators
        domain_score = sum(1 for indicator in publication_indicators if indicator in domain)
        
        # Check content for publication indicators
        combined_text = f"{title.lower()} {snippet.lower()}"
        content_score = sum(1 for indicator in publication_indicators if indicator in combined_text)
        
        # Calculate confidence based on indicators
        total_score = domain_score + content_score
        confidence = min(0.9, 0.3 + (total_score * 0.15))
        
        # If we have enough indicators, consider it a publication
        if total_score >= 2 and confidence >= 0.6:
            # Check if this is a new discovery
            if not any(known_domain in url_lower for known_domain in self.known_publication_domains):
                # This is a potential new publication - add it to discoveries
                context = f"Producer search result: {title[:50]}..."
                self._add_discovered_publication(domain, confidence, context, title, snippet)
            
            return True
            
        return False
    
    def _detect_publisher_from_roster(self, url: str, title: str, snippet: str) -> Optional[str]:
        """Enhanced publisher extraction using advanced discovery system"""
        # Use enhanced extraction from discovery system
        result = self.discovery_system.extract_publisher_name_enhanced(url, title, snippet)
        
        if result:
            publisher_name = result['name']
            
            # Add to database using existing method
            context = f"Enhanced roster page detection: {url}"
            self._add_discovered_publisher(publisher_name, url, context)
            
            # Also track this as a known roster page
            self.discovery_system.add_known_roster_page(url, result)
            
            self.logger.info(f"🏢 Enhanced extraction found: {publisher_name} (confidence: {result['confidence']:.2f})")
            return publisher_name
        
        return None
    
    def _extract_domain(self, url: str) -> str:
        """Extract clean domain from URL"""
        try:
            from urllib.parse import urlparse
            domain = urlparse(url).netloc
            return domain.replace('www.', '') if domain.startswith('www.') else domain
        except:
            return url.split('/')[2] if len(url.split('/')) > 2 else url

    def _categorize_url(self, url: str, title: str, snippet: str) -> str:
        """Legacy method - now uses comprehensive classification"""
        classification = self._classify_url_comprehensive(url, title, snippet)
        return classification['category']
    
    def _calculate_url_confidence(self, url: str, title: str, snippet: str) -> float:
        """Calculate confidence score for URL relevance"""
        score = 0.5  # Base score
        
        # High value sources
        if 'wikipedia.org' in url.lower():
            score += 0.4
        elif any(platform in url.lower() for platform in ['spotify.com', 'genius.com']):
            score += 0.3
        elif any(social in url.lower() for social in ['instagram.com', 'twitter.com']):
            score += 0.2
        
        # Title relevance
        if 'producer' in title.lower():
            score += 0.1
        if 'music' in title.lower():
            score += 0.05
        
        return min(score, 1.0)
    
    def _extract_google_ai_summary(self, browser, producer_name: str, query: str) -> Optional[Dict]:
        """Extract Google AI summary box if present"""
        try:
            # Try multiple selectors for Google AI summaries (they change frequently)
            ai_summary_selectors = [
                "div[data-attrid='kc:/music/recording_cluster:overview']",  # Music-specific
                "div.kno-rdesc span",  # Knowledge graph description
                "div.wp-ms div.wp-ms-cont",  # Wikipedia summary
                "div.IZ6rdc",  # General AI overview
                "div.kno-desc",  # Knowledge graph description alternative
                "div.LGOjhe",  # Another AI summary variant
                ".g1pQExb",  # Recent AI summary format
                "div[data-md]"  # General metadata container
            ]
            
            ai_summary_text = None
            summary_source = None
            
            for selector in ai_summary_selectors:
                try:
                    elements = browser.driver.find_elements("css selector", selector)
                    for element in elements:
                        text = element.text.strip()
                        if (text and len(text) > 50 and 
                            any(keyword in text.lower() for keyword in 
                                [producer_name.lower(), 'producer', 'music', 'born', 'real name'])):
                            ai_summary_text = text
                            summary_source = selector
                            break
                    if ai_summary_text:
                        break
                except Exception as e:
                    self.logger.debug(f"AI summary selector {selector} failed: {e}")
                    continue
            
            if ai_summary_text:
                # Calculate quality score based on content
                quality_score = self._calculate_ai_summary_quality(ai_summary_text, producer_name)
                
                return {
                    'producer_name': producer_name,
                    'summary_text': ai_summary_text,
                    'source_query': query,
                    'quality_score': quality_score,
                    'summary_source': summary_source,
                    'capture_date': datetime.now().isoformat()
                }
            
            return None
            
        except Exception as e:
            self.logger.debug(f"Error extracting AI summary: {e}")
            return None
    
    def _calculate_ai_summary_quality(self, summary_text: str, producer_name: str) -> float:
        """Calculate quality score for AI summary"""
        score = 0.5  # Base score
        text_lower = summary_text.lower()
        producer_lower = producer_name.lower()
        
        # High value indicators
        if producer_lower in text_lower:
            score += 0.2
        if any(keyword in text_lower for keyword in ['real name', 'born as', 'birth name']):
            score += 0.3
        if any(keyword in text_lower for keyword in ['producer', 'musician', 'songwriter']):
            score += 0.2
        if any(keyword in text_lower for keyword in ['publisher', 'record label', 'management']):
            score += 0.1
        
        # Length consideration (longer summaries often have more info)
        if len(summary_text) > 200:
            score += 0.1
        elif len(summary_text) > 100:
            score += 0.05
        
        return min(score, 1.0)
    
    def _store_ai_summaries(self, producer_name: str):
        """Store all collected AI summaries in database"""
        if not hasattr(self, '_session_ai_summaries') or not self._session_ai_summaries:
            return
            
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get producer_id
                cursor.execute("SELECT id FROM producers WHERE name = ?", (producer_name,))
                producer_row = cursor.fetchone()
                producer_id = producer_row[0] if producer_row else None
                
                # Store each AI summary
                for ai_summary in self._session_ai_summaries:
                    cursor.execute("""
                        INSERT OR IGNORE INTO producer_ai_summaries
                        (producer_name, producer_id, summary_text, source_query, 
                         quality_score, summary_metadata, capture_date)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        producer_name,
                        producer_id,
                        ai_summary['summary_text'],
                        ai_summary['source_query'],
                        ai_summary['quality_score'],
                        json.dumps({
                            'summary_source': ai_summary['summary_source'],
                            'capture_method': 'google_search_ai_summary'
                        }),
                        ai_summary['capture_date']
                    ))
                
                self.logger.info(f"💾 Stored {len(self._session_ai_summaries)} AI summaries for {producer_name}")
                
        except Exception as e:
            self.logger.error(f"Error storing AI summaries: {e}")
    
    def _store_session_summary(self, session_data: Dict):
        """Store session summary for monitoring"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Note: We'll store this in producer_extracted_data as a session summary
                cursor.execute("""
                    INSERT INTO producer_extracted_data
                    (producer_name, source_url, data_type, extracted_value, 
                     confidence_score, extraction_method, context)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    session_data['producer_name'],
                    'session_summary',
                    'collection_session',
                    json.dumps(session_data),
                    1.0,
                    'collection_summary',
                    json.dumps({
                        'timestamp': datetime.now().isoformat(),
                        'session_type': 'safe_collection'
                    })
                ))
                
        except Exception as e:
            self.logger.warning(f"Error storing session summary: {e}")

# Example usage
if __name__ == "__main__":
    collector = SafeProducerCollector()
    
    # Test with a single producer
    result = collector.collect_and_extract_producer_data("Metro Boomin")
    print(f"Collection result: {result}") 