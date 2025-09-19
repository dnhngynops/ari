"""
Producer URL Collector - Systematic URL collection and storage system

This script performs comprehensive Google searches for producers and systematically
collects and categorizes URLs that contain valuable information about them.

URL Categories:
- Social Media: Instagram, Twitter/X, YouTube
- Credit URLs: Genius, Discogs, AllMusic  
- Publication URLs: Articles, interviews, beat breakdowns
- DSP URLs: Spotify, Apple Music playlists
- Wikipedia: Biographical information, real names, locations
- Google AI Summary: Structured overview from Google's AI

Database Storage:
- Organized by category for easy access from profile pages
- Includes metadata (title, snippet, capture date)
- Searchable and filterable
"""

import sqlite3
import json
import logging
import time
import random
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from urllib.parse import urlparse
import re
from datetime import datetime
from typing import List, Dict, Optional, Set
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from enhanced_browser_with_profile import EnhancedBrowserWithProfile

# Database configuration
DATABASE_PATH = "../data/music_industry_production.db"

class ProducerURLCollector:
    """Comprehensive URL collection and storage system for producers"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.setup_logging()
        self.setup_database()
        self.load_publication_domains()
        self.load_publishers()
        
        # Patterns that might indicate music publications
        self.potential_publication_indicators = [
            r'music',
            r'sound',
            r'beats',
            r'hip.?hop',
            r'rap',
            r'producer',
            r'studio',
            r'recording',
            r'entertainment',
            r'industry',
            r'fader',  # Music mixing term
            r'mix',
            r'track',
            r'audio',
            r'remix',
            r'vinyl',
            r'label',
            r'artist'
        ]
        
        # Enhanced publication detection
        self.strong_publication_indicators = [
            r'magazine', r'news', r'media', r'journal', r'daily', r'weekly',
            r'review', r'blog', r'publication', r'press', r'times', r'post',
            r'wire', r'herald', r'gazette', r'tribune', r'chronicle',
            r'culture', r'creative', r'arts', r'lifestyle'
        ]
        
        # Well-known music publications (should get higher confidence)
        self.recognized_music_publications = [
            'thefader.com', 'www.thefader.com',
            'hypebeast.com', 'www.hypebeast.com',
            'consequence.net', 'www.consequence.net',
            'stereogum.com', 'www.stereogum.com',
            'spin.com', 'www.spin.com',
            'nme.com', 'www.nme.com',
            'musicradar.com', 'www.musicradar.com',
            'sonicbids.com', 'www.sonicbids.com'
        ]
        
        # Domains to exclude from publication detection (generic platforms)
        self.excluded_domains = [
            'youtube.com', 'www.youtube.com', 'vimeo.com', 'www.vimeo.com',
            'linkedin.com', 'www.linkedin.com', 'facebook.com', 'www.facebook.com',
            'instagram.com', 'www.instagram.com', 'twitter.com', 'www.twitter.com',
            'x.com', 'www.x.com', 'tiktok.com', 'www.tiktok.com',
            'soundcloud.com', 'www.soundcloud.com', 'spotify.com', 'open.spotify.com',
            'apple.com', 'music.apple.com', 'bandcamp.com', 'www.bandcamp.com'
        ]
        
        # Patterns that suggest it's an artist's personal site (should be personal_website category)
        self.artist_domain_patterns = [
            r'.*theproducer\.com$',
            r'.*producer\.com$',
            r'.*beats\.com$',
            r'.*music\.com$',
            r'.*audio\.com$',
            r'.*sound\.com$'
        ]
        
        # Enhanced content indicators for publications
        self.publication_content_indicators = [
            'interview', 'exclusive', 'review', 'feature', 'article',
            'news', 'breaking', 'report', 'coverage', 'analysis',
            'premiere', 'announces', 'releases', 'discusses', 'talks',
            'creates', 'explores', 'shares', 'reveals', 'debuts',
            'spotlight', 'profile', 'behind', 'inside', 'deep dive',
            'breakdown', 'guide', 'tutorial', 'tips', 'secrets'
        ]
        
        # Management/business indicators (often irrelevant)
        self.business_indicators = [
            'management', 'agency', 'booking', 'talent', 'represents',
            'clients', 'roster', 'services', 'contact us', 'about us'
        ]
        
        # URL classification patterns
        self.url_patterns = {
            'social_media': {
                'instagram': [
                    r'instagram\.com/([^/]+)/?$',
                    r'instagram\.com/([^/]+)/?\?'
                ],
                'twitter': [
                    r'twitter\.com/([^/]+)/?$',
                    r'x\.com/([^/]+)/?$'
                ],
                'youtube': [
                    r'youtube\.com/channel/([^/]+)',
                    r'youtube\.com/c/([^/]+)',
                    r'youtube\.com/@([^/]+)'
                ]
            },
            'credit_urls': {
                'genius': [r'genius\.com/artists/([^/]+)', r'genius\.com/([^/]+)'],
                'discogs': [r'discogs\.com/artist/([^/]+)'],
                'allmusic': [r'allmusic\.com/artist/([^/]+)']
            },
            'personal_website': {
                'producer_site': self.artist_domain_patterns
            },
            'publication_urls': {
                'articles': [], # No longer needed, enhanced detection handles this
                'youtube_videos': [
                    r'youtube\.com/watch\?v=([^&]+)'
                ]
            },
            'dsp_urls': {
                'spotify_artist': [r'open\.spotify\.com/artist/([^/]+)'],
                'spotify_songwriter': [r'open\.spotify\.com/.*songwriter'],
                'apple_music': [r'music\.apple\.com/.*playlist.*producer']
            },
            'wikipedia': {
                'main': [r'en\.wikipedia\.org/wiki/([^/]+)'],
                'discography': [r'en\.wikipedia\.org/wiki/.*discography']
            },
            'roster_pages': {
                'publishing_roster': [], # Pattern matching handled in analyze_roster_page
                'management_roster': [], # Pattern matching handled in analyze_roster_page  
                'label_roster': [] # Pattern matching handled in analyze_roster_page
            }
        }
        
        # Search queries optimized for URL discovery
        self.search_queries = [
            "{producer_name} producer",
            "{producer_name} producer publisher", 
            "{producer_name} music producer publisher",
            "{producer_name} producer publishing deal",
            "{producer_name} producer manager"
        ]
        
    def load_publication_domains(self):
        """Load known music publication domains from JSON file"""
        try:
            with open('data/music_publication_domains.json', 'r') as f:
                data = json.load(f)
                
                # Handle both old array format and new categorized format
                if isinstance(data, list):
                    # Old format - just a list of domains
                    self.known_publication_domains = data
                    self.publication_categories = {"established": data, "new_additions": []}
                else:
                    # New format - categorized object
                    self.publication_categories = data
                    # Combine all categories for backward compatibility
                    self.known_publication_domains = data.get("established", []) + data.get("new_additions", [])
                
                self.logger.info(f"✅ Loaded {len(self.known_publication_domains)} known publication domains")
                if hasattr(self, 'publication_categories') and self.publication_categories.get("new_additions"):
                    self.logger.info(f"📋 Including {len(self.publication_categories['new_additions'])} new additions to verify")
        except FileNotFoundError:
            self.known_publication_domains = []
            self.publication_categories = {"established": [], "new_additions": []}
            self.logger.warning("⚠️ No existing publication domains file found")
    
    def save_publication_domains(self):
        """Save updated publication domains to JSON file"""
        os.makedirs('data', exist_ok=True)
        
        # Ensure we have the categorized structure
        if hasattr(self, 'publication_categories'):
            # Remove duplicates and sort within each category
            save_data = {
                "established": sorted(list(set(self.publication_categories.get("established", [])))),
                "new_additions": sorted(list(set(self.publication_categories.get("new_additions", []))))
            }
        else:
            # Fallback for backward compatibility
            save_data = {
                "established": sorted(list(set(self.known_publication_domains))),
                "new_additions": []
            }
        
        with open('data/music_publication_domains.json', 'w') as f:
            json.dump(save_data, f, indent=2)
        
        total_count = len(save_data["established"]) + len(save_data["new_additions"])
        self.logger.info(f"💾 Saved {total_count} publication domains ({len(save_data['established'])} established, {len(save_data['new_additions'])} new additions)")
    
    def load_publishers(self):
        """Load known publishers from JSON file"""
        try:
            with open('data/publishers.json', 'r') as f:
                publishers_data = json.load(f)
                
            # Create comprehensive lists for roster detection
            self.known_publishers = publishers_data
            self.all_publisher_names = []
            self.major_publisher_domains = []
            self.indie_publisher_domains = []
            
            # Extract all publisher name variations for matching
            for category in ['major', 'indie']:
                if category in publishers_data:
                    for publisher, name_variations in publishers_data[category].items():
                        self.all_publisher_names.extend(name_variations)
                        
                        # Extract domain-friendly versions for domain matching
                        for name in name_variations:
                            domain_name = name.lower().replace(' ', '').replace('music', '').replace('publishing', '').replace('group', '')
                            if category == 'major':
                                self.major_publisher_domains.append(domain_name)
                            else:
                                self.indie_publisher_domains.append(domain_name)
            
            self.logger.info(f"✅ Loaded {len(self.all_publisher_names)} publisher name variations from {len(publishers_data.get('major', {})) + len(publishers_data.get('indie', {}))} publishers")
            
        except FileNotFoundError:
            self.logger.warning("⚠️ Publishers.json not found - using basic publisher list")
            self.known_publishers = {"major": {}, "indie": {}}
            self.all_publisher_names = []
            self.major_publisher_domains = ['universal', 'sony', 'warner', 'bmg']
            self.indie_publisher_domains = ['kobalt', 'downtown', 'pulse']
        except Exception as e:
            self.logger.error(f"Error loading publishers: {e}")
            self.known_publishers = {"major": {}, "indie": {}}
            self.all_publisher_names = []
            self.major_publisher_domains = ['universal', 'sony', 'warner', 'bmg']
            self.indie_publisher_domains = ['kobalt', 'downtown', 'pulse']
    
    def save_publishers(self):
        """Save publishers to JSON file"""
        with open('data/publishers.json', 'w') as f:
            json.dump(self.known_publishers, f, indent=2)
    
    def add_discovered_publisher(self, publisher_name: str, publisher_type: str = "indie", confidence: float = 0.5):
        """Add a newly discovered publisher to our database (for future implementation)"""
        # This method will be implemented later when we build the publisher identification logic
        # For now, just log the discovery
        self.logger.info(f"🏢 Publisher candidate discovered: {publisher_name} (type: {publisher_type}, confidence: {confidence:.2f})")
    
    def analyze_potential_publication(self, url: str, title: str = "", snippet: str = "") -> Dict:
        """Enhanced analysis to identify legitimate music publications"""
        domain = urlparse(url).netloc.lower()
        
        analysis = {
            'domain': domain,
            'is_known_publication': False,
            'potential_publication': False,
            'confidence_score': 0.0,
            'indicators': [],
            'excluded_reason': None
        }
        
        # Check if it's a known publication
        if domain in self.known_publication_domains:
            analysis['is_known_publication'] = True
            analysis['confidence_score'] = 1.0
            analysis['indicators'].append('known_domain')
            return analysis
        
        # Check if it's a recognized music publication (high confidence)
        if domain in self.recognized_music_publications:
            analysis['is_known_publication'] = True
            analysis['confidence_score'] = 0.9  # High confidence but not perfect
            analysis['indicators'].append('recognized_music_publication')
            return analysis
        
        # EXCLUDE generic platforms/social media
        if domain in self.excluded_domains:
            analysis['excluded_reason'] = 'generic_platform'
            analysis['confidence_score'] = 0.0
            return analysis
        
        # EXCLUDE artist personal sites (these should be personal_website category)
        for pattern in self.artist_domain_patterns:
            if re.search(pattern, domain):
                analysis['excluded_reason'] = 'artist_personal_site'
                analysis['confidence_score'] = 0.0
                return analysis
        
        # START SCORING FOR PUBLICATIONS
        domain_score = 0.0
        title_score = 0.0
        snippet_score = 0.0
        
        # 1. DOMAIN ANALYSIS
        # Strong publication indicators in domain (high value)
        for indicator in self.strong_publication_indicators:
            if re.search(indicator, domain):
                domain_score += 0.4  # Higher weight for strong indicators
                analysis['indicators'].append(f'strong_domain_{indicator}')
        
        # Basic music/industry indicators in domain (medium value)
        for indicator in self.potential_publication_indicators:
            if re.search(indicator, domain):
                domain_score += 0.15  # Lower weight for basic indicators
                analysis['indicators'].append(f'basic_domain_{indicator}')
        
        # 2. TITLE ANALYSIS
        if title:
            title_lower = title.lower()
            
            # Strong publication content indicators
            for indicator in self.publication_content_indicators:
                if indicator in title_lower:
                    title_score += 0.25
                    analysis['indicators'].append(f'title_content_{indicator}')
                    break  # Only count once per title
            
            # Basic music indicators
            if any(word in title_lower for word in ['producer', 'music', 'beats', 'artist', 'song']):
                title_score += 0.15
                analysis['indicators'].append('title_music_context')
        
        # 3. SNIPPET ANALYSIS  
        if snippet:
            snippet_lower = snippet.lower()
            
            # Strong publication content indicators
            for indicator in self.publication_content_indicators:
                if indicator in snippet_lower:
                    snippet_score += 0.2
                    analysis['indicators'].append(f'snippet_content_{indicator}')
                    break  # Only count once per snippet
            
            # Music industry context
            if any(phrase in snippet_lower for phrase in ['music industry', 'producer', 'artist', 'record label']):
                snippet_score += 0.1
                analysis['indicators'].append('snippet_music_context')
        
        # 4. BUSINESS/MANAGEMENT DETECTION (reduce score)
        combined_text = f"{title} {snippet}".lower()
        for indicator in self.business_indicators:
            if indicator in combined_text:
                domain_score -= 0.3  # Penalize business/management sites
                analysis['indicators'].append(f'business_penalty_{indicator}')
                break
        
        # 5. CALCULATE FINAL SCORE
        total_score = domain_score + title_score + snippet_score
        analysis['confidence_score'] = max(0.0, min(total_score, 1.0))  # Clamp between 0-1
        
        # 6. DETERMINE IF IT'S A POTENTIAL PUBLICATION
        if analysis['confidence_score'] > 0.5:  # Raised threshold
            analysis['potential_publication'] = True
            
        return analysis
    
    def add_discovered_publication(self, domain: str, confidence: float, source_context: str = ""):
        """Add a newly discovered publication domain with enhanced filtering"""
        if domain not in self.known_publication_domains and confidence > 0.5:  # Lowered threshold
            # Add to both the combined list and the new_additions category
            self.known_publication_domains.append(domain)
            
            # Ensure we have the categorized structure
            if not hasattr(self, 'publication_categories'):
                self.publication_categories = {"established": [], "new_additions": []}
            
            # Add to new_additions category
            if domain not in self.publication_categories.get("new_additions", []):
                self.publication_categories.setdefault("new_additions", []).append(domain)
            
            self.save_publication_domains()
            
            # Store in database
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO discovered_publications 
                    (domain, confidence_score, discovery_date, source_context, verified)
                    VALUES (?, ?, ?, ?, ?)
                """, (domain, confidence, datetime.now().isoformat(), source_context, False))
                conn.commit()
                
            self.logger.info(f"🆕 Added new publication domain: {domain} (confidence: {confidence:.2f})")
        elif confidence <= 0.5:
            self.logger.debug(f"⚠️ Publication candidate rejected: {domain} (confidence: {confidence:.2f} <= 0.5)")
        else:
            self.logger.debug(f"📝 Publication already known: {domain}")
    
    def store_company_and_evidence(self, producer_name: str, roster_analysis: Dict, roster_url: str, 
                                  search_query: str = "") -> int:
        """Store company information and evidence when roster page is detected"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Store or update company information
                cursor.execute("""
                    INSERT OR REPLACE INTO music_companies 
                    (company_name, domain, company_type, roster_url, roster_last_checked, metadata)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    roster_analysis.get('company_name', 'Unknown'),
                    roster_analysis['domain'],
                    roster_analysis['roster_type'],
                    roster_url,
                    datetime.now().isoformat(),
                    json.dumps({
                        'indicators': roster_analysis['indicators'],
                        'confidence_score': roster_analysis['confidence_score'],
                        'discovery_context': f"Found during producer search: {producer_name}"
                    })
                ))
                
                # Get the company ID
                cursor.execute("""
                    SELECT id FROM music_companies 
                    WHERE domain = ? AND company_type = ?
                """, (roster_analysis['domain'], roster_analysis['roster_type']))
                
                company_id = cursor.fetchone()[0]
                
                # Store evidence of producer-company relationship
                cursor.execute("""
                    INSERT OR REPLACE INTO producer_company_evidence 
                    (producer_name, company_id, evidence_type, evidence_url, confidence_score, 
                     relationship_type, evidence_context)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    producer_name,
                    company_id,
                    'roster_appearance',
                    roster_url,
                    roster_analysis['confidence_score'],
                    f"{roster_analysis['roster_type']}_relationship",  # published_by, managed_by, etc.
                    json.dumps({
                        'search_query': search_query,
                        'roster_indicators': roster_analysis['indicators'],
                        'company_name': roster_analysis.get('company_name'),
                        'note': 'Roster appearance - temporal validity requires verification'
                    })
                ))
                
                conn.commit()
                self.logger.info(f"🏢 Stored company evidence: {producer_name} → {roster_analysis.get('company_name')} ({roster_analysis['roster_type']})")
                return company_id
                
        except Exception as e:
            self.logger.error(f"Error storing company evidence: {e}")
            return 0
    
    def analyze_roster_page(self, url: str, title: str = "", snippet: str = "") -> Dict:
        """Analyze if a URL is a music business roster page (publishing, management, labels)"""
        domain = urlparse(url).netloc.lower()
        url_lower = url.lower()
        title_lower = title.lower()
        snippet_lower = snippet.lower()
        
        analysis = {
            'domain': domain,
            'is_roster_page': False,
            'roster_type': None,
            'confidence_score': 0.0,
            'indicators': [],
            'company_name': None
        }
        
        # Roster page URL path indicators
        roster_path_indicators = [
            'roster', 'artists', 'writers', 'songwriters', 'composers', 
            'producers', 'talent', 'clients', 'team', 'people', 'staff',
            'our-artists', 'our-writers', 'our-talent', 'signed-artists'
        ]
        
        # Publishing company domains/indicators
        publishing_indicators = [
            'publishing', 'music', 'songs', 'catalogue', 'catalog',
            'sync', 'licensing', 'royalties', 'mechanical', 'performance'
        ]
        
        # Use loaded publishers data instead of hardcoded list
        all_publisher_domains = self.major_publisher_domains + self.indie_publisher_domains
        
        # Management company indicators
        management_indicators = [
            'management', 'mgmt', 'agency', 'booking', 'represents',
            'services', 'entertainment', 'artist-management'
        ]
        
        # Record label indicators
        label_indicators = [
            'records', 'recordings', 'label', 'music', 'entertainment',
            'distributed', 'releases', 'albums', 'singles'
        ]
        
        # Check for roster URL path indicators
        path_score = 0
        for indicator in roster_path_indicators:
            if indicator in url_lower:
                path_score += 0.4  # Increased weight for path indicators
                analysis['indicators'].append(f'path_{indicator}')
        
        # Enhanced content indicators for music industry context
        enhanced_content_indicators = roster_path_indicators + [
            'songwriter', 'producer', 'artist', 'musician', 'performer',
            'client', 'represented', 'signed', 'member', 'profile'
        ]
        
        # Check for roster content in title/snippet
        content_score = 0
        content_text = (title_lower + " " + snippet_lower)
        
        for indicator in enhanced_content_indicators:
            if indicator in content_text:
                content_score += 0.2
                analysis['indicators'].append(f'content_{indicator}')
                break  # Only count once to avoid over-scoring
        
        # Enhanced music company domain detection
        music_company_indicators = [
            'pulse', 'records', 'recordings', 'music', 'publishing', 'entertainment',
            'media', 'group', 'collective', 'agency', 'management'
        ]
        
        domain_music_score = 0
        for indicator in music_company_indicators:
            if indicator in domain:
                domain_music_score += 0.2
                analysis['indicators'].append(f'domain_{indicator}')
        
        # Lower threshold - proceed if we have ANY roster indicators
        if path_score < 0.2 and content_score < 0.2 and domain_music_score < 0.2:
            return analysis
            
        # Determine roster type based on domain and content
        type_score = {'publishing': 0, 'management': 0, 'label': 0}
        
        # Check for known publishers (major and indie)
        for publisher in self.major_publisher_domains:
            if publisher in domain:
                type_score['publishing'] += 0.8
                analysis['indicators'].append(f'major_publisher_{publisher}')
                break
        
        # Check for indie publishers (slightly lower score)
        if type_score['publishing'] < 0.8:  # Only if not already matched major
            for publisher in self.indie_publisher_domains:
                if publisher in domain:
                    type_score['publishing'] += 0.6
                    analysis['indicators'].append(f'indie_publisher_{publisher}')
                    break
        
        # Check for publishing indicators
        for indicator in publishing_indicators:
            if indicator in domain or indicator in content_text:
                type_score['publishing'] += 0.3
                analysis['indicators'].append(f'publishing_{indicator}')
        
        # Check for management indicators
        for indicator in management_indicators:
            if indicator in domain or indicator in content_text:
                type_score['management'] += 0.3
                analysis['indicators'].append(f'management_{indicator}')
        
        # Check for label indicators
        for indicator in label_indicators:
            if indicator in domain or indicator in content_text:
                type_score['label'] += 0.3
                analysis['indicators'].append(f'label_{indicator}')
        
        # Determine final classification
        max_type = max(type_score, key=type_score.get)
        max_score = type_score[max_type]
        
        # Calculate final confidence with enhanced scoring
        final_confidence = min(1.0, (path_score + content_score + max_score + domain_music_score) / 4)
        
        # Lowered threshold for better detection of smaller publishers
        if final_confidence >= 0.25:
            analysis['is_roster_page'] = True
            analysis['roster_type'] = max_type
            analysis['confidence_score'] = final_confidence
            
            # Try to extract company name from domain
            try:
                domain_parts = domain.replace('www.', '').split('.')
                if len(domain_parts) > 1:
                    analysis['company_name'] = domain_parts[0].replace('-', ' ').title()
            except:
                pass
        
        return analysis
    
    def setup_logging(self):
        """Setup comprehensive logging"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = f"logs/producer_url_collector_{timestamp}.log"
        
        os.makedirs("logs", exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"🎯 Producer URL Collector initialized")

    def setup_database(self):
        """Setup database tables with enhanced schema for publisher identification pipeline"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Existing producer_urls table (keep as is)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS producer_urls (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_name TEXT NOT NULL,
                    producer_id INTEGER,
                    url TEXT NOT NULL,
                    url_category TEXT NOT NULL,
                    url_subcategory TEXT,
                    title TEXT,
                    snippet TEXT,
                    capture_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    search_query TEXT,
                    confidence_score REAL DEFAULT 0.0,
                    verified BOOLEAN DEFAULT FALSE,
                    active BOOLEAN DEFAULT TRUE,
                    metadata TEXT
                )
            """)
            
            # New: Music companies table for roster page sources
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS music_companies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    company_name TEXT NOT NULL,
                    domain TEXT NOT NULL,
                    company_type TEXT, -- 'publishing', 'management', 'label'
                    roster_url TEXT,
                    roster_last_updated DATE, -- When roster page was last updated (if detectable)
                    roster_last_checked TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    discovered_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    verified BOOLEAN DEFAULT FALSE,
                    active BOOLEAN DEFAULT TRUE,
                    metadata TEXT, -- JSON with additional company info
                    UNIQUE(domain, company_type)
                )
            """)
            
            # New: Producer-company relationships (evidence table, not definitive claims)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS producer_company_evidence (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_name TEXT NOT NULL,
                    company_id INTEGER,
                    evidence_type TEXT, -- 'roster_appearance', 'news_mention', 'credit_page', etc.
                    evidence_url TEXT,
                    evidence_date DATE, -- When the evidence was created (if detectable)
                    discovered_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    confidence_score REAL, -- How confident we are in this evidence
                    relationship_type TEXT, -- 'published_by', 'managed_by', 'signed_to'
                    evidence_context TEXT, -- Additional context about the evidence
                    verified BOOLEAN DEFAULT FALSE,
                    active BOOLEAN DEFAULT TRUE,
                    FOREIGN KEY (company_id) REFERENCES music_companies(id)
                )
            """)
            
            # Existing tables (keep as is)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS producer_ai_summaries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_name TEXT NOT NULL,
                    producer_id INTEGER,
                    summary_text TEXT NOT NULL,
                    source_query TEXT,
                    quality_score REAL DEFAULT 0.0,
                    capture_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    search_session_id INTEGER,
                    verified BOOLEAN DEFAULT FALSE,
                    active BOOLEAN DEFAULT TRUE
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS url_collection_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_name TEXT NOT NULL,
                    session_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    total_urls_found INTEGER DEFAULT 0,
                    total_queries INTEGER DEFAULT 0,
                    session_duration_seconds REAL DEFAULT 0.0,
                    success_rate REAL DEFAULT 0.0,
                    session_metadata TEXT
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS discovered_publications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    domain TEXT UNIQUE NOT NULL,
                    confidence_score REAL NOT NULL,
                    discovery_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    source_context TEXT,
                    verified BOOLEAN DEFAULT FALSE,
                    times_seen INTEGER DEFAULT 1,
                    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create indexes for performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_urls_name ON producer_urls(producer_name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_urls_category ON producer_urls(url_category)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_ai_summaries_name ON producer_ai_summaries(producer_name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_discovered_publications_domain ON discovered_publications(domain)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_discovered_publications_confidence ON discovered_publications(confidence_score)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_music_companies_domain ON music_companies(domain)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_company_evidence_producer ON producer_company_evidence(producer_name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_company_evidence_company ON producer_company_evidence(company_id)")
            
            conn.commit()
            self.logger.info("✅ Database schema created/updated with enhanced publisher identification support")
    
    def classify_url(self, url: str, title: str = "", snippet: str = "") -> Dict:
        """Classify a URL into our category system with enhanced publication detection"""
        
        url_lower = url.lower()
        classification = {
            'category': None,
            'subcategory': None,
            'confidence': 0.0,
            'metadata': {},
            'publication_analysis': None
        }
        
        # FIRST: Check for roster pages (highest priority)
        roster_analysis = self.analyze_roster_page(url, title, snippet)
        if roster_analysis['is_roster_page']:
            classification['category'] = 'roster_pages'
            classification['subcategory'] = f"{roster_analysis['roster_type']}_roster"
            classification['confidence'] = roster_analysis['confidence_score']
            classification['metadata']['domain'] = roster_analysis['domain']
            classification['metadata']['roster_indicators'] = roster_analysis['indicators']
            classification['metadata']['company_name'] = roster_analysis['company_name']
            classification['metadata']['roster_type'] = roster_analysis['roster_type']
            
            return classification
        
        # SECOND: Check for publication URLs (enhanced detection)
        pub_analysis = self.analyze_potential_publication(url, title, snippet)
        classification['publication_analysis'] = pub_analysis
        
        # Handle excluded domains
        if pub_analysis.get('excluded_reason'):
            if pub_analysis['excluded_reason'] == 'artist_personal_site':
                classification['category'] = 'personal_website'
                classification['subcategory'] = 'producer_site'
                classification['confidence'] = 0.8
            else:  # generic_platform
                classification['category'] = 'unclassified'
                classification['subcategory'] = 'excluded_platform'
                classification['confidence'] = 0.0
            return classification
        
        # If it's a known or potential publication, classify as publication
        if pub_analysis['is_known_publication'] or pub_analysis['potential_publication']:
            classification['category'] = 'publication_urls'
            classification['subcategory'] = 'articles'
            classification['confidence'] = pub_analysis['confidence_score']
            classification['metadata']['domain'] = pub_analysis['domain']
            classification['metadata']['publication_indicators'] = pub_analysis['indicators']
            
            # If it's a new potential publication, add it to our database
            if pub_analysis['potential_publication'] and not pub_analysis['is_known_publication']:
                self.add_discovered_publication(
                    pub_analysis['domain'], 
                    pub_analysis['confidence_score'],
                    f"Producer search: {title[:50]}..."
                )
                
            return classification
        
        # Check other URL patterns (credit_urls, social_media, etc.)
        for category, subcategories in self.url_patterns.items():
            if category == 'publication_urls':  # Already handled above
                continue
                
            for subcategory, patterns in subcategories.items():
                for pattern in patterns:
                    if re.search(pattern, url_lower):
                        classification['category'] = category
                        classification['subcategory'] = subcategory
                        classification['confidence'] = 1.0
                        
                        # Extract specific metadata based on type
                        if subcategory == 'instagram':
                            username_match = re.search(r'instagram\.com/([^/\?]+)', url_lower)
                            if username_match:
                                classification['metadata']['username'] = username_match.group(1)
                        
                        elif subcategory == 'twitter':
                            username_match = re.search(r'(?:twitter|x)\.com/([^/\?]+)', url_lower)
                            if username_match:
                                classification['metadata']['username'] = username_match.group(1)
                        
                        elif subcategory == 'youtube_videos':
                            video_id_match = re.search(r'watch\?v=([^&]+)', url)
                            if video_id_match:
                                classification['metadata']['video_id'] = video_id_match.group(1)
                        
                        return classification
        
        # If no pattern matched, mark as unclassified
        classification['category'] = 'unclassified'
        classification['confidence'] = 0.0
        return classification
    
    def extract_google_ai_summary(self, browser) -> Optional[str]:
        """Extract Google's AI summary from search results"""
        try:
            # Comprehensive list of Google AI overview and knowledge panel selectors
            ai_selectors = [
                # Modern Google AI Overview (2024+)
                'div[data-attrid="wa:/description"]',
                'div.kno-rdesc',
                'div.LrzXr',
                'div.kno-desc',
                'div.Sh8koc',
                
                # Google AI Overview containers
                'div.g-blk',
                'div.kno-desc-wrapper',
                'div.kno-rdesc-wrapper',
                'div.kno-desc span',
                'div.kno-rdesc span',
                
                # Knowledge graph sections
                'div.kno-ecr-pt',
                'div.kno-desc-wrapper span',
                'div.kno-rdesc-wrapper span',
                
                # Alternative AI summary formats
                'div[data-hveid] div.kno-desc',
                'div[data-hveid] div.kno-rdesc',
                'div.ILfuVd',
                'div.hgKElc',
                'div.kno-fv',
                
                # Generic description containers
                'div.kno-desc-wrapper div',
                'div.kno-rdesc-wrapper div',
                'span.kno-desc-wrapper',
                'span.kno-rdesc-wrapper',
                
                # Fallback selectors
                'div[data-attrid*="description"]',
                'div[data-attrid*="kc:/"]',
                'div.g div.kno-desc',
                'div.g div.kno-rdesc'
            ]
            
            for selector in ai_selectors:
                try:
                    elements = browser.driver.find_elements("css selector", selector)
                    if elements:
                        for element in elements:
                            summary_text = element.text.strip()
                            if summary_text and len(summary_text) > 50:  # Minimum meaningful length
                                # Filter out common non-summary content
                                if not self._is_valid_summary(summary_text):
                                    continue
                                    
                                self.logger.info(f"🤖 Found Google AI summary using selector '{selector}': {summary_text[:100]}...")
                                return summary_text
                except Exception as e:
                    continue
            
            # If no AI summary found, try to extract from meta descriptions or rich snippets
            fallback_text = self._extract_fallback_summary(browser)
            if fallback_text:
                return fallback_text
            
            return None
            
        except Exception as e:
            self.logger.warning(f"⚠️ Error extracting AI summary: {e}")
            return None
    
    def _is_valid_summary(self, text: str) -> bool:
        """Check if extracted text is a valid summary"""
        # Filter out common non-summary content
        invalid_patterns = [
            'Images',
            'Videos', 
            'News',
            'Shopping',
            'More',
            'Search tools',
            'About',
            'Settings',
            'Privacy',
            'Terms',
            'Advertising',
            'Business',
            'How Search works'
        ]
        
        text_lower = text.lower()
        for pattern in invalid_patterns:
            if pattern.lower() in text_lower:
                return False
        
        # Must be substantial content
        if len(text) < 50:
            return False
            
        # Should contain some biographical or descriptive indicators
        bio_indicators = ['is', 'was', 'born', 'known', 'american', 'producer', 'musician', 'artist', 'songwriter', 'engineer']
        if any(indicator in text_lower for indicator in bio_indicators):
            return True
            
        return len(text) > 100  # Longer text is more likely to be a summary
    
    def _extract_fallback_summary(self, browser) -> Optional[str]:
        """Extract summary from meta descriptions or rich snippets as fallback"""
        try:
            # Try meta description
            meta_elements = browser.driver.find_elements("css selector", 'meta[name="description"]')
            if meta_elements:
                meta_content = meta_elements[0].get_attribute("content")
                if meta_content and len(meta_content) > 50:
                    self.logger.info(f"🤖 Found fallback summary from meta description: {meta_content[:100]}...")
                    return meta_content
            
            # Try rich snippet content
            rich_snippet_selectors = [
                'div.s div.st',
                'div.VwiC3b',
                'div.hgKElc',
                'div.s span.st'
            ]
            
            for selector in rich_snippet_selectors:
                elements = browser.driver.find_elements("css selector", selector)
                if elements:
                    for element in elements:
                        text = element.text.strip()
                        if text and len(text) > 50 and self._is_valid_summary(text):
                            self.logger.info(f"🤖 Found fallback summary from rich snippet: {text[:100]}...")
                            return text
            
            return None
            
        except Exception as e:
            self.logger.warning(f"⚠️ Error in fallback summary extraction: {e}")
            return None
    
    def _summaries_are_similar(self, summary1: str, summary2: str, threshold: float = 0.8) -> bool:
        """Check if two summaries are similar enough to be considered duplicates"""
        # Simple similarity check based on common words
        words1 = set(summary1.lower().split())
        words2 = set(summary2.lower().split())
        
        if len(words1) == 0 or len(words2) == 0:
            return False
        
        # Calculate Jaccard similarity
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        similarity = intersection / union if union > 0 else 0
        
        return similarity >= threshold
    
    def _rate_summary_quality(self, summary: str) -> float:
        """Rate the quality of an AI summary (0-1 scale)"""
        score = 0.0
        
        # Length scoring (optimal range: 100-500 characters)
        length = len(summary)
        if 100 <= length <= 500:
            score += 0.3
        elif length > 50:
            score += 0.1
        
        # Biographical indicators
        bio_terms = ['born', 'known as', 'is a', 'was a', 'american', 'producer', 'musician', 'engineer', 'songwriter']
        bio_count = sum(1 for term in bio_terms if term in summary.lower())
        score += min(bio_count * 0.1, 0.4)
        
        # Specific details (locations, dates, achievements)
        detail_patterns = [
            r'\b\d{4}\b',  # Years
            r'\b[A-Z][a-z]+ [A-Z][a-z]+\b',  # Proper names
            r'\b(Alabama|Georgia|California|New York|Atlanta|Los Angeles|Nashville)\b',  # Locations
            r'\b(Grammy|Billboard|platinum|gold)\b'  # Achievements
        ]
        
        import re
        detail_count = sum(1 for pattern in detail_patterns if re.search(pattern, summary, re.IGNORECASE))
        score += min(detail_count * 0.1, 0.3)
        
        return min(score, 1.0)
    
    def collect_urls_for_producer(self, producer_name: str) -> Dict:
        """Collect URLs and AI summaries for a specific producer"""
        start_time = time.time()
        
        session_data = {
            'producer_name': producer_name,
            'start_time': start_time,
            'queries_performed': 0,
            'urls_collected': 0,
            'ai_summaries_found': 0,
            'publications_discovered': 0,
            'collected_urls': {},
            'ai_summaries': [],  # Store multiple AI summaries
            'errors': [],
            'seen_urls': set(),  # Track seen URLs for deduplication
            'seen_ai_summaries': set(),  # Track seen AI summaries
            'new_publications': []  # Track newly discovered publications
        }
        
        self.logger.info(f"🚀 Starting URL collection for producer: {producer_name}")
        
        try:
            with EnhancedBrowserWithProfile() as browser:
                # Perform searches using all queries
                for query_template in self.search_queries:
                    query = query_template.format(producer_name=producer_name)
                    self.logger.info(f"🔍 Searching: {query}")
                    
                    try:
                        # Perform Google search
                        success = browser.navigate_to_google(query)
                        if not success:
                            self.logger.error(f"❌ Failed to search for: {query}")
                            session_data['errors'].append(f"Search failed: {query}")
                            continue
                        
                        time.sleep(random.uniform(2, 4))
                        
                        # Extract Google AI summary for this query
                        ai_summary = self.extract_google_ai_summary(browser)
                        if ai_summary:
                            # Check if this summary is similar to any we've already collected
                            is_duplicate = any(
                                self._summaries_are_similar(ai_summary, existing_summary['text'])
                                for existing_summary in session_data['ai_summaries']
                            )
                            
                            if not is_duplicate:
                                quality_score = self._rate_summary_quality(ai_summary)
                                session_data['ai_summaries'].append({
                                    'text': ai_summary,
                                    'quality_score': quality_score,
                                    'source_query': query,
                                    'capture_time': datetime.now().isoformat()
                                })
                                session_data['ai_summaries_found'] += 1
                                self.logger.info(f"✅ Found AI summary (quality: {quality_score:.2f})")
                        
                        # Extract search results
                        search_results = browser.get_search_results()
                        session_data['queries_performed'] += 1
                        
                        for result in search_results:  # Process all returned results
                            try:
                                url = result.get('url', '')
                                title = result.get('title', '')
                                snippet = result.get('snippet', '')
                                
                                if not url or not url.startswith('http') or url in session_data['seen_urls']:
                                    continue
                                
                                session_data['seen_urls'].add(url)
                                
                                # Classify the URL
                                classification = self.classify_url(url, title, snippet)
                                
                                # Track new publications
                                if (classification['category'] == 'publication_urls' and 
                                    classification.get('publication_analysis', {}).get('potential_publication') and
                                    not classification.get('publication_analysis', {}).get('is_known_publication')):
                                    domain = classification['publication_analysis']['domain']
                                    if domain not in [p['domain'] for p in session_data['new_publications']]:
                                        session_data['new_publications'].append({
                                            'domain': domain,
                                            'confidence': classification['publication_analysis']['confidence_score'],
                                            'indicators': classification['publication_analysis']['indicators'],
                                            'source_query': query
                                        })
                                        session_data['publications_discovered'] += 1
                                
                                # Store URL data
                                category = classification['category']
                                if category not in session_data['collected_urls']:
                                    session_data['collected_urls'][category] = []
                                
                                session_data['collected_urls'][category].append({
                                    'url': url,
                                    'title': title,
                                    'snippet': snippet,
                                    'subcategory': classification['subcategory'],
                                    'confidence': classification['confidence'],
                                    'metadata': classification['metadata'],
                                    'source_query': query,
                                    'capture_time': datetime.now().isoformat()
                                })
                                
                                session_data['urls_collected'] += 1
                                
                            except Exception as e:
                                self.logger.warning(f"⚠️ Error processing result: {e}")
                                continue
                        
                        # Random delay between queries
                        time.sleep(random.uniform(3, 6))
                        
                    except Exception as e:
                        session_data['errors'].append(f"Query '{query}': {str(e)}")
                        self.logger.error(f"❌ Error with query '{query}': {e}")
                        continue
                
        except Exception as e:
            session_data['errors'].append(f"Browser error: {str(e)}")
            self.logger.error(f"❌ Browser error: {e}")
        
        # Calculate session metrics
        session_data['duration'] = time.time() - start_time
        session_data['success_rate'] = (
            session_data['urls_collected'] / max(session_data['queries_performed'], 1)
        )
        
        # Sort AI summaries by quality
        session_data['ai_summaries'] = sorted(
            session_data['ai_summaries'],
            key=lambda x: x['quality_score'],
            reverse=True
        )
        
        # Store results in database
        self.store_collection_results(session_data)
        
        self.logger.info(f"🎯 Collection complete for {producer_name}")
        self.logger.info(f"📊 URLs: {session_data['urls_collected']}, AI Summaries: {session_data['ai_summaries_found']}, Publications: {session_data['publications_discovered']}")
        
        return session_data
    
    def store_collection_results(self, session_data: Dict) -> None:
        """Store comprehensive collection results in database"""
        producer_name = session_data['producer_name']
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Store session summary
            cursor.execute("""
                INSERT INTO url_collection_sessions 
                (producer_name, total_urls_found, total_queries, session_duration_seconds, success_rate, session_metadata)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                producer_name,
                session_data['urls_collected'],
                session_data['queries_performed'],
                session_data['duration'],
                session_data['success_rate'],
                json.dumps({
                    'errors': session_data['errors'],
                    'categories_found': list(session_data['collected_urls'].keys()),
                    'ai_summaries_count': session_data['ai_summaries_found'],
                    'unique_urls': len(session_data.get('seen_urls', set())),
                    'publications_discovered': session_data['publications_discovered']
                })
            ))
            
            # Store AI summaries with quality scores
            for summary_data in session_data['ai_summaries']:
                cursor.execute("""
                    INSERT OR IGNORE INTO producer_ai_summaries 
                    (producer_name, summary_text, source_query, quality_score)
                    VALUES (?, ?, ?, ?)
                """, (
                    producer_name,
                    summary_data['text'],
                    summary_data['source_query'],
                    summary_data['quality_score']
                ))
            
            # Store URLs with enhanced metadata
            for category, urls in session_data['collected_urls'].items():
                for url_data in urls:
                    cursor.execute("""
                        INSERT OR IGNORE INTO producer_urls 
                        (producer_name, url, url_category, url_subcategory, title, snippet, search_query, confidence_score, metadata)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        producer_name,
                        url_data['url'],
                        category,
                        url_data['subcategory'],
                        url_data['title'],
                        url_data['snippet'],
                        url_data['source_query'],
                        url_data['confidence'],
                        json.dumps(url_data['metadata'])
                    ))
                    
                    # Store company evidence for roster pages
                    if category == 'roster_pages' and 'metadata' in url_data:
                        metadata = url_data['metadata']
                        roster_analysis = {
                            'domain': metadata.get('domain', ''),
                            'roster_type': metadata.get('roster_type', ''),
                            'confidence_score': url_data['confidence'],
                            'indicators': metadata.get('roster_indicators', []),
                            'company_name': metadata.get('company_name', 'Unknown')
                        }
                        
                        # Store the company and evidence relationship
                        self.store_company_and_evidence(
                            producer_name=producer_name,
                            roster_analysis=roster_analysis,
                            roster_url=url_data['url'],
                            search_query=url_data.get('source_query', '')
                        )
            
            conn.commit()
            
        self.logger.info(f"💾 Stored {session_data['urls_collected']} URLs and {session_data['ai_summaries_found']} AI summaries")
        if session_data['publications_discovered'] > 0:
            self.logger.info(f"🆕 Discovered {session_data['publications_discovered']} new publications")
    
    def _get_quality_indicators(self, text: str) -> List[str]:
        """Extract quality indicators from AI summary text"""
        indicators = []
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['grammy', 'award', 'winner']):
            indicators.append('awards')
        if any(word in text_lower for word in ['producer', 'songwriter', 'engineer']):
            indicators.append('profession')
        if any(word in text_lower for word in ['born', 'from', 'based']):
            indicators.append('biographical')
        if any(word in text_lower for word in ['collaborated', 'worked with', 'produced']):
            indicators.append('collaborations')
        if re.search(r'\b\d{4}\b', text):
            indicators.append('dates')
            
        return indicators

    def display_collection_results(self, session_data: Dict) -> None:
        """Display comprehensive collection results"""
        producer_name = session_data['producer_name']
        
        print(f"\n🎯 URL Collection Results for: {producer_name}")
        print("=" * 60)
        
        # Session summary
        print(f"📊 Session Summary:")
        print(f"   • Duration: {session_data['duration']:.1f} seconds")
        print(f"   • Queries performed: {session_data['queries_performed']}")
        print(f"   • URLs collected: {session_data['urls_collected']}")
        print(f"   • AI summaries found: {session_data['ai_summaries_found']}")
        print(f"   • Publications discovered: {session_data['publications_discovered']}")
        print(f"   • Success rate: {session_data['success_rate']:.1f} URLs/query")
        print(f"   • Deduplication ratio: {len(session_data.get('seen_urls', set()))}:{session_data['urls_collected']} (unique:total)")
        
        # AI Summaries
        if session_data['ai_summaries']:
            print(f"\n🤖 AI Summaries ({len(session_data['ai_summaries'])} found):")
            sorted_summaries = sorted(session_data['ai_summaries'], key=lambda x: x['quality_score'], reverse=True)
            for i, summary_data in enumerate(sorted_summaries[:2], 1):  # Show top 2
                print(f"   📝 Summary {i} (Quality: {summary_data['quality_score']:.2f}):")
                print(f"      Query: {summary_data['source_query']}")
                print(f"      Text: {summary_data['text'][:200]}...")
                if i < len(sorted_summaries):
                    print()
        
        # New Publications Discovered
        if session_data.get('new_publications'):
            print(f"\n🆕 New Publications Discovered ({len(session_data['new_publications'])}):")
            for pub in session_data['new_publications']:
                print(f"   🌐 {pub['domain']} (confidence: {pub['confidence']:.2f})")
                print(f"      Indicators: {', '.join(pub['indicators'])}")
                print(f"      Found via: {pub['source_query']}")
                print()
        
        # URLs by category
        print(f"\n📎 URLs by Category:")
        for category, urls in session_data['collected_urls'].items():
            print(f"   {category.upper()} ({len(urls)} URLs):")
            
            # Group by subcategory
            subcategory_groups = {}
            for url_data in urls:
                subcat = url_data['subcategory']
                if subcat not in subcategory_groups:
                    subcategory_groups[subcat] = []
                subcategory_groups[subcat].append(url_data)
            
            for subcategory, subcat_urls in subcategory_groups.items():
                print(f"      {subcategory} ({len(subcat_urls)}):")
                for url_data in subcat_urls[:3]:  # Show first 3 URLs
                    print(f"         • {url_data['title'][:50]}...")
                    print(f"           {url_data['url']}")
                    
                    # Show roster-specific metadata
                    if category == 'roster_pages' and 'metadata' in url_data:
                        metadata = url_data['metadata']
                        if metadata.get('company_name'):
                            print(f"           🏢 Company: {metadata['company_name']}")
                        if metadata.get('roster_type'):
                            print(f"           🎭 Type: {metadata['roster_type'].title()}")
                        if metadata.get('roster_indicators'):
                            print(f"           📋 Indicators: {', '.join(metadata['roster_indicators'][:3])}")
                        
                if len(subcat_urls) > 3:
                    print(f"         ... and {len(subcat_urls) - 3} more")
                print()
        
        # Errors
        if session_data['errors']:
            print(f"\n⚠️ Errors ({len(session_data['errors'])}):")
            for error in session_data['errors']:
                print(f"   • {error}")
        
        print("\n" + "=" * 60)
    
    def display_company_evidence(self, producer_name: str = None) -> None:
        """Display company evidence and relationships found"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            if producer_name:
                # Show evidence for specific producer
                cursor.execute("""
                    SELECT pce.producer_name, mc.company_name, mc.company_type, mc.roster_url,
                           pce.evidence_type, pce.evidence_url, pce.confidence_score, 
                           pce.relationship_type, pce.discovered_date, pce.evidence_context
                    FROM producer_company_evidence pce
                    JOIN music_companies mc ON pce.company_id = mc.id
                    WHERE pce.producer_name = ?
                    ORDER BY pce.confidence_score DESC
                """, (producer_name,))
                
                results = cursor.fetchall()
                
                if results:
                    print(f"\n🏢 Company Evidence for: {producer_name}")
                    print("=" * 60)
                    
                    for row in results:
                        print(f"📍 {row[1]} ({row[2].title()})")
                        print(f"   Relationship: {row[7].replace('_', ' ').title()}")
                        print(f"   Evidence: {row[4]} (confidence: {row[6]:.2f})")
                        print(f"   Found: {row[8][:10]}")
                        print(f"   Evidence URL: {row[5]}")
                        print(f"   Roster URL: {row[3]}")
                        
                        # Parse evidence context if available
                        try:
                            context = json.loads(row[9]) if row[9] else {}
                            if context.get('note'):
                                print(f"   Note: {context['note']}")
                        except:
                            pass
                        print()
                else:
                    print(f"\n🏢 No company evidence found for: {producer_name}")
            else:
                # Show all company evidence
                cursor.execute("""
                    SELECT mc.company_name, mc.company_type, mc.roster_url,
                           COUNT(pce.id) as evidence_count,
                           mc.discovered_date, mc.roster_last_checked
                    FROM music_companies mc
                    LEFT JOIN producer_company_evidence pce ON mc.id = pce.company_id
                    GROUP BY mc.id
                    ORDER BY evidence_count DESC, mc.company_name
                """)
                
                results = cursor.fetchall()
                
                if results:
                    print(f"\n🏢 Discovered Music Companies ({len(results)} total)")
                    print("=" * 60)
                    
                    for row in results:
                        print(f"📍 {row[0]} ({row[1].title()})")
                        print(f"   Evidence Count: {row[3]} producers")
                        print(f"   Roster URL: {row[2]}")
                        print(f"   Discovered: {row[4][:10]}")
                        print(f"   Last Checked: {row[5][:10]}")
                        print()
                else:
                    print(f"\n🏢 No company evidence found in database")
    
    def get_discovered_publications(self, min_confidence: float = 0.5) -> List[Dict]:
        """Get all discovered publications from database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT domain, confidence_score, discovery_date, source_context, 
                       verified, times_seen, last_seen
                FROM discovered_publications
                WHERE confidence_score >= ?
                ORDER BY confidence_score DESC, times_seen DESC
            """, (min_confidence,))
            
            results = cursor.fetchall()
            
            publications = []
            for row in results:
                publications.append({
                    'domain': row[0],
                    'confidence_score': row[1],
                    'discovery_date': row[2],
                    'source_context': row[3],
                    'verified': row[4],
                    'times_seen': row[5],
                    'last_seen': row[6]
                })
            
            return publications
    
    def display_discovered_publications(self, min_confidence: float = 0.5) -> None:
        """Display all discovered publications with their metrics"""
        publications = self.get_discovered_publications(min_confidence)
        
        print(f"\n📰 Discovered Music Publications (confidence >= {min_confidence})")
        print("=" * 70)
        
        if not publications:
            print("No publications discovered yet.")
            return
        
        # Group by confidence ranges
        high_confidence = [p for p in publications if p['confidence_score'] >= 0.8]
        medium_confidence = [p for p in publications if 0.6 <= p['confidence_score'] < 0.8]
        low_confidence = [p for p in publications if p['confidence_score'] < 0.6]
        
        print(f"📊 Summary: {len(publications)} total publications")
        print(f"   🟢 High confidence (≥0.8): {len(high_confidence)}")
        print(f"   🟡 Medium confidence (0.6-0.8): {len(medium_confidence)}")
        print(f"   🔴 Low confidence (<0.6): {len(low_confidence)}")
        
        for category, pubs, emoji in [
            ("HIGH CONFIDENCE", high_confidence, "🟢"),
            ("MEDIUM CONFIDENCE", medium_confidence, "🟡"),
            ("LOW CONFIDENCE", low_confidence, "🔴")
        ]:
            if pubs:
                print(f"\n{emoji} {category} ({len(pubs)} publications):")
                for pub in pubs[:10]:  # Show top 10 in each category
                    print(f"   🌐 {pub['domain']}")
                    print(f"      Confidence: {pub['confidence_score']:.2f}")
                    print(f"      Times seen: {pub['times_seen']}")
                    print(f"      Verified: {'✅' if pub['verified'] else '❌'}")
                    print(f"      Last seen: {pub['last_seen'][:10]}")
                    print()
                
                if len(pubs) > 10:
                    print(f"   ... and {len(pubs) - 10} more")
    
    def verify_publication(self, domain: str, verified: bool = True) -> None:
        """Manually verify or unverify a publication"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE discovered_publications 
                SET verified = ?, last_seen = CURRENT_TIMESTAMP
                WHERE domain = ?
            """, (verified, domain))
            
            if cursor.rowcount > 0:
                status = "verified" if verified else "unverified"
                print(f"✅ Publication {domain} marked as {status}")
                self.logger.info(f"Publication {domain} manually {status}")
            else:
                print(f"❌ Publication {domain} not found in database")
    
    def export_publications_to_json(self, filename: str = None) -> str:
        """Export all discovered publications to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"data/discovered_publications_{timestamp}.json"
        
        publications = self.get_discovered_publications(min_confidence=0.0)
        
        # Convert to exportable format
        export_data = {
            'export_date': datetime.now().isoformat(),
            'total_publications': len(publications),
            'verified_publications': len([p for p in publications if p['verified']]),
            'publications': publications
        }
        
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        print(f"📁 Exported {len(publications)} publications to {filename}")
        return filename

def main():
    """Enhanced URL collector with publication discovery"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Producer URL Collector with Publication Discovery')
    parser.add_argument('--producer', type=str, help='Producer name to collect URLs for')
    parser.add_argument('--show-publications', action='store_true', help='Show discovered publications')
    parser.add_argument('--verify-publication', type=str, help='Verify a publication domain')
    parser.add_argument('--unverify-publication', type=str, help='Unverify a publication domain')
    parser.add_argument('--export-publications', action='store_true', help='Export publications to JSON')
    parser.add_argument('--min-confidence', type=float, default=0.5, help='Minimum confidence for publication display')
    
    args = parser.parse_args()
    
    collector = ProducerURLCollector()
    
    # Handle publication management commands
    if args.show_publications:
        collector.display_discovered_publications(args.min_confidence)
        return
    
    if args.verify_publication:
        collector.verify_publication(args.verify_publication, verified=True)
        return
    
    if args.unverify_publication:
        collector.verify_publication(args.unverify_publication, verified=False)
        return
    
    if args.export_publications:
        collector.export_publications_to_json()
        return
    
    # If no producer specified, use default for testing
    if not args.producer:
        print("🎯 No producer specified, using 'Mattazik Muzik' for testing")
        producer_name = "Mattazik Muzik"
    else:
        producer_name = args.producer
    
    print(f"🚀 Starting comprehensive URL collection for: {producer_name}")
    print("🔍 This will collect URLs AND discover new music publications")
    print("=" * 70)
    
    # Collect URLs and discover publications
    session_data = collector.collect_urls_for_producer(producer_name)
    
    # Display results
    collector.display_collection_results(session_data)
    
    # Show publication discovery summary
    if session_data.get('publications_discovered', 0) > 0:
        print(f"\n🆕 Publication Discovery Summary:")
        print(f"   • {session_data['publications_discovered']} new publications discovered")
        print(f"   • Total known publications: {len(collector.known_publication_domains)}")
        print(f"   • Run --show-publications to see all discovered publications")
    
    print(f"\n💾 All data stored in database: {collector.db_path}")
    print(f"📁 Publication domains saved to: data/music_publication_domains.json")

if __name__ == "__main__":
    main() 