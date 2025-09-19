#!/usr/bin/env python3
"""
Targeted Producer URL Collector
===============================

Implements the hybrid URL collection strategy:
- Phase 1: Use proven broad queries for comprehensive discovery
- Phase 2: Fill specific category gaps with targeted queries
- Limit: 10-14 high-quality URLs per producer (down from 40-50)

Key Features:
- Uses original proven queries as foundation
- Enforces strict URL limits per category
- Quality validation before storage
- Publishing deal focus maintained
"""

import sqlite3
import time
import logging
from typing import List, Dict, Set, Optional
from collections import defaultdict, Counter
from urllib.parse import urlparse, urljoin
import random
import traceback

from enhanced_browser_with_profile import EnhancedBrowserWithProfile
from enhance_discovery_system import EnhancedDiscoverySystem

class TargetedProducerCollector:
    """High-quality targeted URL collector for music producers"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.setup_logging()
        self.discovery_system = EnhancedDiscoverySystem(db_path)
        
        # URL category limits (max URLs per category)
        self.category_limits = {
            # Social Media - 1 per platform
            'instagram': 1,
            'twitter': 1, 
            'youtube': 1,
            'tiktok': 1,
            'soundcloud': 1,
            'linkedin': 1,
            'facebook': 1,
            
            # Credit Sources - 1 per source
            'genius': 1,
            'allmusic': 1,
            'discogs': 1,
            'spotify_credits': 1,
            'muso_ai': 1,
            'ascap_bmi': 1,
            
            # DSP Pages - 1 per platform
            'spotify_artist': 1,
            'apple_music_artist': 1,
            'youtube_music': 1,
            
            # Producer Playlists - 1 per platform
            'spotify_playlist': 1,
            'apple_music_playlist': 1,
            
            # Essential Pages - 1 per type
            'wikipedia': 1,
            'official_website': 1,
            
            # Multiple URLs allowed
            'publications': 4,  # Max 4 publications
            'roster_pages': 2,  # Max 2 roster pages
            'other': 2  # Max 2 other/marketplace
        }
        
        # Target: 10-14 URLs total per producer
        self.max_total_urls = 14
        self.min_target_urls = 10
        
        # Phase 1: Proven broad queries (original system)
        self.broad_queries = [
            "{producer_name} producer",
            "{producer_name} producer publisher",
            "{producer_name} music producer publisher", 
            "{producer_name} producer publishing deal",
            "{producer_name} producer manager"
        ]
        
        # Phase 2: Targeted gap-filling queries
        self.targeted_queries = {
            'social_media': [
                "{producer_name} instagram",
                "{producer_name} site:twitter.com",
                "{producer_name} site:youtube.com/channel"
            ],
            'credit_sources': [
                "{producer_name} site:genius.com/artists",
                "{producer_name} site:allmusic.com", 
                "{producer_name} site:discogs.com/artist"
            ],
            'dsp_pages': [
                "{producer_name} site:open.spotify.com/artist",
                "{producer_name} site:music.apple.com"
            ],
            'playlists': [
                "produced by {producer_name} site:open.spotify.com/playlist",
                "{producer_name} playlist site:music.apple.com"
            ]
        }
        
        # Excluded URL patterns (junk URLs to skip)
        self.excluded_patterns = [
            r'soundbetter\.com/s/',  # Search pages
            r'instagram\.com/p/',     # Individual posts
            r'twitter\.com/.+/status/', # Individual tweets
            r'youtube\.com/watch',    # Individual videos
            r'facebook\.com/.+/posts/', # Individual posts
            r'google\.com/search',    # Search results
            r'pinterest\.com/pin/',   # Individual pins
        ]
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
        
    def setup_database(self):
        """Ensure database tables exist"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Core tables for targeted collection
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS producer_urls_targeted (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_name TEXT NOT NULL,
                    url TEXT NOT NULL,
                    url_category TEXT NOT NULL,
                    url_subcategory TEXT,
                    title TEXT,
                    snippet TEXT,
                    priority_score REAL DEFAULT 0.5,
                    collection_phase TEXT,  -- 'broad' or 'targeted'
                    capture_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    processed BOOLEAN DEFAULT FALSE,
                    UNIQUE(producer_name, url)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS targeted_collection_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_name TEXT NOT NULL,
                    total_urls_collected INTEGER,
                    broad_phase_urls INTEGER,
                    targeted_phase_urls INTEGER,
                    categories_found TEXT,  -- JSON string
                    collection_time_seconds REAL,
                    quality_score REAL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            
    def collect_producer_urls(self, producer_name: str) -> Dict:
        """
        Main collection method using hybrid approach
        
        Returns:
            Dict with collection results and statistics
        """
        start_time = time.time()
        self.logger.info(f"🎯 Starting targeted collection for: {producer_name}")
        
        # Initialize tracking
        collected_urls = []
        category_counts = defaultdict(int)
        phase_stats = {'broad': 0, 'targeted': 0}
        
        try:
            # Phase 1: Broad discovery using proven queries
            self.logger.info("📊 Phase 1: Running broad discovery queries")
            broad_results = self._run_broad_queries(producer_name)
            
            # Process and classify broad results
            for url_data in broad_results:
                if self._should_include_url(url_data, category_counts):
                    url_data['collection_phase'] = 'broad'
                    collected_urls.append(url_data)
                    category_counts[url_data['category']] += 1
                    phase_stats['broad'] += 1
            
            # Phase 2: Targeted gap-filling (only if needed)
            missing_categories = self._identify_missing_categories(category_counts)
            if missing_categories and len(collected_urls) < self.max_total_urls:
                self.logger.info(f"🎯 Phase 2: Filling gaps for: {missing_categories}")
                targeted_results = self._run_targeted_queries(producer_name, missing_categories)
                
                for url_data in targeted_results:
                    if self._should_include_url(url_data, category_counts):
                        url_data['collection_phase'] = 'targeted'
                        collected_urls.append(url_data)
                        category_counts[url_data['category']] += 1
                        phase_stats['targeted'] += 1
                        
                        # Stop if we hit max URLs
                        if len(collected_urls) >= self.max_total_urls:
                            break
            
            # Store results in database
            self._store_targeted_urls(producer_name, collected_urls)
            
            # Calculate quality metrics
            quality_score = self._calculate_quality_score(collected_urls, category_counts)
            collection_time = time.time() - start_time
            
            # Store collection statistics
            self._store_collection_stats(
                producer_name, len(collected_urls), phase_stats, 
                dict(category_counts), collection_time, quality_score
            )
            
            # Log success
            self.logger.info(f"✅ Collected {len(collected_urls)} URLs for {producer_name}")
            self.logger.info(f"📊 Categories: {dict(category_counts)}")
            self.logger.info(f"⏱️  Time: {collection_time:.1f}s")
            
            return {
                'success': True,
                'producer_name': producer_name,
                'total_urls': len(collected_urls),
                'categories': dict(category_counts),
                'phase_stats': phase_stats,
                'quality_score': quality_score,
                'collection_time': collection_time,
                'urls': collected_urls
            }
            
        except Exception as e:
            self.logger.error(f"❌ Error collecting URLs for {producer_name}: {str(e)}")
            self.logger.error(traceback.format_exc())
            return {
                'success': False,
                'producer_name': producer_name,
                'error': str(e),
                'collection_time': time.time() - start_time
            }
    
    def _run_broad_queries(self, producer_name: str) -> List[Dict]:
        """Run Phase 1 broad discovery queries"""
        all_results = []
        
        try:
            with EnhancedBrowserWithProfile() as browser:
                for query_template in self.broad_queries:
                    query = query_template.format(producer_name=producer_name)
                    self.logger.info(f"🔍 Broad search: {query}")
                    
                    # Perform search and extract URLs
                    search_results = self._perform_google_search(browser, query)
                    
                    # Process each result
                    for result in search_results:
                        url_data = self._process_search_result(result, producer_name)
                        if url_data:
                            all_results.append(url_data)
                    
                    # Brief delay between searches
                    time.sleep(random.uniform(2, 4))
                    
        except Exception as e:
            self.logger.error(f"Error in broad queries: {str(e)}")
            
        return all_results
    
    def _run_targeted_queries(self, producer_name: str, missing_categories: List[str]) -> List[Dict]:
        """Run Phase 2 targeted queries for missing categories"""
        all_results = []
        
        try:
            with EnhancedBrowserWithProfile() as browser:
                for category in missing_categories:
                    if category in self.targeted_queries:
                        for query_template in self.targeted_queries[category]:
                            query = query_template.format(producer_name=producer_name)
                            self.logger.info(f"🎯 Targeted search: {query}")
                            
                            search_results = self._perform_google_search(browser, query)
                            
                            for result in search_results:
                                url_data = self._process_search_result(result, producer_name)
                                if url_data and url_data['category'] in missing_categories:
                                    all_results.append(url_data)
                            
                            time.sleep(random.uniform(1, 3))
                            
        except Exception as e:
            self.logger.error(f"Error in targeted queries: {str(e)}")
            
        return all_results
    
    def _perform_google_search(self, browser, query: str) -> List[Dict]:
        """Perform Google search and extract results"""
        try:
            # Use the browser's built-in Google search method
            if browser.navigate_to_google(query):
                # Get results using the browser's extraction method
                results = browser.get_search_results()
                return results
            else:
                self.logger.error(f"Failed to navigate to Google for query: {query}")
                return []
                
        except Exception as e:
            self.logger.error(f"Error performing search: {str(e)}")
            return []
    
    def _process_search_result(self, result: Dict, producer_name: str) -> Optional[Dict]:
        """Process and classify a search result"""
        url = result['url']
        title = result['title']
        snippet = result['snippet']
        
        # Skip excluded patterns
        if self._is_excluded_url(url):
            return None
            
        # Classify URL
        category, subcategory = self._classify_url_targeted(url, title, snippet)
        
        if not category:
            return None
            
        # Calculate priority score
        priority_score = self._calculate_priority_score(url, title, snippet, category)
        
        return {
            'url': url,
            'title': title,
            'snippet': snippet,
            'category': category,
            'subcategory': subcategory,
            'priority_score': priority_score,
            'producer_name': producer_name
        }
    
    def _classify_url_targeted(self, url: str, title: str, snippet: str) -> tuple:
        """Classify URL into our targeted categories"""
        url_lower = url.lower()
        title_lower = title.lower()
        
        # Social Media Classification
        if 'instagram.com' in url_lower and '/p/' not in url_lower:
            return ('instagram', 'profile')
        elif any(domain in url_lower for domain in ['twitter.com', 'x.com']) and '/status/' not in url_lower:
            return ('twitter', 'profile')
        elif 'youtube.com/channel' in url_lower or 'youtube.com/c/' in url_lower:
            return ('youtube', 'channel')
        elif 'tiktok.com/@' in url_lower:
            return ('tiktok', 'profile')
        elif 'soundcloud.com' in url_lower and '/sets/' not in url_lower:
            return ('soundcloud', 'profile')
        elif 'linkedin.com/in/' in url_lower:
            return ('linkedin', 'profile')
        elif 'facebook.com' in url_lower and '/posts/' not in url_lower:
            return ('facebook', 'profile')
        
        # Credit Sources
        elif 'genius.com/artists/' in url_lower:
            return ('genius', 'artist_page')
        elif 'allmusic.com/artist/' in url_lower:
            return ('allmusic', 'artist_page')
        elif 'discogs.com/artist/' in url_lower:
            return ('discogs', 'artist_page')
        elif 'artists.spotify.com' in url_lower:
            return ('spotify_credits', 'artist_profile')
        elif 'credits.muso.ai/profile/' in url_lower:
            return ('muso_ai', 'profile')
        elif any(domain in url_lower for domain in ['ascap.com', 'bmi.com']):
            return ('ascap_bmi', 'profile')
        
        # DSP Artist Pages
        elif 'open.spotify.com/artist/' in url_lower:
            return ('spotify_artist', 'artist_page')
        elif 'music.apple.com/artist/' in url_lower:
            return ('apple_music_artist', 'artist_page')
        elif 'music.youtube.com/channel/' in url_lower:
            return ('youtube_music', 'artist_page')
        
        # Producer Playlists
        elif 'open.spotify.com/playlist/' in url_lower and any(word in title_lower for word in ['produced', 'producer']):
            return ('spotify_playlist', 'producer_playlist')
        elif 'music.apple.com/playlist/' in url_lower and any(word in title_lower for word in ['produced', 'producer']):
            return ('apple_music_playlist', 'producer_playlist')
        
        # Essential Pages
        elif 'en.wikipedia.org/wiki/' in url_lower:
            return ('wikipedia', 'biography')
        elif self._is_official_website(url, title):
            return ('official_website', 'main_site')
        
        # Publications (music industry focus)
        elif self._is_music_publication(url, title):
            return ('publications', self._get_publication_type(url))
        
        # Roster Pages (industry connections)
        elif self._is_roster_page(url, title, snippet):
            return ('roster_pages', 'company_roster')
        
        # Other/Marketplace (very selective)
        elif self._is_valuable_other(url, title):
            return ('other', 'marketplace')
        
        return (None, None)
    
    def _is_excluded_url(self, url: str) -> bool:
        """Check if URL should be excluded"""
        import re
        url_lower = url.lower()
        
        for pattern in self.excluded_patterns:
            if re.search(pattern, url_lower):
                return True
                
        return False
    
    def _is_music_publication(self, url: str, title: str) -> bool:
        """Check if URL is from a music publication"""
        music_domains = [
            'complex.com', 'billboard.com', 'pitchfork.com', 'rollingstone.com',
            'xxlmag.com', 'thesource.com', 'allhiphop.com', 'hypebeast.com',
            'variety.com', 'musicbusinessworldwide.com', 'hiphopwired.com'
        ]
        
        url_lower = url.lower()
        return any(domain in url_lower for domain in music_domains)
    
    def _is_roster_page(self, url: str, title: str, snippet: str) -> bool:
        """Check if URL is a music industry roster page"""
        roster_indicators = ['roster', 'artists', 'management', 'publishing', 'label']
        text_lower = f"{title} {snippet}".lower()
        
        return any(indicator in text_lower for indicator in roster_indicators)
    
    def _is_official_website(self, url: str, title: str) -> bool:
        """Check if URL appears to be an official website"""
        domain = urlparse(url).netloc.lower()
        
        # Simple heuristic: short domain that might be producer name
        if len(domain.split('.')) == 2 and len(domain) < 20:
            return True
            
        return False
    
    def _is_valuable_other(self, url: str, title: str) -> bool:
        """Check if URL is valuable 'other' content"""
        # Very selective - only detailed professional profiles
        valuable_indicators = ['profile', 'biography', 'about']
        return any(indicator in title.lower() for indicator in valuable_indicators)
    
    def _get_publication_type(self, url: str) -> str:
        """Get specific publication type"""
        if any(word in url.lower() for word in ['interview', 'feature']):
            return 'interview'
        elif 'review' in url.lower():
            return 'review'
        else:
            return 'article'
    
    def _should_include_url(self, url_data: Dict, current_counts: Dict) -> bool:
        """Check if URL should be included based on category limits"""
        category = url_data['category']
        current_count = current_counts[category]
        limit = self.category_limits.get(category, 1)
        
        return current_count < limit
    
    def _identify_missing_categories(self, current_counts: Dict) -> List[str]:
        """Identify categories that are missing or under-represented"""
        missing = []
        
        # High priority categories that should be present
        high_priority = ['instagram', 'genius', 'spotify_artist', 'wikipedia']
        
        for category in high_priority:
            if current_counts[category] == 0:
                missing.append(category)
        
        # Map to targeted query groups
        query_groups = []
        if any(cat in missing for cat in ['instagram', 'twitter', 'youtube']):
            query_groups.append('social_media')
        if any(cat in missing for cat in ['genius', 'allmusic', 'discogs']):
            query_groups.append('credit_sources')
        if any(cat in missing for cat in ['spotify_artist', 'apple_music_artist']):
            query_groups.append('dsp_pages')
        if any(cat in missing for cat in ['spotify_playlist', 'apple_music_playlist']):
            query_groups.append('playlists')
            
        return query_groups
    
    def _calculate_priority_score(self, url: str, title: str, snippet: str, category: str) -> float:
        """Calculate priority score for URL"""
        score = 0.5  # Base score
        
        # Category-based scoring
        high_value_categories = ['genius', 'spotify_artist', 'wikipedia', 'publications']
        if category in high_value_categories:
            score += 0.3
        
        # Title quality indicators
        if any(word in title.lower() for word in ['producer', 'publishing', 'credits']):
            score += 0.2
            
        return min(score, 1.0)
    
    def _calculate_quality_score(self, urls: List[Dict], categories: Dict) -> float:
        """Calculate overall quality score for the collection"""
        if not urls:
            return 0.0
            
        # Base score from URL count (target 10-14)
        url_count_score = min(len(urls) / self.min_target_urls, 1.0)
        
        # Category diversity score
        diversity_score = len(categories) / 10.0  # 10 main categories
        
        # Average priority score
        avg_priority = sum(url['priority_score'] for url in urls) / len(urls)
        
        return (url_count_score + diversity_score + avg_priority) / 3.0
    
    def _store_targeted_urls(self, producer_name: str, urls: List[Dict]):
        """Store collected URLs in targeted database table"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            for url_data in urls:
                cursor.execute('''
                    INSERT OR IGNORE INTO producer_urls_targeted 
                    (producer_name, url, url_category, url_subcategory, title, snippet, 
                     priority_score, collection_phase)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    producer_name,
                    url_data['url'],
                    url_data['category'],
                    url_data.get('subcategory'),
                    url_data['title'],
                    url_data['snippet'],
                    url_data['priority_score'],
                    url_data['collection_phase']
                ))
            
            conn.commit()
    
    def _store_collection_stats(self, producer_name: str, total_urls: int, 
                               phase_stats: Dict, categories: Dict, 
                               collection_time: float, quality_score: float):
        """Store collection statistics"""
        import json
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO targeted_collection_stats
                (producer_name, total_urls_collected, broad_phase_urls, targeted_phase_urls,
                 categories_found, collection_time_seconds, quality_score)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                producer_name,
                total_urls,
                phase_stats['broad'],
                phase_stats['targeted'], 
                json.dumps(categories),
                collection_time,
                quality_score
            ))
            
            conn.commit()

def main():
    """Test the targeted collector with a sample producer"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    collector = TargetedProducerCollector(db_path)
    collector.setup_database()
    
    # Test with a sample producer
    test_producer = "Metro Boomin"
    
    print(f"🎯 Testing targeted collection for: {test_producer}")
    result = collector.collect_producer_urls(test_producer)
    
    if result['success']:
        print(f"✅ Success! Collected {result['total_urls']} URLs")
        print(f"📊 Categories: {result['categories']}")
        print(f"🎯 Quality Score: {result['quality_score']:.2f}")
        print(f"⏱️  Time: {result['collection_time']:.1f}s")
    else:
        print(f"❌ Failed: {result['error']}")

if __name__ == "__main__":
    main() 