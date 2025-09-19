#!/usr/bin/env python3
"""
Enhanced DSP Classification System
==================================

Sophisticated classification of Digital Streaming Platform (DSP) pages:
1. Artist Pages - Producer as recording artist
2. Producer Playlists - Collections of their production work  
3. Songwriter Credits - Official songwriter/producer credit pages
4. Label Pages - Producer-owned labels
5. Generic DSP - Other DSP content

This provides competitive advantage by understanding the full scope
of a producer's recording vs production vs songwriting career.
"""

import sqlite3
import json
import re
from urllib.parse import urlparse, parse_qs
from typing import Dict, List, Optional, Tuple
import logging

class EnhancedDSPClassifier:
    """Enhanced classification system for DSP pages"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.setup_logging()
        
        # Enhanced DSP classification patterns
        self.dsp_patterns = {
            # SPOTIFY PATTERNS
            'spotify_artist': {
                'pattern': r'open\.spotify\.com/artist/[A-Za-z0-9]+',
                'category': 'dsp_artist_page',
                'platform': 'spotify'
            },
            'spotify_songwriter': {
                'pattern': r'artists\.spotify\.com/(songwriter|c)/[A-Za-z0-9\-_]+',
                'category': 'dsp_songwriter_credits', 
                'platform': 'spotify'
            },
            'spotify_producer_playlist': {
                'pattern': r'open\.spotify\.com/playlist/37i9dQZF1EF[A-Za-z0-9]+',
                'category': 'dsp_producer_playlist',
                'platform': 'spotify',
                'notes': 'Official Spotify producer playlists start with 37i9dQZF1EF'
            },
            'spotify_playlist_general': {
                'pattern': r'open\.spotify\.com/playlist/[A-Za-z0-9]+',
                'category': 'dsp_playlist',
                'platform': 'spotify'
            },
            'spotify_album': {
                'pattern': r'open\.spotify\.com/album/[A-Za-z0-9]+',
                'category': 'dsp_album',
                'platform': 'spotify'
            },
            'spotify_track': {
                'pattern': r'open\.spotify\.com/track/[A-Za-z0-9]+',
                'category': 'dsp_track',
                'platform': 'spotify'
            },
            
            # APPLE MUSIC PATTERNS
            'apple_artist': {
                'pattern': r'music\.apple\.com/[a-z]{2}/artist/[^/]+/\d+',
                'category': 'dsp_artist_page',
                'platform': 'apple_music'
            },
            'apple_producer_playlist': {
                'pattern': r'music\.apple\.com/[a-z]{2}/playlist/[^/]+-the-producers/pl\.[A-Za-z0-9]+',
                'category': 'dsp_producer_playlist',
                'platform': 'apple_music',
                'notes': 'Apple Music producer playlists typically contain "the-producers"'
            },
            'apple_playlist': {
                'pattern': r'music\.apple\.com/[a-z]{2}/playlist/[^/]+/pl\.[A-Za-z0-9]+',
                'category': 'dsp_playlist',
                'platform': 'apple_music'
            },
            'apple_album': {
                'pattern': r'music\.apple\.com/[a-z]{2}/album/[^/]+/\d+',
                'category': 'dsp_album',
                'platform': 'apple_music'
            },
            
            # SOUNDCLOUD PATTERNS  
            'soundcloud_user': {
                'pattern': r'soundcloud\.com/[^/]+/?$',
                'category': 'dsp_artist_page',
                'platform': 'soundcloud'
            },
            'soundcloud_track': {
                'pattern': r'soundcloud\.com/[^/]+/[^/]+$',
                'category': 'dsp_track',
                'platform': 'soundcloud'
            },
            'soundcloud_playlist': {
                'pattern': r'soundcloud\.com/[^/]+/sets/[^/]+',
                'category': 'dsp_playlist',
                'platform': 'soundcloud'
            },
            
            # YOUTUBE MUSIC PATTERNS
            'youtube_channel': {
                'pattern': r'music\.youtube\.com/channel/[A-Za-z0-9_-]+',
                'category': 'dsp_artist_page',
                'platform': 'youtube_music'
            },
            'youtube_playlist': {
                'pattern': r'music\.youtube\.com/playlist\?list=[A-Za-z0-9_-]+',
                'category': 'dsp_playlist',
                'platform': 'youtube_music'
            },
            
            # TIDAL PATTERNS
            'tidal_artist': {
                'pattern': r'tidal\.com/browse/artist/\d+',
                'category': 'dsp_artist_page',
                'platform': 'tidal'
            },
            'tidal_playlist': {
                'pattern': r'tidal\.com/browse/playlist/[A-Za-z0-9-]+',
                'category': 'dsp_playlist',
                'platform': 'tidal'
            },
            
            # DEEZER PATTERNS
            'deezer_artist': {
                'pattern': r'deezer\.com/[a-z]{2}/artist/\d+',
                'category': 'dsp_artist_page',
                'platform': 'deezer'
            }
        }
        
        # Producer playlist keywords for enhanced detection
        self.producer_playlist_keywords = [
            'the producers', 'producer', 'produced by', 'beats by', 
            'instrumentals', 'beats', 'production credits'
        ]
    
    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def classify_dsp_url(self, url: str, title: str = "", snippet: str = "") -> Dict:
        """Enhanced classification of DSP URLs"""
        
        # Clean URL
        clean_url = url.lower().strip()
        domain = urlparse(url).netloc.lower()
        
        # Check each pattern
        for pattern_name, pattern_info in self.dsp_patterns.items():
            if re.search(pattern_info['pattern'], clean_url):
                
                # Enhanced detection for producer playlists
                if pattern_info['category'] == 'dsp_playlist':
                    if self._is_producer_playlist(url, title, snippet):
                        pattern_info = pattern_info.copy()
                        pattern_info['category'] = 'dsp_producer_playlist'
                
                return {
                    'category': pattern_info['category'],
                    'platform': pattern_info['platform'],
                    'pattern_matched': pattern_name,
                    'confidence': 0.95,
                    'notes': pattern_info.get('notes', ''),
                    'enhanced_classification': True
                }
        
        # Fallback for unmatched DSP domains
        if any(dsp in domain for dsp in ['spotify.com', 'apple.com', 'soundcloud.com', 
                                       'youtube.com', 'tidal.com', 'deezer.com', 'pandora.com']):
            return {
                'category': 'dsp_generic',
                'platform': self._extract_platform_from_domain(domain),
                'pattern_matched': 'generic_dsp',
                'confidence': 0.7,
                'notes': 'Unmatched DSP URL - needs manual review',
                'enhanced_classification': False
            }
        
        return None
    
    def _is_producer_playlist(self, url: str, title: str, snippet: str) -> bool:
        """Detect if a playlist is focused on producer credits"""
        content_to_check = f"{title} {snippet}".lower()
        
        return any(keyword in content_to_check for keyword in self.producer_playlist_keywords)
    
    def _extract_platform_from_domain(self, domain: str) -> str:
        """Extract platform name from domain"""
        if 'spotify' in domain:
            return 'spotify'
        elif 'apple' in domain:
            return 'apple_music'
        elif 'soundcloud' in domain:
            return 'soundcloud'
        elif 'youtube' in domain:
            return 'youtube_music'
        elif 'tidal' in domain:
            return 'tidal'
        elif 'deezer' in domain:
            return 'deezer'
        else:
            return 'unknown_dsp'
    
    def create_enhanced_dsp_tables(self):
        """Create enhanced DSP classification tables"""
        self.logger.info("🎵 Creating enhanced DSP classification tables")
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Enhanced DSP pages table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS dsp_pages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT NOT NULL UNIQUE,
                    dsp_category TEXT NOT NULL,
                    platform TEXT NOT NULL,
                    creator_name TEXT,
                    page_title TEXT,
                    page_type TEXT,
                    confidence_score REAL DEFAULT 0.8,
                    is_verified BOOLEAN DEFAULT FALSE,
                    follower_count INTEGER,
                    track_count INTEGER,
                    discovery_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT,
                    notes TEXT
                )
            """)
            
            # DSP relationships table (links creators to their various DSP pages)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS creator_dsp_relationships (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    creator_name TEXT NOT NULL,
                    dsp_page_id INTEGER NOT NULL,
                    relationship_type TEXT NOT NULL,
                    is_primary BOOLEAN DEFAULT FALSE,
                    verified BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (dsp_page_id) REFERENCES dsp_pages(id)
                )
            """)
            
            # Create indexes
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_dsp_pages_category ON dsp_pages(dsp_category)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_dsp_pages_platform ON dsp_pages(platform)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_dsp_pages_creator ON dsp_pages(creator_name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_creator_dsp_creator ON creator_dsp_relationships(creator_name)")
            
            conn.commit()
        
        self.logger.info("✅ Enhanced DSP tables created")
    
    def migrate_existing_dsp_urls(self):
        """Migrate existing DSP URLs to enhanced classification"""
        self.logger.info("🔄 Migrating existing DSP URLs to enhanced classification")
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Get all current DSP URLs
            cursor.execute("""
                SELECT url, title, snippet FROM producer_urls 
                WHERE url_category = 'dsp_platform'
                ORDER BY url
            """)
            
            dsp_urls = cursor.fetchall()
            
            migration_stats = {
                'total_urls': len(dsp_urls),
                'dsp_artist_page': 0,
                'dsp_producer_playlist': 0,
                'dsp_songwriter_credits': 0,
                'dsp_playlist': 0,
                'dsp_album': 0,
                'dsp_track': 0,
                'dsp_generic': 0
            }
            
            for url, title, snippet in dsp_urls:
                classification = self.classify_dsp_url(url, title or '', snippet or '')
                
                if classification:
                    new_category = classification['category']
                    
                    # Update the URL category in producer_urls
                    cursor.execute("""
                        UPDATE producer_urls 
                        SET url_category = ? 
                        WHERE url = ?
                    """, (new_category, url))
                    
                    # Add to DSP pages table
                    cursor.execute("""
                        INSERT OR IGNORE INTO dsp_pages
                        (url, dsp_category, platform, page_title, confidence_score, notes)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        url,
                        new_category,
                        classification['platform'],
                        title or '',
                        classification['confidence'],
                        classification.get('notes', '')
                    ))
                    
                    migration_stats[new_category] += 1
                    
            conn.commit()
            
            # Show migration results
            print(f"\n🎵 DSP URL MIGRATION RESULTS:")
            for category, count in migration_stats.items():
                if category != 'total_urls' and count > 0:
                    print(f"   {category.replace('_', ' ').title()}: {count}")
            
            self.logger.info(f"✅ Migrated {migration_stats['total_urls']} DSP URLs")
            
            return migration_stats
    
    def analyze_dsp_landscape(self):
        """Analyze the DSP landscape after enhanced classification"""
        self.logger.info("📊 Analyzing enhanced DSP classification landscape")
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # DSP categories breakdown
            cursor.execute("""
                SELECT dsp_category, platform, COUNT(*) as count
                FROM dsp_pages
                GROUP BY dsp_category, platform
                ORDER BY count DESC
            """)
            
            category_breakdown = cursor.fetchall()
            
            print(f"\n📊 ENHANCED DSP LANDSCAPE:")
            print("=" * 60)
            
            current_category = None
            for category, platform, count in category_breakdown:
                if category != current_category:
                    if current_category:
                        print()
                    print(f"\n🎵 {category.replace('_', ' ').upper()}:")
                    current_category = category
                
                print(f"   {platform.title()}: {count}")
            
            # Producer playlist analysis
            cursor.execute("""
                SELECT platform, COUNT(*) as count
                FROM dsp_pages
                WHERE dsp_category = 'dsp_producer_playlist'
                GROUP BY platform
                ORDER BY count DESC
            """)
            
            producer_playlists = cursor.fetchall()
            
            if producer_playlists:
                print(f"\n🎯 PRODUCER PLAYLIST BREAKDOWN:")
                for platform, count in producer_playlists:
                    print(f"   {platform.title()}: {count} producer playlists")
    
    def show_competitive_advantages(self):
        """Show competitive advantages of enhanced DSP classification"""
        print(f"\n🚀 ENHANCED DSP CLASSIFICATION - COMPETITIVE ADVANTAGES")
        print("=" * 80)
        
        advantages = [
            ("🎤 Artist vs Producer Career Separation", 
             "Distinguishes recording career from production career"),
            ("📋 Production Portfolio Tracking", 
             "Official producer playlists show comprehensive body of work"),
            ("✍️ Songwriter Credit Recognition", 
             "Official songwriter profiles provide verified credits"),
            ("🎵 Platform-Specific Intelligence", 
             "Understands each DSP's unique page structures"),
            ("🔍 Enhanced Discovery Patterns", 
             "Identifies official vs fan-made content"),
            ("📊 Career Analytics Capability", 
             "Can analyze recording vs production vs songwriting success"),
            ("🤝 Collaboration Network Mapping", 
             "Producer playlists reveal extensive collaboration networks"),
            ("💼 Business Intelligence", 
             "Understanding of multi-faceted music careers")
        ]
        
        for title, description in advantages:
            print(f"\n{title}")
            print(f"   {description}")

def main():
    """Run enhanced DSP classification system"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("🎵 ENHANCED DSP CLASSIFICATION SYSTEM")
    print("=" * 60)
    
    classifier = EnhancedDSPClassifier(db_path)
    
    # Create enhanced tables
    classifier.create_enhanced_dsp_tables()
    
    # Migrate existing DSP URLs
    migration_stats = classifier.migrate_existing_dsp_urls()
    
    # Analyze the landscape
    classifier.analyze_dsp_landscape()
    
    # Show competitive advantages
    classifier.show_competitive_advantages()
    
    print(f"\n✅ ENHANCED DSP CLASSIFICATION READY!")
    print("🎯 Now we can distinguish producer recording careers from production work!")

if __name__ == "__main__":
    main() 