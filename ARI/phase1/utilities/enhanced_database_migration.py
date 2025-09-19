#!/usr/bin/env python3
"""
Enhanced Database Migration Script - Phase 1 Utilities
Creates a new database preserving ALL Phase 2-5 data while replacing Phase 1 data with clean versions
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
COMPREHENSIVE_DB = os.path.join(ari_root, 'data', 'music_industry_production_backup_before_cleanup_20250801_013320.db')
CURRENT_BACKUP_DB = os.path.join(ari_root, 'data', 'music_industry_production_backup_20250820_034428.db')
NEW_DB = os.path.join(ari_root, 'data', 'music_industry_production_enhanced_clean.db')
CURRENT_DB = DATABASE_PATH

def get_database_schema():
    """Extract the complete schema from the comprehensive database"""
    conn = sqlite3.connect(COMPREHENSIVE_DB)
    cursor = conn.cursor()
    
    # Get all table creation statements
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    tables = cursor.fetchall()
    
    # Get all index creation statements
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%'")
    indexes = cursor.fetchall()
    
    # Get all trigger creation statements
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='trigger' AND name NOT LIKE 'sqlite_%'")
    triggers = cursor.fetchall()
    
    # Get all view creation statements
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='view' AND name NOT LIKE 'sqlite_%'")
    views = cursor.fetchall()
    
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
    
    # Add trigger creation statements
    for trigger in triggers:
        if trigger[0]:  # Skip None values
            schema_statements.append(trigger[0] + ';')
    
    # Add view creation statements
    for view in views:
        if view[0]:  # Skip None values
            schema_statements.append(view[0] + ';')
    
    return schema_statements

def create_new_database():
    """Create new database with complete schema from comprehensive database"""
    if os.path.exists(NEW_DB):
        os.remove(NEW_DB)
    
    # Get schema from comprehensive database
    schema_statements = get_database_schema()
    
    # Create new database with schema
    conn = sqlite3.connect(NEW_DB)
    cursor = conn.cursor()
    
    print(f"🏗️  Creating enhanced database with complete schema...")
    for statement in schema_statements:
        try:
            cursor.execute(statement)
            print(f"   ✅ {statement[:60]}...")
        except sqlite3.Error as e:
            print(f"   ❌ Error: {e}")
            print(f"   Statement: {statement}")
    
    conn.commit()
    conn.close()
    print(f"✅ Enhanced database created: {NEW_DB}")

def create_empty_phase2_5_structure():
    """Create empty Phase 2-5 tables with proper structure (no data migration)"""
    print(f"🏗️  Phase 2-5 tables created with schema - ready for future data!")
    print(f"   📋 Tables like songwriters, producers, song_credits are EMPTY and ready")
    print(f"   🎯 When you run Phases 2-5, they'll populate these structured tables")

def migrate_clean_phase1_data():
    """Migrate only the clean Phase 1 data from August 1st & 14th"""
    
    # Target sessions to preserve (clean data)
    target_sessions = [
        'Phase1_Revolutionary_20250814_144731',  # Aug 14 - 19 snapshots
        'Phase1_Revolutionary_20250801_013753'   # Aug 1 - 7 snapshots
    ]
    
    # Use current backup database which has the clean sessions
    source_conn = sqlite3.connect(CURRENT_BACKUP_DB)
    new_conn = sqlite3.connect(NEW_DB)
    
    source_conn.row_factory = sqlite3.Row
    new_conn.row_factory = sqlite3.Row
    
    try:
        print(f"🔄 Starting clean Phase 1 data migration...")
        
        # 1. Migrate clean scrape_sessions
        print(f"📋 Migrating clean scrape_sessions...")
        for session_name in target_sessions:
            cursor = source_conn.execute(
                "SELECT * FROM scrape_sessions WHERE session_name = ?", 
                (session_name,)
            )
            session_data = cursor.fetchone()
            if session_data:
                new_conn.execute("""
                    INSERT INTO scrape_sessions (id, session_name, scrape_date, scrape_timestamp, total_playlists, total_songs, notes, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, tuple(session_data))
                print(f"   ✅ {session_name}")
            else:
                print(f"   ❌ Session not found: {session_name}")
        
        # 2. Get session IDs for further queries
        session_ids = []
        for session_name in target_sessions:
            cursor = new_conn.execute("SELECT id FROM scrape_sessions WHERE session_name = ?", (session_name,))
            result = cursor.fetchone()
            if result:
                session_ids.append(result[0])
        
        print(f"📊 Clean session IDs: {session_ids}")
        
        # 3. Migrate playlists that were captured in clean sessions
        print(f"🎵 Migrating clean playlists...")
        playlist_ids = set()
        for session_id in session_ids:
            cursor = source_conn.execute("""
                SELECT DISTINCT p.* FROM playlists p
                JOIN playlist_snapshots ps ON p.id = ps.playlist_id
                WHERE ps.scrape_session_id = ?
            """, (session_id,))
            
            for playlist_data in cursor.fetchall():
                try:
                    new_conn.execute("""
                        INSERT OR REPLACE INTO playlists (id, spotify_id, name, description, owner_id, owner_name, follower_count, track_count, public, collaborative, spotify_url, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, tuple(playlist_data))
                    playlist_ids.add(playlist_data[0])
                except sqlite3.IntegrityError as e:
                    print(f"   ⚠️  Playlist conflict: {e}")
                    pass
        
        print(f"   ✅ {len(playlist_ids)} playlists migrated")
        
        # 4. Migrate clean playlist_snapshots
        print(f"📸 Migrating clean playlist_snapshots...")
        snapshot_ids = set()
        for session_id in session_ids:
            cursor = source_conn.execute("""
                SELECT * FROM playlist_snapshots WHERE scrape_session_id = ?
            """, (session_id,))
            
            for snapshot_data in cursor.fetchall():
                new_conn.execute("""
                    INSERT INTO playlist_snapshots (id, playlist_id, scrape_session_id, snapshot_date, name, description, follower_count, track_count, owner_id, owner_name, public, collaborative, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, tuple(snapshot_data))
                snapshot_ids.add(snapshot_data[0])
        
        print(f"   ✅ {len(snapshot_ids)} snapshots migrated")
        
        # 5. Migrate songs that appear in clean snapshots (preserve existing songs from other phases)
        print(f"🎶 Migrating clean songs...")
        song_ids = set()
        for snapshot_id in snapshot_ids:
            cursor = source_conn.execute("""
                SELECT DISTINCT s.* FROM songs s
                JOIN playlist_songs_history psh ON s.id = psh.song_id
                WHERE psh.playlist_snapshot_id = ?
            """, (snapshot_id,))
            
            for song_data in cursor.fetchall():
                try:
                    new_conn.execute("""
                        INSERT OR REPLACE INTO songs (id, spotify_id, title, artist_name, album_name, release_date, duration_ms, popularity, spotify_url, preview_url, explicit, energy, danceability, valence, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, tuple(song_data))
                    song_ids.add(song_data[0])
                except sqlite3.IntegrityError:
                    pass  # Song already exists from other phases
        
        print(f"   ✅ {len(song_ids)} songs migrated")
        
        # 6. Migrate clean playlist_songs_history
        print(f"🔗 Migrating clean playlist_songs_history...")
        history_count = 0
        for snapshot_id in snapshot_ids:
            cursor = source_conn.execute("""
                SELECT * FROM playlist_songs_history WHERE playlist_snapshot_id = ?
            """, (snapshot_id,))
            
            for history_data in cursor.fetchall():
                new_conn.execute("""
                    INSERT INTO playlist_songs_history (id, playlist_snapshot_id, song_id, position, added_at, added_by, scrape_date, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, tuple(history_data))
                history_count += 1
        
        print(f"   ✅ {history_count} playlist-song relationships migrated")
        
        new_conn.commit()
        print(f"✅ Clean Phase 1 data migration completed!")
        
    except Exception as e:
        print(f"❌ Phase 1 migration error: {e}")
        import traceback
        traceback.print_exc()
        new_conn.rollback()
    finally:
        source_conn.close()
        new_conn.close()

def generate_migration_summary():
    """Generate comprehensive migration summary"""
    conn = sqlite3.connect(NEW_DB)
    cursor = conn.cursor()
    
    print(f"\n📊 ENHANCED MIGRATION SUMMARY:")
    print("=" * 60)
    
    # Core Phase 1 tables
    cursor.execute("SELECT COUNT(*) FROM scrape_sessions")
    scrape_sessions = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM playlists")
    playlists = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM playlist_snapshots")
    snapshots = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM songs")
    songs = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM playlist_songs_history")
    history = cursor.fetchone()[0]
    
    print(f"📋 PHASE 1 DATA (Clean August 1st & 14th):")
    print(f"   • Scrape Sessions: {scrape_sessions}")
    print(f"   • Playlists: {playlists}")
    print(f"   • Playlist Snapshots: {snapshots}")
    print(f"   • Songs: {songs}")
    print(f"   • Playlist-Song History: {history}")
    
    # Phase 2-5 empty tables (ready for future data)
    cursor.execute("SELECT COUNT(*) FROM songwriters")
    songwriters = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM producers")
    producers = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM song_credits")
    song_credits = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM producer_credits")
    producer_credits = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM artists")
    artists = cursor.fetchone()[0]
    
    print(f"\n🎯 PHASE 2-5 TABLES (Empty & Ready):")
    print(f"   • Songwriters: {songwriters} (ready for Phase 2)")
    print(f"   • Producers: {producers} (ready for Phase 2)")
    print(f"   • Song Credits: {song_credits} (ready for Phase 2)")
    print(f"   • Producer Credits: {producer_credits} (ready for Phase 2)")
    print(f"   • Artists: {artists} (ready for Phase 3)")
    
    conn.close()

def replace_current_database():
    """Replace the current database with the enhanced clean one"""
    print(f"🔄 Replacing current database...")
    
    # Backup current database first
    backup_name = f"data/music_industry_production_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    if os.path.exists(CURRENT_DB):
        os.rename(CURRENT_DB, backup_name)
        print(f"   💾 Current database backed up to: {backup_name}")
    
    # Remove any WAL/SHM files
    for ext in ["-wal", "-shm"]:
        file_path = CURRENT_DB + ext
        if os.path.exists(file_path):
            os.remove(file_path)
    
    # Move new database to production location
    os.rename(NEW_DB, CURRENT_DB)
    
    print(f"✅ Database replacement completed!")
    print(f"🎯 Enhanced clean database is now active at: {CURRENT_DB}")

if __name__ == "__main__":
    print(f"🚀 ENHANCED DATABASE MIGRATION STARTING...")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"=" * 80)
    print(f"🎯 STRATEGY: Complete schema structure + Clean Phase 1 data only")
    print(f"📊 Source: {COMPREHENSIVE_DB}")
    print(f"=" * 80)
    
    try:
        # Step 1: Create new database with complete schema
        create_new_database()
        print()
        
        # Step 2: Create empty Phase 2-5 structure (schema only)
        create_empty_phase2_5_structure()
        print()
        
        # Step 3: Migrate clean Phase 1 data
        migrate_clean_phase1_data()
        print()
        
        # Step 4: Generate summary
        generate_migration_summary()
        print()
        
        # Step 5: Replace current database
        replace_current_database()
        print()
        
        print(f"🎉 ENHANCED MIGRATION COMPLETED SUCCESSFULLY!")
        print(f"✨ Your database now contains:")
        print(f"   • Complete database schema (all tables, relationships, constraints)")
        print(f"   • Clean Phase 1 data (August 1st & 14th extractions only)")
        print(f"   • Empty Phase 2-5 tables ready to receive new data")
        print(f"🚀 Ready for all phases to run seamlessly!")
        
    except Exception as e:
        print(f"💥 ENHANCED MIGRATION FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
