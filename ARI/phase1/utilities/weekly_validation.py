#!/usr/bin/env python3
"""
Weekly Phase 1 Validation - New Songs Report
Generates a report of new songs added since the last extraction run
"""

import os
import sys
import sqlite3
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
from pathlib import Path

# Add project root to path  
ari_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ari_root)

try:
    from core.config.database_config import DATABASE_PATH
except ImportError:
    # Fallback to default database path
    DATABASE_PATH = os.path.join(ari_root, 'data', 'music_industry_production.db')

# Ensure we're using the correct database path
if not os.path.exists(DATABASE_PATH):
    DATABASE_PATH = os.path.join(ari_root, 'data', 'music_industry_production.db')

class WeeklyValidator:
    """Validates Phase 1 weekly extraction results"""
    
    def __init__(self):
        self.db_path = DATABASE_PATH
        
    def get_database_connection(self) -> sqlite3.Connection:
        """Get database connection"""
        if not os.path.exists(self.db_path):
            raise FileNotFoundError(f"Database not found: {self.db_path}")
        
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def get_latest_extraction_date(self) -> str:
        """Get the date of the most recent extraction session"""
        conn = self.get_database_connection()
        try:
            cursor = conn.execute("""
                SELECT MAX(ps.created_at) as latest_date
                FROM playlist_snapshots ps
                JOIN scrape_sessions ss ON ps.scrape_session_id = ss.id
                WHERE ss.session_name LIKE 'Phase1_Revolutionary_%'
            """)
            result = cursor.fetchone()
            return result['latest_date'] if result['latest_date'] else None
        finally:
            conn.close()
    
    def get_previous_extraction_date(self) -> str:
        """Get the date of the previous distinct extraction session"""
        conn = self.get_database_connection()
        try:
            # Get distinct extraction dates and find the previous one
            cursor = conn.execute("""
                SELECT DISTINCT DATE(ps.created_at) as extraction_date,
                       MIN(ps.created_at) as first_snapshot
                FROM playlist_snapshots ps
                JOIN scrape_sessions ss ON ps.scrape_session_id = ss.id
                WHERE ss.session_name LIKE 'Phase1_Revolutionary_%'
                GROUP BY DATE(ps.created_at)
                ORDER BY extraction_date DESC
                LIMIT 2
            """)
            results = cursor.fetchall()
            return results[1]['first_snapshot'] if len(results) > 1 else None
        finally:
            conn.close()
    
    def get_new_songs_since_date(self, since_date: str) -> List[Dict]:
        """Get all songs added since the specified date"""
        conn = self.get_database_connection()
        try:
            cursor = conn.execute("""
                SELECT 
                    s.title,
                    s.artist_name,
                    s.spotify_id,
                    s.created_at,
                    GROUP_CONCAT(DISTINCT p.name) as playlists
                FROM songs s
                JOIN playlist_songs_history psh ON s.id = psh.song_id
                JOIN playlist_snapshots ps ON psh.playlist_snapshot_id = ps.id
                JOIN playlists p ON ps.playlist_id = p.id
                WHERE s.created_at > ?
                GROUP BY s.id, s.title, s.artist_name, s.spotify_id, s.created_at
                ORDER BY s.created_at DESC, s.title
            """, (since_date,))
            
            results = []
            for row in cursor.fetchall():
                results.append({
                    'title': row['title'],
                    'artist': row['artist_name'],
                    'spotify_id': row['spotify_id'],
                    'created_at': row['created_at'],
                    'playlists': row['playlists'].split(',') if row['playlists'] else []
                })
            return results
        finally:
            conn.close()
    
    def get_new_music_friday_songs(self, since_date: str) -> List[Dict]:
        """Get songs specifically from New Music Friday playlist"""
        conn = self.get_database_connection()
        try:
            cursor = conn.execute("""
                SELECT 
                    s.title,
                    s.artist_name,
                    s.spotify_id,
                    s.created_at,
                    psh.position,
                    ps.snapshot_date
                FROM songs s
                JOIN playlist_songs_history psh ON s.id = psh.song_id
                JOIN playlist_snapshots ps ON psh.playlist_snapshot_id = ps.id
                JOIN playlists p ON ps.playlist_id = p.id
                WHERE p.name = 'New Music Friday'
                AND s.created_at > ?
                ORDER BY ps.snapshot_date DESC, psh.position
            """, (since_date,))
            
            results = []
            for row in cursor.fetchall():
                results.append({
                    'title': row['title'],
                    'artist': row['artist_name'],
                    'spotify_id': row['spotify_id'],
                    'created_at': row['created_at'],
                    'position': row['position'],
                    'snapshot_date': row['snapshot_date']
                })
            return results
        finally:
            conn.close()
    
    def get_playlist_snapshot_stats(self) -> List[Dict]:
        """Get snapshot statistics for key weekly playlists"""
        conn = self.get_database_connection()
        try:
            cursor = conn.execute("""
                SELECT 
                    p.name,
                    COUNT(ps.id) as total_snapshots,
                    MIN(ps.snapshot_date) as first_capture,
                    MAX(ps.snapshot_date) as last_capture,
                    MAX(ps.created_at) as latest_created
                FROM playlist_snapshots ps
                JOIN playlists p ON ps.playlist_id = p.id
                JOIN scrape_sessions ss ON ps.scrape_session_id = ss.id
                WHERE ss.session_name LIKE 'Phase1_%'
                AND p.name IN ('New Music Friday', 'Billboard Hot 100', 'RapCaviar', 
                              'Today''s Top Hits', 'Hot Country', 'Pop Rising')
                GROUP BY p.name
                ORDER BY p.name
            """)
            
            results = []
            for row in cursor.fetchall():
                results.append({
                    'playlist': row['name'],
                    'total_snapshots': row['total_snapshots'],
                    'first_capture': row['first_capture'],
                    'last_capture': row['last_capture'],
                    'latest_created': row['latest_created']
                })
            return results
        finally:
            conn.close()
    
    def generate_weekly_new_songs_report(self) -> Dict:
        """Generate comprehensive new songs report"""
        print("🔍 GENERATING WEEKLY NEW SONGS REPORT")
        print("=" * 60)
        
        # Get extraction dates
        latest_date = self.get_latest_extraction_date()
        previous_date = self.get_previous_extraction_date()
        
        if not latest_date:
            print("❌ No extraction sessions found!")
            return {'error': 'No extraction sessions found'}
        
        print(f"📅 Latest extraction: {latest_date}")
        print(f"📅 Previous extraction: {previous_date or 'None (first run)'}")
        
        # Use previous date as comparison point, or 7 days ago if no previous
        since_date = previous_date
        if not since_date:
            # First run - look at last 7 days
            week_ago = datetime.now() - timedelta(days=7)
            since_date = week_ago.strftime('%Y-%m-%d %H:%M:%S')
        
        print(f"🎯 Looking for new songs since: {since_date}")
        print()
        
        # Get all new songs
        all_new_songs = self.get_new_songs_since_date(since_date)
        nmf_new_songs = self.get_new_music_friday_songs(since_date)
        playlist_stats = self.get_playlist_snapshot_stats()
        
        # Generate report
        report = {
            'latest_extraction': latest_date,
            'previous_extraction': previous_date,
            'comparison_date': since_date,
            'total_new_songs': len(all_new_songs),
            'nmf_new_songs': len(nmf_new_songs),
            'all_new_songs': all_new_songs,
            'nmf_songs': nmf_new_songs,
            'playlist_stats': playlist_stats
        }
        
        # Print summary
        print("📊 NEW SONGS SUMMARY")
        print("-" * 30)
        print(f"🆕 Total new songs added: {len(all_new_songs)}")
        print(f"🎵 New Music Friday new songs: {len(nmf_new_songs)}")
        print()
        
        # Show playlist snapshot statistics
        print("📊 PLAYLIST SNAPSHOT STATISTICS")
        print("-" * 50)
        for stat in playlist_stats:
            days_since = (datetime.now() - datetime.fromisoformat(stat['latest_created'].replace('Z', '+00:00').replace('+00:00', ''))).days
            freshness = "🟢 Fresh" if days_since <= 7 else "🟡 Aging" if days_since <= 14 else "🔴 Stale"
            print(f"   📋 {stat['playlist']}")
            print(f"      📊 Total snapshots: {stat['total_snapshots']}")
            print(f"      📅 Latest: {stat['last_capture']} ({freshness})")
            print(f"      📈 Range: {stat['first_capture']} → {stat['last_capture']}")
        print()
        
        # Show New Music Friday songs (first 20)
        if nmf_new_songs:
            print("🎵 NEW MUSIC FRIDAY - NEW ADDITIONS:")
            print("-" * 50)
            for i, song in enumerate(nmf_new_songs[:20], 1):
                print(f"   {i:2d}. {song['title']} - {song['artist']}")
                if i == 20 and len(nmf_new_songs) > 20:
                    print(f"   ... and {len(nmf_new_songs) - 20} more")
            print()
        
        # Show top new songs from other playlists (first 15)
        other_new_songs = [s for s in all_new_songs if 'New Music Friday' not in s['playlists']]
        if other_new_songs:
            print("📈 OTHER NEW ADDITIONS (Charts, Viral, etc.):")
            print("-" * 50)
            for i, song in enumerate(other_new_songs[:15], 1):
                playlist_list = ', '.join(song['playlists'][:3])  # Show first 3 playlists
                if len(song['playlists']) > 3:
                    playlist_list += f" (+{len(song['playlists'])-3} more)"
                print(f"   {i:2d}. {song['title']} - {song['artist']}")
                print(f"       📋 Found in: {playlist_list}")
                if i == 15 and len(other_new_songs) > 15:
                    print(f"   ... and {len(other_new_songs) - 15} more")
            print()
        
        return report
    
    def validate_weekly_extraction(self) -> bool:
        """Run complete weekly validation and return success status"""
        try:
            report = self.generate_weekly_new_songs_report()
            
            if 'error' in report:
                return False
            
            # Validation criteria
            total_new = report['total_new_songs']
            nmf_new = report['nmf_new_songs']
            
            print("✅ VALIDATION RESULTS:")
            print("-" * 30)
            
            # Check 1: Total new songs (expect at least 50 per week)
            if total_new >= 50:
                print(f"✅ Total new songs: {total_new} (Good - expecting 50+)")
            elif total_new >= 20:
                print(f"⚠️  Total new songs: {total_new} (Low but acceptable)")
            else:
                print(f"❌ Total new songs: {total_new} (Too low - check system)")
            
            # Check 2: New Music Friday songs (expect at least 30 new)
            if nmf_new >= 30:
                print(f"✅ New Music Friday: {nmf_new} new songs (Good)")
            elif nmf_new >= 10:
                print(f"⚠️  New Music Friday: {nmf_new} new songs (Low but acceptable)")
            else:
                print(f"❌ New Music Friday: {nmf_new} new songs (Too low - check extraction)")
            
            # Overall validation
            success = total_new >= 20 and nmf_new >= 10
            
            print()
            if success:
                print("🎉 WEEKLY VALIDATION: ✅ PASSED")
                print("   Phase 1 is working correctly!")
            else:
                print("⚠️  WEEKLY VALIDATION: ❌ NEEDS ATTENTION")
                print("   Phase 1 may need investigation")
            
            return success
            
        except Exception as e:
            print(f"❌ Validation error: {e}")
            import traceback
            traceback.print_exc()
            return False

def main():
    """Main validation function"""
    validator = WeeklyValidator()
    success = validator.validate_weekly_extraction()
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()
