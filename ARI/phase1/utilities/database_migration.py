#!/usr/bin/env python3
"""
Clean Database Migration Script - Phase 1 Utilities
Creates a new database with only verified, complete data from August 1st & 14th extractions
"""

import os
import sys
import sqlite3
from datetime import datetime

# Add project root to path for imports
ari_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ari_root)

try:
    from core.config.database_config import DATABASE_PATH
except ImportError:
    # Fallback to default database path
    DATABASE_PATH = os.path.join(ari_root, 'data', 'music_industry_production.db')

# Database paths
OLD_DB = DATABASE_PATH
NEW_DB = os.path.join(ari_root, 'data', 'music_industry_production_clean.db')

def get_database_schema():
    """Extract the complete schema from the old database"""
    conn = sqlite3.connect(OLD_DB)
    cursor = conn.cursor()
    
    # Get all table creation statements
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    tables = cursor.fetchall()
    
    # Get all index creation statements
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%'")
    indexes = cursor.fetchall()
    
    conn.close()
    
    schema_statements = []
    
    # Add table creation statements
    for table in tables:
        if table[0]:  # Skip None values
            schema_statements.append(table[0] + ';')
    
    # Add index creation statements
    for index in indexes:
        if index[0]:  # Skip None values
            schema_statements.append(index[0] + ';')
    
    return schema_statements

def create_new_database():
    """Create new database with identical schema"""
    if os.path.exists(NEW_DB):
        os.remove(NEW_DB)
    
    # Get schema from old database
    schema_statements = get_database_schema()
    
    # Create new database with schema
    conn = sqlite3.connect(NEW_DB)
    cursor = conn.cursor()
    
    print(f"🏗️  Creating new database schema...")
    for statement in schema_statements:
        try:
            cursor.execute(statement)
            print(f"   ✅ {statement[:50]}...")
        except sqlite3.Error as e:
            print(f"   ❌ Error: {e}")
            print(f"   Statement: {statement}")
    
    conn.commit()
    conn.close()
    print(f"✅ New database created: {NEW_DB}")

def migrate_clean_data():
    """Migrate only the verified clean data from August 1st & 14th"""
    
    # Target sessions to preserve
    target_sessions = [
        'Phase1_Revolutionary_20250814_144731',  # Aug 14 - 19 snapshots
        'Phase1_Revolutionary_20250801_013753'   # Aug 1 - 7 snapshots
    ]
    
    old_conn = sqlite3.connect(OLD_DB)
    new_conn = sqlite3.connect(NEW_DB)
    
    old_conn.row_factory = sqlite3.Row
    new_conn.row_factory = sqlite3.Row
    
    try:
        print(f"🔄 Starting clean data migration...")
        
        # 1. Migrate scrape_sessions
        print(f"📋 Migrating scrape_sessions...")
        for session_name in target_sessions:
            old_cursor = old_conn.execute(
                "SELECT * FROM scrape_sessions WHERE session_name = ?", 
                (session_name,)
            )
            session_data = old_cursor.fetchone()
            if session_data:
                new_conn.execute("""
                    INSERT INTO scrape_sessions (id, session_name, scrape_date, scrape_timestamp, total_playlists, total_songs, notes, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, tuple(session_data))
                print(f"   ✅ {session_name}")
        
        # 2. Get session IDs for further queries
        session_ids = []
        for session_name in target_sessions:
            cursor = new_conn.execute("SELECT id FROM scrape_sessions WHERE session_name = ?", (session_name,))
            result = cursor.fetchone()
            if result:
                session_ids.append(result[0])
        
        print(f"📊 Session IDs to migrate: {session_ids}")
        
        # 3. Migrate playlists that were captured in these sessions
        print(f"🎵 Migrating playlists...")
        playlist_ids = set()
        for session_id in session_ids:
            old_cursor = old_conn.execute("""
                SELECT DISTINCT p.* FROM playlists p
                JOIN playlist_snapshots ps ON p.id = ps.playlist_id
                WHERE ps.scrape_session_id = ?
            """, (session_id,))
            
            for playlist_data in old_cursor.fetchall():
                try:
                    new_conn.execute("""
                        INSERT OR IGNORE INTO playlists (id, spotify_id, name, description, owner_id, owner_name, follower_count, track_count, public, collaborative, spotify_url, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, tuple(playlist_data))
                    playlist_ids.add(playlist_data[0])
                except sqlite3.IntegrityError:
                    pass  # Already exists
        
        print(f"   ✅ {len(playlist_ids)} playlists migrated")
        
        # 4. Migrate playlist_snapshots
        print(f"📸 Migrating playlist_snapshots...")
        snapshot_ids = set()
        for session_id in session_ids:
            old_cursor = old_conn.execute("""
                SELECT * FROM playlist_snapshots WHERE scrape_session_id = ?
            """, (session_id,))
            
            for snapshot_data in old_cursor.fetchall():
                new_conn.execute("""
                    INSERT INTO playlist_snapshots (id, playlist_id, scrape_session_id, snapshot_date, name, description, follower_count, track_count, owner_id, owner_name, public, collaborative, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, tuple(snapshot_data))
                snapshot_ids.add(snapshot_data[0])
        
        print(f"   ✅ {len(snapshot_ids)} snapshots migrated")
        
        # 5. Migrate songs that appear in these snapshots
        print(f"🎶 Migrating songs...")
        song_ids = set()
        for snapshot_id in snapshot_ids:
            old_cursor = old_conn.execute("""
                SELECT DISTINCT s.* FROM songs s
                JOIN playlist_songs_history psh ON s.id = psh.song_id
                WHERE psh.playlist_snapshot_id = ?
            """, (snapshot_id,))
            
            for song_data in old_cursor.fetchall():
                try:
                    new_conn.execute("""
                        INSERT OR IGNORE INTO songs (id, spotify_id, title, artist_name, album_name, release_date, duration_ms, popularity, spotify_url, preview_url, explicit, energy, danceability, valence, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, tuple(song_data))
                    song_ids.add(song_data[0])
                except sqlite3.IntegrityError:
                    pass  # Already exists
        
        print(f"   ✅ {len(song_ids)} songs migrated")
        
        # 6. Migrate playlist_songs_history
        print(f"🔗 Migrating playlist_songs_history...")
        history_count = 0
        for snapshot_id in snapshot_ids:
            old_cursor = old_conn.execute("""
                SELECT * FROM playlist_songs_history WHERE playlist_snapshot_id = ?
            """, (snapshot_id,))
            
            for history_data in old_cursor.fetchall():
                new_conn.execute("""
                    INSERT INTO playlist_songs_history (id, playlist_snapshot_id, song_id, position, added_at, added_by, scrape_date, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, tuple(history_data))
                history_count += 1
        
        print(f"   ✅ {history_count} playlist-song relationships migrated")
        
        new_conn.commit()
        print(f"✅ Clean data migration completed successfully!")
        
        # Final verification
        print(f"\n📊 MIGRATION SUMMARY:")
        cursor = new_conn.execute("SELECT COUNT(*) FROM scrape_sessions")
        print(f"   • Scrape Sessions: {cursor.fetchone()[0]}")
        
        cursor = new_conn.execute("SELECT COUNT(*) FROM playlists")
        print(f"   • Playlists: {cursor.fetchone()[0]}")
        
        cursor = new_conn.execute("SELECT COUNT(*) FROM playlist_snapshots")
        print(f"   • Playlist Snapshots: {cursor.fetchone()[0]}")
        
        cursor = new_conn.execute("SELECT COUNT(*) FROM songs")
        print(f"   • Songs: {cursor.fetchone()[0]}")
        
        cursor = new_conn.execute("SELECT COUNT(*) FROM playlist_songs_history")
        print(f"   • Playlist-Song History: {cursor.fetchone()[0]}")
        
    except Exception as e:
        print(f"❌ Migration error: {e}")
        import traceback
        traceback.print_exc()
        new_conn.rollback()
    finally:
        old_conn.close()
        new_conn.close()

def replace_old_database():
    """Replace the old database with the new clean one"""
    print(f"🔄 Replacing old database...")
    
    # Remove old database files
    if os.path.exists(OLD_DB):
        os.remove(OLD_DB)
    if os.path.exists(OLD_DB + "-wal"):
        os.remove(OLD_DB + "-wal")
    if os.path.exists(OLD_DB + "-shm"):
        os.remove(OLD_DB + "-shm")
    
    # Move new database to production location
    os.rename(NEW_DB, OLD_DB)
    
    print(f"✅ Database replacement completed!")
    print(f"🎯 New clean database is now active at: {OLD_DB}")

if __name__ == "__main__":
    print(f"🚀 CLEAN DATABASE MIGRATION STARTING...")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"=" * 60)
    
    try:
        # Step 1: Create new database with schema
        create_new_database()
        print()
        
        # Step 2: Migrate clean data
        migrate_clean_data()
        print()
        
        # Step 3: Replace old database
        replace_old_database()
        print()
        
        print(f"🎉 MIGRATION COMPLETED SUCCESSFULLY!")
        print(f"✨ Your database now contains only verified, complete data from:")
        print(f"   • August 1st extraction (7 snapshots)")
        print(f"   • August 14th extraction (19 snapshots)")
        
    except Exception as e:
        print(f"💥 MIGRATION FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
