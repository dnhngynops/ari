#!/usr/bin/env python3
"""
CHARTS Folder Cleanup Script - Remove Duplicate Data
Safely removes duplicate CHARTS playlist data to prepare for clean re-extraction
"""

import os
import sys
import sqlite3
from datetime import datetime
from pathlib import Path

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ari_root = os.path.join(project_root, 'ARI')
sys.path.insert(0, ari_root)

from core.config.database_config import DATABASE_PATH

class ChartsDataCleaner:
    """Clean up duplicate CHARTS playlist data"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or DATABASE_PATH
        self.cleanup_stats = {
            'snapshots_removed': 0,
            'songs_removed': 0,
            'relationships_removed': 0,
            'playlists_removed': 0,
            'sessions_removed': 0
        }
    
    def create_connection(self) -> sqlite3.Connection:
        """Create database connection"""
        conn = sqlite3.connect(self.db_path, timeout=30)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn
    
    def analyze_current_state(self):
        """Analyze current duplicate state"""
        print("🔍 ANALYZING CURRENT DUPLICATE STATE")
        print("=" * 50)
        
        conn = self.create_connection()
        cursor = conn.cursor()
        
        # Find duplicate playlists
        cursor.execute("""
            SELECT name, COUNT(*) as count, GROUP_CONCAT(id) as ids, GROUP_CONCAT(spotify_id) as spotify_ids
            FROM playlists 
            WHERE name LIKE '%Top 50%' OR name LIKE '%Viral 50%' OR name LIKE '%Billboard%' 
               OR name LIKE '%Today%Top%' OR name LIKE '%Viral Hits%'
            GROUP BY name
            HAVING COUNT(*) > 1
            ORDER BY name
        """)
        
        duplicates = cursor.fetchall()
        print(f"📋 Found {len(duplicates)} sets of duplicate playlists:")
        
        for name, count, ids, spotify_ids in duplicates:
            print(f"   • {name}: {count} copies (IDs: {ids})")
            print(f"     Spotify IDs: {spotify_ids}")
        
        # Count placeholder songs
        cursor.execute("SELECT COUNT(*) FROM songs WHERE spotify_id LIKE 'top50_%'")
        placeholder_songs = cursor.fetchone()[0]
        print(f"\n🎵 Songs with placeholder IDs: {placeholder_songs}")
        
        # Count total songs
        cursor.execute("SELECT COUNT(*) FROM songs")
        total_songs = cursor.fetchone()[0]
        print(f"📊 Total songs in database: {total_songs}")
        
        conn.close()
        return duplicates, placeholder_songs, total_songs
    
    def identify_charts_playlists_to_remove(self):
        """Remove ALL CHARTS playlists for clean re-extraction"""
        conn = self.create_connection()
        cursor = conn.cursor()
        
        # Get ALL CHARTS playlists - we'll remove everything and start fresh
        cursor.execute("""
            SELECT id, name, spotify_id, created_at
            FROM playlists 
            WHERE name LIKE '%Top 50%' OR name LIKE '%Viral 50%' OR name LIKE '%Billboard%' 
               OR name LIKE '%Today%Top%' OR name LIKE '%Viral Hits%'
            ORDER BY name, id
        """)
        
        playlists = cursor.fetchall()
        
        print("\n🎯 REMOVING ALL CHARTS PLAYLISTS FOR CLEAN RE-EXTRACTION:")
        print("-" * 60)
        print("🧹 Strategy: Remove ALL CHARTS data and re-extract with fixed parser")
        print("-" * 60)
        
        playlists_to_remove = []
        
        for id, name, spotify_id, created_at in playlists:
            playlist_type = "Editorial" if spotify_id.startswith('37i9dQZ') else "Personal"
            print(f"❌ REMOVE: {name} (ID: {id}) - {playlist_type} playlist")
            print(f"   Spotify ID: {spotify_id}")
            playlists_to_remove.append(id)
        
        print(f"\n📊 Total CHARTS playlists to remove: {len(playlists_to_remove)}")
        print("✨ After cleanup, we'll re-extract all CHARTS with editorial URLs and fixed parser")
        
        conn.close()
        return playlists_to_remove
    
    def remove_playlist_data(self, playlist_ids: list):
        """Remove all data associated with specified playlists"""
        if not playlist_ids:
            print("📋 No playlists to remove")
            return
        
        conn = self.create_connection()
        cursor = conn.cursor()
        
        playlist_ids_str = ','.join(map(str, playlist_ids))
        
        print(f"\n🗑️  REMOVING DATA FOR PLAYLIST IDs: {playlist_ids_str}")
        print("-" * 50)
        
        try:
            # Step 1: Get snapshot IDs to remove
            cursor.execute(f"""
                SELECT id FROM playlist_snapshots 
                WHERE playlist_id IN ({playlist_ids_str})
            """)
            snapshot_ids = [row[0] for row in cursor.fetchall()]
            
            if snapshot_ids:
                snapshot_ids_str = ','.join(map(str, snapshot_ids))
                print(f"📸 Found {len(snapshot_ids)} snapshots to remove")
                
                # Step 2: Remove playlist_songs_history entries
                cursor.execute(f"""
                    DELETE FROM playlist_songs_history 
                    WHERE playlist_snapshot_id IN ({snapshot_ids_str})
                """)
                relationships_removed = cursor.rowcount
                self.cleanup_stats['relationships_removed'] += relationships_removed
                print(f"🔗 Removed {relationships_removed} song-playlist relationships")
                
                # Step 3: Remove playlist snapshots
                cursor.execute(f"""
                    DELETE FROM playlist_snapshots 
                    WHERE id IN ({snapshot_ids_str})
                """)
                snapshots_removed = cursor.rowcount
                self.cleanup_stats['snapshots_removed'] += snapshots_removed
                print(f"📸 Removed {snapshots_removed} playlist snapshots")
            
            # Step 4: Remove the playlists themselves
            cursor.execute(f"""
                DELETE FROM playlists 
                WHERE id IN ({playlist_ids_str})
            """)
            playlists_removed = cursor.rowcount
            self.cleanup_stats['playlists_removed'] += playlists_removed
            print(f"📋 Removed {playlists_removed} duplicate playlists")
            
            conn.commit()
            print("✅ Playlist data removal completed")
            
        except sqlite3.Error as e:
            print(f"❌ Error removing playlist data: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    def remove_all_placeholder_songs(self):
        """Remove ALL songs with placeholder IDs since we're starting fresh"""
        conn = self.create_connection()
        cursor = conn.cursor()
        
        print(f"\n🎵 REMOVING ALL PLACEHOLDER SONGS")
        print("-" * 40)
        print("🧹 Strategy: Remove all placeholder songs for completely clean re-extraction")
        
        try:
            # Find ALL placeholder songs 
            cursor.execute("""
                SELECT s.id, s.title, s.artist_name, s.spotify_id 
                FROM songs s
                WHERE s.spotify_id LIKE 'top50_%'
            """)
            
            placeholder_songs = cursor.fetchall()
            
            if placeholder_songs:
                print(f"🎵 Found {len(placeholder_songs)} placeholder songs to remove")
                
                # Remove ALL placeholder songs
                song_ids_to_remove = [str(song[0]) for song in placeholder_songs]
                song_ids_str = ','.join(song_ids_to_remove)
                
                cursor.execute(f"DELETE FROM songs WHERE id IN ({song_ids_str})")
                songs_removed = cursor.rowcount
                self.cleanup_stats['songs_removed'] += songs_removed
                
                print(f"🗑️  Removed {songs_removed} placeholder songs")
                
                # Show some examples
                print("📋 Examples of removed songs:")
                for song in placeholder_songs[:5]:
                    print(f"   • {song[1]} by {song[2]} (ID: {song[3]})")
                if len(placeholder_songs) > 5:
                    print(f"   ... and {len(placeholder_songs) - 5} more")
            else:
                print("✅ No placeholder songs found")
            
            conn.commit()
            
        except sqlite3.Error as e:
            print(f"❌ Error removing placeholder songs: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    def remove_duplicate_scrape_sessions(self):
        """Remove scrape sessions that created the duplicate data"""
        conn = self.create_connection()
        cursor = conn.cursor()
        
        print(f"\n🗑️  REMOVING DUPLICATE SCRAPE SESSIONS")
        print("-" * 40)
        
        try:
            # Find sessions that created the fixed playlists (likely recent)
            cursor.execute("""
                SELECT id, session_name, scrape_date
                FROM scrape_sessions 
                WHERE session_name LIKE '%Revolutionary%'
                AND scrape_date >= '2025-08-01'
                ORDER BY id DESC
                LIMIT 10
            """)
            
            recent_sessions = cursor.fetchall()
            
            if recent_sessions:
                print(f"📅 Found {len(recent_sessions)} recent Revolutionary sessions:")
                
                session_ids_to_remove = []
                for session_id, session_name, scrape_date in recent_sessions:
                    print(f"   • ID {session_id}: {session_name} ({scrape_date})")
                    
                    # Check if this session has any remaining snapshots
                    cursor.execute("""
                        SELECT COUNT(*) FROM playlist_snapshots 
                        WHERE scrape_session_id = ?
                    """, (session_id,))
                    
                    remaining_snapshots = cursor.fetchone()[0]
                    if remaining_snapshots == 0:
                        session_ids_to_remove.append(session_id)
                        print(f"     ❌ Will remove (no remaining snapshots)")
                    else:
                        print(f"     ✅ Will keep ({remaining_snapshots} snapshots remain)")
                
                if session_ids_to_remove:
                    session_ids_str = ','.join(map(str, session_ids_to_remove))
                    cursor.execute(f"""
                        DELETE FROM scrape_sessions 
                        WHERE id IN ({session_ids_str})
                    """)
                    sessions_removed = cursor.rowcount
                    self.cleanup_stats['sessions_removed'] += sessions_removed
                    print(f"🗑️  Removed {sessions_removed} orphaned scrape sessions")
                else:
                    print("✅ No sessions to remove")
            else:
                print("✅ No recent Revolutionary sessions found")
            
            conn.commit()
            
        except sqlite3.Error as e:
            print(f"❌ Error removing scrape sessions: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    def verify_cleanup_results(self):
        """Verify the cleanup was successful"""
        print(f"\n🔍 VERIFYING CLEANUP RESULTS")
        print("=" * 40)
        
        conn = self.create_connection()
        cursor = conn.cursor()
        
        # Check for remaining duplicates
        cursor.execute("""
            SELECT name, COUNT(*) as count
            FROM playlists 
            WHERE name LIKE '%Top 50%' OR name LIKE '%Viral 50%' OR name LIKE '%Billboard%' 
               OR name LIKE '%Today%Top%' OR name LIKE '%Viral Hits%'
            GROUP BY name
            HAVING COUNT(*) > 1
        """)
        
        remaining_duplicates = cursor.fetchall()
        
        if remaining_duplicates:
            print(f"⚠️  WARNING: {len(remaining_duplicates)} duplicate sets still exist:")
            for name, count in remaining_duplicates:
                print(f"   • {name}: {count} copies")
        else:
            print("✅ No duplicate CHARTS playlists remain")
        
        # Check placeholder songs
        cursor.execute("SELECT COUNT(*) FROM songs WHERE spotify_id LIKE 'top50_%'")
        remaining_placeholder = cursor.fetchone()[0]
        print(f"🎵 Remaining placeholder songs: {remaining_placeholder}")
        
        # Final counts
        cursor.execute("SELECT COUNT(*) FROM songs")
        final_songs = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM playlists WHERE name LIKE '%Top 50%' OR name LIKE '%Viral 50%' OR name LIKE '%Billboard%' OR name LIKE '%Today%Top%' OR name LIKE '%Viral Hits%'")
        final_charts_playlists = cursor.fetchone()[0]
        
        print(f"📊 Final song count: {final_songs}")
        print(f"📋 Final CHARTS playlists: {final_charts_playlists}")
        
        conn.close()
        
        return remaining_duplicates, remaining_placeholder, final_songs
    
    def display_cleanup_summary(self):
        """Display comprehensive cleanup summary"""
        print(f"\n🎉 CLEANUP SUMMARY")
        print("=" * 30)
        print(f"📋 Playlists removed: {self.cleanup_stats['playlists_removed']}")
        print(f"📸 Snapshots removed: {self.cleanup_stats['snapshots_removed']}")
        print(f"🔗 Relationships removed: {self.cleanup_stats['relationships_removed']}")
        print(f"🎵 Songs removed: {self.cleanup_stats['songs_removed']}")
        print(f"📅 Sessions removed: {self.cleanup_stats['sessions_removed']}")
    
    def run_complete_cleanup(self):
        """Run the complete cleanup process"""
        print("🧹 CHARTS FOLDER COMPLETE DATA CLEANUP")
        print("=" * 50)
        print("🎯 GOAL: Remove ALL CHARTS data for completely clean re-extraction")
        print("🎯 STRATEGY: Start fresh with editorial URLs and fixed parser")
        print("=" * 50)
        
        # Step 1: Analyze current state
        duplicates, placeholder_songs, total_songs = self.analyze_current_state()
        
        if not duplicates and placeholder_songs == 0:
            print("\n✅ No cleanup needed - data is already clean!")
            return
        
        # Step 2: Identify playlists to remove
        playlists_to_remove = self.identify_charts_playlists_to_remove()
        
        if not playlists_to_remove:
            print("\n✅ No duplicate playlists to remove")
        else:
            # Step 3: Remove playlist data
            self.remove_playlist_data(playlists_to_remove)
        
        # Step 4: Remove all placeholder songs  
        self.remove_all_placeholder_songs()
        
        # Step 5: Remove orphaned scrape sessions
        self.remove_duplicate_scrape_sessions()
        
        # Step 6: Verify results
        remaining_dups, remaining_placeholders, final_count = self.verify_cleanup_results()
        
        # Step 7: Show summary
        self.display_cleanup_summary()
        
        if remaining_dups or remaining_placeholders > 0:
            print(f"\n⚠️  WARNING: Cleanup incomplete - manual review needed")
        else:
            print(f"\n✅ CLEANUP SUCCESSFUL!")
            print(f"🎯 Database is now ready for clean CHARTS folder re-extraction")
            
            song_reduction = total_songs - final_count
            if song_reduction > 0:
                print(f"📊 Removed {song_reduction} duplicate songs")
                print(f"💾 Database size optimized for clean time-series data")

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='CHARTS Folder Duplicate Data Cleanup')
    parser.add_argument('--db-path', help='Custom database path')
    parser.add_argument('--dry-run', action='store_true', help='Analyze only, don\'t make changes')
    
    args = parser.parse_args()
    
    cleaner = ChartsDataCleaner(args.db_path)
    
    if args.dry_run:
        print("🔍 DRY RUN MODE - ANALYSIS ONLY")
        cleaner.analyze_current_state()
        playlists_to_remove = cleaner.identify_charts_playlists_to_remove()
        print(f"\n📋 Would remove {len(playlists_to_remove)} duplicate playlists")
    else:
        cleaner.run_complete_cleanup()

if __name__ == "__main__":
    main() 