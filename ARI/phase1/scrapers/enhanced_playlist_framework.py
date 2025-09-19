#!/usr/bin/env python3
"""
Enhanced Time-Series Playlist Framework
Adds intelligent categorization, change detection, and smart scheduling
"""

import os
import sys
import sqlite3
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import json

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, "src"))

from phase1.scrapers.playlist_scraper_v4_timeseries import TimeSeriesPlaylistScraper

logger = logging.getLogger(__name__)

class PlaylistType(Enum):
    """Types of playlists based on update patterns"""
    CHART_BASED = "chart_based"      # Billboard, Spotify Charts (weekly updates)
    EDITORIAL = "editorial"           # New Music Friday (complete refresh)
    VIRAL_TRENDING = "viral_trending" # Viral 50, Trending (daily changes)
    GENRE_FOCUSED = "genre_focused"   # Hip Hop Central, Pop Rising (moderate changes)
    DISCOVERY = "discovery"           # Discover Weekly (personal, high change)
    UNKNOWN = "unknown"               # Unclassified

@dataclass
class PlaylistConfig:
    """Configuration for a specific playlist"""
    name: str
    spotify_id: str
    playlist_type: PlaylistType
    expected_size: int
    update_frequency: str  # "daily", "weekly", "biweekly"
    max_change_threshold: float  # Maximum expected change percentage
    min_change_threshold: float  # Minimum expected change percentage
    description: str = ""

@dataclass
class ChangeDetectionResult:
    """Results from change detection analysis"""
    playlist_id: int
    songs_added: int
    songs_removed: int
    songs_moved: int
    total_change_percentage: float
    is_anomaly: bool
    change_summary: str

class PlaylistCategorizer:
    """Automatically categorize playlists based on name patterns"""
    
    CATEGORY_PATTERNS = {
        PlaylistType.CHART_BASED: [
            'billboard', 'hot 100', 'top 50', 'charts', 'global top',
            'country charts', 'rock charts', 'pop charts'
        ],
        PlaylistType.EDITORIAL: [
            'new music friday', 'release radar', 'fresh finds',
            'new releases', 'latest releases'
        ],
        PlaylistType.VIRAL_TRENDING: [
            'viral', 'trending', 'viral 50', 'viral hits',
            'most played', 'trending now'
        ],
        PlaylistType.GENRE_FOCUSED: [
            'hip hop central', 'pop rising', 'indie mix',
            'rock central', 'country central', 'jazz', 'classical'
        ],
        PlaylistType.DISCOVERY: [
            'discover weekly', 'daily mix', 'made for you',
            'your weekly', 'personalized'
        ]
    }
    
    @classmethod
    def categorize_playlist(cls, name: str) -> PlaylistType:
        """Categorize playlist based on name patterns"""
        name_lower = name.lower()
        
        for playlist_type, patterns in cls.CATEGORY_PATTERNS.items():
            if any(pattern in name_lower for pattern in patterns):
                return playlist_type
        
        return PlaylistType.UNKNOWN
    
    @classmethod
    def get_default_config(cls, name: str, spotify_id: str) -> PlaylistConfig:
        """Get default configuration based on playlist type"""
        playlist_type = cls.categorize_playlist(name)
        
        config_templates = {
            PlaylistType.CHART_BASED: PlaylistConfig(
                name=name, spotify_id=spotify_id, playlist_type=playlist_type,
                expected_size=100, update_frequency="weekly",
                max_change_threshold=0.3, min_change_threshold=0.05,
                description="Chart-based playlist with weekly updates"
            ),
            PlaylistType.EDITORIAL: PlaylistConfig(
                name=name, spotify_id=spotify_id, playlist_type=playlist_type,
                expected_size=50, update_frequency="weekly",
                max_change_threshold=0.8, min_change_threshold=0.4,
                description="Editorial playlist with high refresh rate"
            ),
            PlaylistType.VIRAL_TRENDING: PlaylistConfig(
                name=name, spotify_id=spotify_id, playlist_type=playlist_type,
                expected_size=50, update_frequency="daily",
                max_change_threshold=0.4, min_change_threshold=0.1,
                description="Viral/trending playlist with daily updates"
            ),
            PlaylistType.GENRE_FOCUSED: PlaylistConfig(
                name=name, spotify_id=spotify_id, playlist_type=playlist_type,
                expected_size=75, update_frequency="weekly",
                max_change_threshold=0.25, min_change_threshold=0.05,
                description="Genre-focused playlist with moderate changes"
            ),
            PlaylistType.DISCOVERY: PlaylistConfig(
                name=name, spotify_id=spotify_id, playlist_type=playlist_type,
                expected_size=30, update_frequency="weekly",
                max_change_threshold=1.0, min_change_threshold=0.8,
                description="Personal discovery playlist with complete refresh"
            ),
            PlaylistType.UNKNOWN: PlaylistConfig(
                name=name, spotify_id=spotify_id, playlist_type=playlist_type,
                expected_size=50, update_frequency="weekly",
                max_change_threshold=0.5, min_change_threshold=0.1,
                description="Unknown playlist type - default settings"
            )
        }
        
        return config_templates[playlist_type]

class ChangeDetector:
    """Detect and analyze changes between playlist snapshots"""
    
    def __init__(self, db_name: str = "data/music_industry_production.db"):
        self.db_name = db_name
    
    def create_connection(self):
        """Create database connection"""
        try:
            conn = sqlite3.connect(self.db_name, timeout=20)
            conn.execute("PRAGMA foreign_keys = ON")
            return conn
        except sqlite3.Error as e:
            logger.error(f"Database connection failed: {e}")
            return None
    
    def get_playlist_snapshots(self, playlist_id: int, limit: int = 2) -> List[Tuple]:
        """Get recent snapshots for a playlist"""
        conn = self.create_connection()
        if not conn:
            return []
        
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT ps.id, ps.snapshot_date, ps.track_count, ss.session_name
                FROM playlist_snapshots ps
                JOIN scrape_sessions ss ON ps.scrape_session_id = ss.id
                WHERE ps.playlist_id = ?
                ORDER BY ps.id DESC
                LIMIT ?
            """, (playlist_id, limit))
            return cursor.fetchall()
        finally:
            conn.close()
    
    def get_snapshot_songs(self, snapshot_id: int) -> List[Tuple]:
        """Get songs for a specific snapshot"""
        conn = self.create_connection()
        if not conn:
            return []
        
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT psh.song_id, psh.position, s.title, s.artist_name
                FROM playlist_songs_history psh
                JOIN songs s ON psh.song_id = s.id
                WHERE psh.playlist_snapshot_id = ?
                ORDER BY psh.position
            """, (snapshot_id,))
            return cursor.fetchall()
        finally:
            conn.close()
    
    def analyze_changes(self, playlist_id: int, config: PlaylistConfig) -> Optional[ChangeDetectionResult]:
        """Analyze changes between the two most recent snapshots"""
        snapshots = self.get_playlist_snapshots(playlist_id, 2)
        
        if len(snapshots) < 2:
            logger.info(f"Not enough snapshots for playlist {playlist_id} to analyze changes")
            return None
        
        current_snapshot = snapshots[0]  # Most recent
        previous_snapshot = snapshots[1]  # Previous
        
        # Get songs for both snapshots
        current_songs = {song[0]: song for song in self.get_snapshot_songs(current_snapshot[0])}
        previous_songs = {song[0]: song for song in self.get_snapshot_songs(previous_snapshot[0])}
        
        # Calculate changes
        current_song_ids = set(current_songs.keys())
        previous_song_ids = set(previous_songs.keys())
        
        added_songs = current_song_ids - previous_song_ids
        removed_songs = previous_song_ids - current_song_ids
        kept_songs = current_song_ids & previous_song_ids
        
        # Count position changes
        position_changes = 0
        for song_id in kept_songs:
            old_pos = previous_songs[song_id][1]  # position
            new_pos = current_songs[song_id][1]   # position
            if old_pos != new_pos:
                position_changes += 1
        
        # Calculate change percentage
        total_songs = max(len(current_songs), len(previous_songs))
        if total_songs == 0:
            total_change_percentage = 0.0
        else:
            total_change_percentage = (len(added_songs) + len(removed_songs)) / total_songs
        
        # Determine if this is an anomaly
        is_anomaly = (
            total_change_percentage > config.max_change_threshold or
            total_change_percentage < config.min_change_threshold
        )
        
        # Create summary
        change_summary = f"Added {len(added_songs)}, removed {len(removed_songs)}, moved {position_changes}"
        
        result = ChangeDetectionResult(
            playlist_id=playlist_id,
            songs_added=len(added_songs),
            songs_removed=len(removed_songs),
            songs_moved=position_changes,
            total_change_percentage=total_change_percentage,
            is_anomaly=is_anomaly,
            change_summary=change_summary
        )
        
        logger.info(f"Change analysis for playlist {playlist_id}: {change_summary} ({total_change_percentage:.1%})")
        
        return result

class EnhancedTimeSeriesManager:
    """Enhanced manager that adds smart categorization and change detection"""
    
    def __init__(self, db_name: str = "data/music_industry_production.db"):
        self.db_name = db_name
        self.change_detector = ChangeDetector(db_name)
        self.scraper = TimeSeriesPlaylistScraper()
        self.playlist_configs: Dict[str, PlaylistConfig] = {}
    
    def create_connection(self):
        """Create database connection"""
        try:
            conn = sqlite3.connect(self.db_name, timeout=20)
            conn.execute("PRAGMA foreign_keys = ON")
            return conn
        except sqlite3.Error as e:
            logger.error(f"Database connection failed: {e}")
            return None
    
    def add_playlist_metadata_table(self):
        """Add table to store playlist configuration and metadata"""
        conn = self.create_connection()
        if not conn:
            return False
        
        try:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS playlist_metadata (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    playlist_id INTEGER NOT NULL,
                    playlist_type TEXT NOT NULL,
                    expected_size INTEGER,
                    update_frequency TEXT,
                    max_change_threshold REAL,
                    min_change_threshold REAL,
                    description TEXT,
                    last_analyzed TIMESTAMP,
                    total_scrapes INTEGER DEFAULT 0,
                    avg_change_rate REAL DEFAULT 0.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (playlist_id) REFERENCES playlists (id) ON DELETE CASCADE,
                    UNIQUE(playlist_id)
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS change_detection_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    playlist_id INTEGER NOT NULL,
                    snapshot_id INTEGER NOT NULL,
                    songs_added INTEGER,
                    songs_removed INTEGER,
                    songs_moved INTEGER,
                    change_percentage REAL,
                    is_anomaly BOOLEAN,
                    change_summary TEXT,
                    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (playlist_id) REFERENCES playlists (id) ON DELETE CASCADE,
                    FOREIGN KEY (snapshot_id) REFERENCES playlist_snapshots (id) ON DELETE CASCADE
                )
            """)
            
            conn.commit()
            logger.info("✅ Added playlist metadata and change detection tables")
            return True
            
        except Exception as e:
            logger.error(f"Error adding metadata tables: {e}")
            return False
        finally:
            conn.close()
    
    def register_playlist(self, playlist_url: str, custom_config: Optional[PlaylistConfig] = None) -> bool:
        """Register a playlist with automatic categorization"""
        # Extract playlist ID from URL
        playlist_id = playlist_url.split("/")[-1].split("?")[0]
        
        # Get playlist info from Spotify
        playlist_info = self.scraper.get_playlist_info(playlist_id)
        if not playlist_info:
            logger.error(f"Could not get info for playlist: {playlist_url}")
            return False
        
        # Create or use custom configuration
        if custom_config:
            config = custom_config
        else:
            config = PlaylistCategorizer.get_default_config(
                playlist_info['name'], 
                playlist_info['spotify_id']
            )
        
        # Store configuration
        self.playlist_configs[playlist_id] = config
        
        # Save to database
        conn = self.create_connection()
        if not conn:
            return False
        
        try:
            # Ensure playlist exists in main table
            db_playlist_id = self.scraper.db_manager.get_or_create_playlist(playlist_info, conn)
            
            # Insert/update metadata
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO playlist_metadata 
                (playlist_id, playlist_type, expected_size, update_frequency,
                 max_change_threshold, min_change_threshold, description, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                db_playlist_id, config.playlist_type.value, config.expected_size,
                config.update_frequency, config.max_change_threshold,
                config.min_change_threshold, config.description, datetime.now()
            ))
            
            conn.commit()
            logger.info(f"✅ Registered playlist: {config.name} (Type: {config.playlist_type.value})")
            return True
            
        except Exception as e:
            logger.error(f"Error registering playlist: {e}")
            return False
        finally:
            conn.close()
    
    def scrape_with_analysis(self, playlist_urls: List[str], session_name: str) -> Dict:
        """Scrape playlists and perform change analysis"""
        logger.info(f"🚀 Starting enhanced scrape: {session_name}")
        
        # Perform the regular time-series scrape
        scrape_results = self.scraper.scrape_playlists_timeseries(playlist_urls, session_name)
        
        # Perform change analysis for each playlist
        analysis_results = []
        
        conn = self.create_connection()
        if not conn:
            return scrape_results
        
        try:
            cursor = conn.cursor()
            
            for url in playlist_urls:
                playlist_id = url.split("/")[-1].split("?")[0]
                
                # Get database playlist ID
                cursor.execute("SELECT id FROM playlists WHERE spotify_id = ?", (playlist_id,))
                result = cursor.fetchone()
                if not result:
                    continue
                
                db_playlist_id = result[0]
                
                # Get configuration
                if playlist_id in self.playlist_configs:
                    config = self.playlist_configs[playlist_id]
                else:
                    # Get from database or create default
                    cursor.execute("SELECT * FROM playlist_metadata WHERE playlist_id = ?", (db_playlist_id,))
                    metadata = cursor.fetchone()
                    if metadata:
                        config = PlaylistConfig(
                            name="", spotify_id=playlist_id,
                            playlist_type=PlaylistType(metadata[2]),
                            expected_size=metadata[3],
                            update_frequency=metadata[4],
                            max_change_threshold=metadata[5],
                            min_change_threshold=metadata[6],
                            description=metadata[7] or ""
                        )
                    else:
                        # Create default config
                        cursor.execute("SELECT name FROM playlists WHERE id = ?", (db_playlist_id,))
                        name = cursor.fetchone()[0]
                        config = PlaylistCategorizer.get_default_config(name, playlist_id)
                
                # Analyze changes
                change_result = self.change_detector.analyze_changes(db_playlist_id, config)
                if change_result:
                    analysis_results.append(change_result)
                    
                    # Log the change detection
                    cursor.execute("""
                        INSERT INTO change_detection_log 
                        (playlist_id, snapshot_id, songs_added, songs_removed, songs_moved,
                         change_percentage, is_anomaly, change_summary)
                        VALUES (?, 
                                (SELECT id FROM playlist_snapshots 
                                 WHERE playlist_id = ? 
                                 ORDER BY snapshot_date DESC LIMIT 1),
                                ?, ?, ?, ?, ?, ?)
                    """, (
                        db_playlist_id, db_playlist_id,
                        change_result.songs_added, change_result.songs_removed,
                        change_result.songs_moved, change_result.total_change_percentage,
                        change_result.is_anomaly, change_result.change_summary
                    ))
                    
                    # Update playlist metadata
                    cursor.execute("""
                        UPDATE playlist_metadata 
                        SET total_scrapes = total_scrapes + 1,
                            last_analyzed = ?,
                            updated_at = ?
                        WHERE playlist_id = ?
                    """, (datetime.now(), datetime.now(), db_playlist_id))
            
            conn.commit()
            
        except Exception as e:
            logger.error(f"Error during change analysis: {e}")
        finally:
            conn.close()
        
        # Add analysis results to scrape results
        scrape_results['change_analysis'] = [
            {
                'playlist_id': r.playlist_id,
                'songs_added': r.songs_added,
                'songs_removed': r.songs_removed,
                'change_percentage': r.total_change_percentage,
                'is_anomaly': r.is_anomaly,
                'summary': r.change_summary
            }
            for r in analysis_results
        ]
        
        # Print summary
        print(f"\n📊 CHANGE ANALYSIS SUMMARY")
        print("=" * 50)
        for result in analysis_results:
            status = "⚠️ ANOMALY" if result.is_anomaly else "✅ NORMAL"
            print(f"{status} Playlist {result.playlist_id}: {result.change_summary} ({result.total_change_percentage:.1%})")
        
        return scrape_results
    
    def get_playlist_analytics(self, days: int = 30) -> Dict:
        """Get analytics for all playlists over the specified period"""
        conn = self.create_connection()
        if not conn:
            return {}
        
        try:
            cursor = conn.cursor()
            
            # Get change patterns
            cursor.execute("""
                SELECT 
                    p.name,
                    pm.playlist_type,
                    COUNT(cdl.id) as total_changes,
                    AVG(cdl.change_percentage) as avg_change_rate,
                    SUM(CASE WHEN cdl.is_anomaly THEN 1 ELSE 0 END) as anomalies
                FROM playlists p
                JOIN playlist_metadata pm ON p.id = pm.playlist_id
                LEFT JOIN change_detection_log cdl ON p.id = cdl.playlist_id
                WHERE cdl.detected_at >= date('now', '-{} days')
                GROUP BY p.id, p.name, pm.playlist_type
                ORDER BY avg_change_rate DESC
            """.format(days))
            
            analytics = {
                'period_days': days,
                'playlist_analytics': [],
                'summary': {
                    'total_playlists': 0,
                    'total_anomalies': 0,
                    'avg_change_rate': 0.0
                }
            }
            
            total_anomalies = 0
            total_change_rates = []
            
            for row in cursor.fetchall():
                playlist_data = {
                    'name': row[0],
                    'type': row[1],
                    'total_changes': row[2],
                    'avg_change_rate': row[3] or 0.0,
                    'anomalies': row[4]
                }
                analytics['playlist_analytics'].append(playlist_data)
                total_anomalies += row[4]
                if row[3]:
                    total_change_rates.append(row[3])
            
            analytics['summary']['total_playlists'] = len(analytics['playlist_analytics'])
            analytics['summary']['total_anomalies'] = total_anomalies
            analytics['summary']['avg_change_rate'] = sum(total_change_rates) / len(total_change_rates) if total_change_rates else 0.0
            
            return analytics
            
        except Exception as e:
            logger.error(f"Error getting analytics: {e}")
            return {}
        finally:
            conn.close()

def main():
    """Demo of the enhanced framework"""
    print("🎵 ENHANCED TIME-SERIES PLAYLIST FRAMEWORK")
    print("=" * 60)
    
    # Initialize enhanced manager
    manager = EnhancedTimeSeriesManager()
    
    # Add metadata tables
    print("📊 Setting up enhanced tables...")
    manager.add_playlist_metadata_table()
    
    # Example: Register some playlists with different configurations
    sample_playlists = [
        "https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M",  # Today's Top Hits
        "https://open.spotify.com/playlist/37i9dQZF1DX0XUsuxWHRQd",  # New Music Friday
    ]
    
    print("\n🏷️ Registering playlists...")
    for url in sample_playlists:
        manager.register_playlist(url)
    
    print("\n✅ Enhanced framework ready!")
    print("\nNext steps:")
    print("1. Run: manager.scrape_with_analysis(playlist_urls, 'Test Session')")
    print("2. Check: manager.get_playlist_analytics()")

if __name__ == "__main__":
    main()