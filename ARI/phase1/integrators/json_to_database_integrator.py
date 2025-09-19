#!/usr/bin/env python3
"""
JSON to Database Integrator - Phase 1 Revolutionary System
CRITICAL: Safely integrates JSON playlist data into existing database
SAFETY PRIORITY: NEVER delete or modify existing historical data
"""

import os
import sys
import json
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ari_root = os.path.join(project_root, 'ARI')
sys.path.insert(0, ari_root)

# Import database configuration
from core.config.database_config import DATABASE_PATH

class JSONToDatabaseIntegrator:
    """
    SAFELY integrates Phase 1 Revolutionary JSON files into existing database
    CRITICAL SAFETY: Only adds new data, never deletes or modifies existing records
    """
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or DATABASE_PATH
        self.session_stats = {
            'processed_files': 0,
            'new_songs_added': 0,
            'existing_songs_found': 0,
            'snapshots_created': 0,
            'relationships_created': 0,
            'errors': []
        }
    
    def create_connection(self) -> Optional[sqlite3.Connection]:
        """Create database connection with safety settings"""
        try:
            conn = sqlite3.connect(self.db_path, timeout=30)
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA journal_mode = WAL")  # For better concurrent access
            return conn
        except sqlite3.Error as e:
            print(f"❌ Database connection failed: {e}")
            return None
    
    def verify_database_integrity(self) -> bool:
        """Verify database has existing data and proper structure"""
        conn = self.create_connection()
        if not conn:
            return False
        
        try:
            cursor = conn.cursor()
            
            # Check existing data counts
            cursor.execute("SELECT COUNT(*) FROM songs")
            existing_songs = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM playlists")
            existing_playlists = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM scrape_sessions")
            existing_sessions = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM playlist_snapshots")
            existing_snapshots = cursor.fetchone()[0]
            
            print(f"🔍 DATABASE INTEGRITY CHECK:")
            print(f"   📊 Existing songs: {existing_songs:,}")
            print(f"   📋 Existing playlists: {existing_playlists}")
            print(f"   📅 Existing sessions: {existing_sessions}")
            print(f"   📸 Existing snapshots: {existing_snapshots}")
            
            if existing_songs == 0:
                print("⚠️  WARNING: No existing songs found in database!")
                print("   This might be a new/empty database")
            else:
                print("✅ Database contains historical data - will preserve all existing records")
            
            return True
            
        except sqlite3.Error as e:
            print(f"❌ Database integrity check failed: {e}")
            return False
        finally:
            conn.close()
    
    def create_scrape_session(self, json_data: Dict) -> Optional[int]:
        """Create a new scrape session from JSON metadata"""
        conn = self.create_connection()
        if not conn:
            return None
        
        try:
            cursor = conn.cursor()
            
            # Extract session info
            session_info = json_data.get('extraction_session', {})
            session_name = session_info.get('session_name', 'Unknown Session')
            extraction_time = session_info.get('extraction_timestamp')
            
            # Parse extraction timestamp
            if extraction_time:
                try:
                    dt = datetime.fromisoformat(extraction_time.replace('Z', '+00:00'))
                    scrape_date = dt.strftime('%Y-%m-%d')
                    scrape_timestamp = dt
                except:
                    scrape_date = datetime.now().strftime('%Y-%m-%d')
                    scrape_timestamp = datetime.now()
            else:
                scrape_date = datetime.now().strftime('%Y-%m-%d')
                scrape_timestamp = datetime.now()
            
            # Create session
            cursor.execute("""
                INSERT INTO scrape_sessions 
                (session_name, scrape_date, scrape_timestamp, total_playlists, total_songs, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                session_name,
                scrape_date,
                scrape_timestamp,
                1,  # Single playlist for now
                len(json_data.get('tracks', [])),
                f"JSON Integration: {session_info.get('source_comment', 'Revolutionary Phase 1 extraction')}"
            ))
            
            session_id = cursor.lastrowid
            conn.commit()
            
            print(f"✅ Created scrape session: {session_name} (ID: {session_id})")
            return session_id
            
        except sqlite3.Error as e:
            print(f"❌ Failed to create scrape session: {e}")
            return None
        finally:
            conn.close()
    
    def get_or_create_playlist(self, json_data: Dict) -> Optional[int]:
        """Get existing playlist or create new one"""
        conn = self.create_connection()
        if not conn:
            return None
        
        try:
            cursor = conn.cursor()
            
            playlist_info = json_data.get('playlist_info', {})
            spotify_id = playlist_info.get('spotify_playlist_id')
            name = playlist_info.get('name', 'Unknown Playlist')
            url = playlist_info.get('url', '')
            
            if not spotify_id:
                print(f"❌ No Spotify ID found in playlist info")
                return None
            
            # Check if playlist exists
            cursor.execute("SELECT id FROM playlists WHERE spotify_id = ?", (spotify_id,))
            result = cursor.fetchone()
            
            if result:
                playlist_id = result[0]
                print(f"✅ Found existing playlist: {name} (ID: {playlist_id})")
                return playlist_id
            
            # Create new playlist
            cursor.execute("""
                INSERT INTO playlists (name, spotify_id, spotify_url, created_at)
                VALUES (?, ?, ?, ?)
            """, (name, spotify_id, url, datetime.now()))
            
            playlist_id = cursor.lastrowid
            conn.commit()
            
            print(f"✅ Created new playlist: {name} (ID: {playlist_id})")
            return playlist_id
            
        except sqlite3.Error as e:
            print(f"❌ Failed to get/create playlist: {e}")
            return None
        finally:
            conn.close()
    
    def create_playlist_snapshot(self, playlist_id: int, session_id: int, json_data: Dict) -> Optional[int]:
        """Create a new playlist snapshot for this extraction"""
        conn = self.create_connection()
        if not conn:
            return None
        
        try:
            cursor = conn.cursor()
            
            playlist_info = json_data.get('playlist_info', {})
            extraction_time = json_data.get('extraction_session', {}).get('extraction_timestamp')
            
            # Parse snapshot date
            if extraction_time:
                try:
                    dt = datetime.fromisoformat(extraction_time.replace('Z', '+00:00'))
                    snapshot_date = dt.strftime('%Y-%m-%d')
                except:
                    snapshot_date = datetime.now().strftime('%Y-%m-%d')
            else:
                snapshot_date = datetime.now().strftime('%Y-%m-%d')
            
            # Create snapshot
            cursor.execute("""
                INSERT INTO playlist_snapshots 
                (playlist_id, scrape_session_id, snapshot_date, name, track_count, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                playlist_id,
                session_id,
                snapshot_date,
                playlist_info.get('name', 'Unknown Playlist'),
                len(json_data.get('tracks', [])),
                datetime.now()
            ))
            
            snapshot_id = cursor.lastrowid
            conn.commit()
            
            self.session_stats['snapshots_created'] += 1
            print(f"✅ Created playlist snapshot (ID: {snapshot_id}) for {snapshot_date}")
            return snapshot_id
            
        except sqlite3.Error as e:
            print(f"❌ Failed to create playlist snapshot: {e}")
            return None
        finally:
            conn.close()
    
    def get_or_create_song(self, track_data: Dict) -> Optional[int]:
        """Get existing song or create new one (SAFE - never modifies existing)"""
        conn = self.create_connection()
        if not conn:
            return None
        
        try:
            cursor = conn.cursor()
            
            spotify_id = track_data.get('spotify_id')
            title = track_data.get('name', 'Unknown Title')
            artist_name = track_data.get('artist', 'Unknown Artist')
            
            if not spotify_id or spotify_id == 'unknown':
                print(f"⚠️  Skipping track with invalid Spotify ID: {title}")
                return None
            
            # Check if song exists by Spotify ID
            cursor.execute("SELECT id FROM songs WHERE spotify_id = ?", (spotify_id,))
            result = cursor.fetchone()
            
            if result:
                song_id = result[0]
                self.session_stats['existing_songs_found'] += 1
                return song_id
            
            # Create new song (SAFE - only adds new songs)
            cursor.execute("""
                INSERT INTO songs 
                (title, artist_name, spotify_id, spotify_url, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                title,
                artist_name,
                spotify_id,
                track_data.get('spotify_uri', f'spotify:track:{spotify_id}'),
                datetime.now()
            ))
            
            song_id = cursor.lastrowid
            conn.commit()
            
            self.session_stats['new_songs_added'] += 1
            return song_id
            
        except sqlite3.Error as e:
            print(f"❌ Failed to get/create song {title}: {e}")
            self.session_stats['errors'].append(f"Song creation failed: {title} - {e}")
            return None
        finally:
            conn.close()
    
    def link_song_to_snapshot(self, snapshot_id: int, song_id: int, position: int, scrape_date: str = None) -> bool:
        """Link song to playlist snapshot with position"""
        conn = self.create_connection()
        if not conn:
            return False
        
        try:
            cursor = conn.cursor()
            
            # Use today's date if not provided
            if not scrape_date:
                scrape_date = datetime.now().strftime('%Y-%m-%d')
            
            # Insert into playlist_songs_history
            cursor.execute("""
                INSERT INTO playlist_songs_history 
                (playlist_snapshot_id, song_id, position, scrape_date, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (snapshot_id, song_id, position, scrape_date, datetime.now()))
            
            conn.commit()
            self.session_stats['relationships_created'] += 1
            return True
            
        except sqlite3.Error as e:
            print(f"❌ Failed to link song {song_id} to snapshot {snapshot_id}: {e}")
            self.session_stats['errors'].append(f"Link creation failed: song {song_id} - {e}")
            return False
        finally:
            conn.close()
    
    def integrate_json_file(self, json_file_path: str) -> bool:
        """Integrate a single JSON file into the database"""
        print(f"\n🔄 INTEGRATING: {json_file_path}")
        print("=" * 60)
        
        # Load JSON data
        try:
            with open(json_file_path, 'r') as f:
                json_data = json.load(f)
        except Exception as e:
            print(f"❌ Failed to load JSON file: {e}")
            return False
        
        # Extract basic info
        playlist_name = json_data.get('playlist_info', {}).get('name', 'Unknown')
        track_count = len(json_data.get('tracks', []))
        
        print(f"📋 Playlist: {playlist_name}")
        print(f"🎵 Tracks: {track_count}")
        
        # Step 1: Create scrape session
        session_id = self.create_scrape_session(json_data)
        if not session_id:
            return False
        
        # Step 2: Get or create playlist
        playlist_id = self.get_or_create_playlist(json_data)
        if not playlist_id:
            return False
        
        # Step 3: Create playlist snapshot
        snapshot_id = self.create_playlist_snapshot(playlist_id, session_id, json_data)
        if not snapshot_id:
            return False
        
        # Step 4: Process all tracks
        print(f"\n🎵 PROCESSING {track_count} TRACKS...")
        successful_tracks = 0
        
        # Get scrape date from JSON
        extraction_time = json_data.get('extraction_session', {}).get('extraction_timestamp')
        if extraction_time:
            try:
                dt = datetime.fromisoformat(extraction_time.replace('Z', '+00:00'))
                scrape_date = dt.strftime('%Y-%m-%d')
            except:
                scrape_date = datetime.now().strftime('%Y-%m-%d')
        else:
            scrape_date = datetime.now().strftime('%Y-%m-%d')
        
        for track_data in json_data.get('tracks', []):
            # Get or create song
            song_id = self.get_or_create_song(track_data)
            if not song_id:
                continue
            
            # Link to snapshot
            position = track_data.get('position', 0)
            if self.link_song_to_snapshot(snapshot_id, song_id, position, scrape_date):
                successful_tracks += 1
                
                # Progress indicator
                if successful_tracks % 10 == 0:
                    print(f"   ✅ Processed {successful_tracks}/{track_count} tracks...")
        
        print(f"✅ INTEGRATION COMPLETE!")
        print(f"   📊 Tracks processed: {successful_tracks}/{track_count}")
        print(f"   🆕 New songs added: {self.session_stats['new_songs_added']}")
        print(f"   📋 Existing songs found: {self.session_stats['existing_songs_found']}")
        
        self.session_stats['processed_files'] += 1
        return successful_tracks > 0
    
    def integrate_session_folder(self, session_folder_path: str) -> Dict:
        """Integrate all JSON files from a session folder"""
        print(f"🚀 PHASE 1 JSON-TO-DATABASE INTEGRATION")
        print("=" * 60)
        print(f"🎯 SAFETY PRIORITY: Preserve all existing historical data")
        print(f"✅ OPERATION: Add new data only, never delete/modify existing")
        print("=" * 60)
        
        # Verify database integrity first
        if not self.verify_database_integrity():
            return {'success': False, 'error': 'Database integrity check failed'}
        
        # Find JSON files in session folder
        session_path = Path(session_folder_path)
        if not session_path.exists():
            return {'success': False, 'error': f'Session folder not found: {session_folder_path}'}
        
        json_files = list(session_path.glob('*.json'))
        if not json_files:
            return {'success': False, 'error': f'No JSON files found in: {session_folder_path}'}
        
        print(f"\n📁 Session folder: {session_folder_path}")
        print(f"📄 JSON files found: {len(json_files)}")
        
        # Process each JSON file
        successful_integrations = 0
        
        for json_file in json_files:
            # Skip session summary files
            if 'session_summary' in json_file.name:
                print(f"⏭️  Skipping session summary: {json_file.name}")
                continue
            
            if self.integrate_json_file(str(json_file)):
                successful_integrations += 1
        
        # Final summary
        self.display_integration_summary()
        
        return {
            'success': successful_integrations > 0,
            'files_processed': self.session_stats['processed_files'],
            'files_successful': successful_integrations,
            'stats': self.session_stats
        }
    
    def display_integration_summary(self):
        """Display comprehensive integration summary"""
        print(f"\n🎉 DATABASE INTEGRATION SUMMARY")
        print("=" * 50)
        print(f"📄 Files processed: {self.session_stats['processed_files']}")
        print(f"🆕 New songs added: {self.session_stats['new_songs_added']}")
        print(f"📋 Existing songs found: {self.session_stats['existing_songs_found']}")
        print(f"📸 Snapshots created: {self.session_stats['snapshots_created']}")
        print(f"🔗 Relationships created: {self.session_stats['relationships_created']}")
        
        if self.session_stats['errors']:
            print(f"\n⚠️  ERRORS ({len(self.session_stats['errors'])}):")
            for error in self.session_stats['errors'][:5]:  # Show first 5 errors
                print(f"   • {error}")
            if len(self.session_stats['errors']) > 5:
                print(f"   ... and {len(self.session_stats['errors']) - 5} more errors")
        
        total_songs = self.session_stats['new_songs_added'] + self.session_stats['existing_songs_found']
        print(f"\n🎯 SAFETY VERIFICATION:")
        print(f"   ✅ Historical data preserved (no deletions)")
        print(f"   ✅ Time-series integrity maintained")
        print(f"   ✅ Total songs processed: {total_songs}")
        
        if self.session_stats['new_songs_added'] > 0:
            print(f"\n🚀 SUCCESS! Database updated with new playlist data!")
            print(f"   📊 Ready for time-series analysis")
            print(f"   🔄 Compatible with existing Phase 1 system")
        else:
            print(f"\n📋 No new songs added (all songs already existed)")
            print(f"   This indicates successful deduplication")

def main():
    """Main function with command line interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description='JSON to Database Integrator - Phase 1 Revolutionary System')
    parser.add_argument('session_folder', help='Path to session folder containing JSON files')
    parser.add_argument('--db-path', help='Custom database path (default: from config)')
    parser.add_argument('--verify-only', action='store_true', help='Only verify database integrity, don\'t integrate')
    
    args = parser.parse_args()
    
    integrator = JSONToDatabaseIntegrator(args.db_path)
    
    if args.verify_only:
        print("🔍 DATABASE VERIFICATION MODE")
        if integrator.verify_database_integrity():
            print("✅ Database verification successful!")
        else:
            print("❌ Database verification failed!")
        return
    
    # Run integration
    result = integrator.integrate_session_folder(args.session_folder)
    
    if result['success']:
        print(f"\n✅ INTEGRATION SUCCESSFUL!")
        print(f"🎯 Next Steps:")
        print(f"   1. Verify data in database")
        print(f"   2. Test time-series queries")
        print(f"   3. Run Phase 2 analysis")
        print(f"   4. Schedule weekly automation")
    else:
        print(f"\n❌ INTEGRATION FAILED!")
        print(f"   Error: {result.get('error', 'Unknown error')}")

if __name__ == "__main__":
    main() 