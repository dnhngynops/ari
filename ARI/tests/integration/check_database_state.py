#!/usr/bin/env python3
"""
Check Current Database State - Time Series Implementation
Verify if time-series tables exist and show current data structure
"""

import sqlite3
import os
from pathlib import Path

def check_database_state(db_path="data/music_industry.db"):
    """Check if database has time-series tables and show current state"""
    
    if not os.path.exists(db_path):
        print(f"❌ Database not found at: {db_path}")
        return False
    
    print("🔍 CHECKING DATABASE STATE")
    print("=" * 50)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check what tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = [row[0] for row in cursor.fetchall()]
        
        print(f"📊 Found {len(tables)} tables:")
        for table in tables:
            print(f"   • {table}")
        
        # Check for time-series tables specifically
        time_series_tables = ['scrape_sessions', 'playlist_snapshots', 'playlist_songs_history']
        missing_tables = [t for t in time_series_tables if t not in tables]
        
        if missing_tables:
            print(f"\n❌ MISSING TIME-SERIES TABLES:")
            for table in missing_tables:
                print(f"   • {table}")
            print(f"\n💡 You need to run the migration script!")
            return False
        else:
            print(f"\n✅ ALL TIME-SERIES TABLES PRESENT!")
            
            # Check if tables have data
            print(f"\n📈 TIME-SERIES DATA SUMMARY:")
            
            cursor.execute("SELECT COUNT(*) FROM scrape_sessions")
            sessions = cursor.fetchone()[0]
            print(f"   • Scrape Sessions: {sessions}")
            
            cursor.execute("SELECT COUNT(*) FROM playlist_snapshots")
            snapshots = cursor.fetchone()[0]
            print(f"   • Playlist Snapshots: {snapshots}")
            
            cursor.execute("SELECT COUNT(*) FROM playlist_songs_history")
            history = cursor.fetchone()[0]
            print(f"   • Historical Songs: {history}")
            
            # Show recent sessions
            if sessions > 0:
                print(f"\n📅 RECENT SCRAPE SESSIONS:")
                cursor.execute("""
                    SELECT session_name, scrape_date, total_playlists, total_songs 
                    FROM scrape_sessions 
                    ORDER BY scrape_timestamp DESC 
                    LIMIT 5
                """)
                for row in cursor.fetchall():
                    print(f"   • {row[0]} ({row[1]}) - {row[2]} playlists, {row[3]} songs")
            
            return True
    
    except Exception as e:
        print(f"❌ Error checking database: {e}")
        return False
    
    finally:
        conn.close()

def check_regular_tables(db_path="data/music_industry.db"):
    """Check the regular (non-time-series) tables"""
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        print(f"\n📊 REGULAR TABLE SUMMARY:")
        
        # Songs
        cursor.execute("SELECT COUNT(*) FROM songs")
        songs = cursor.fetchone()[0]
        print(f"   • Songs: {songs:,}")
        
        # Playlists
        cursor.execute("SELECT COUNT(*) FROM playlists")
        playlists = cursor.fetchone()[0]
        print(f"   • Playlists: {playlists}")
        
        # Songwriters
        cursor.execute("SELECT COUNT(*) FROM songwriters")
        songwriters = cursor.fetchone()[0]
        print(f"   • Songwriters: {songwriters:,}")
        
        # Song Credits
        cursor.execute("SELECT COUNT(*) FROM song_credits")
        credits = cursor.fetchone()[0]
        print(f"   • Song Credits: {credits:,}")
        
        # Current playlist songs
        cursor.execute("SELECT COUNT(*) FROM playlist_songs")
        current_songs = cursor.fetchone()[0]
        print(f"   • Current Playlist Songs: {current_songs:,}")
        
        # Show some recent playlists
        if playlists > 0:
            print(f"\n📋 RECENT PLAYLISTS:")
            cursor.execute("""
                SELECT name, track_count, updated_at 
                FROM playlists 
                ORDER BY updated_at DESC 
                LIMIT 5
            """)
            for row in cursor.fetchall():
                print(f"   • {row[0]} - {row[1]} tracks ({row[2]})")
    
    except Exception as e:
        print(f"❌ Error checking regular tables: {e}")
    
    finally:
        conn.close()

def main():
    """Main function"""
    print("🎵 DATABASE STATE CHECKER")
    print("=" * 60)
    
    # Check database state
    has_time_series = check_database_state()
    
    # Check regular tables
    check_regular_tables()
    
    print(f"\n🎯 NEXT STEPS:")
    if not has_time_series:
        print("   1. Run database migration to add time-series support")
        print("   2. Test time-series scraper")
        print("   3. Set up playlist categorization")
    else:
        print("   1. ✅ Time-series tables are ready!")
        print("   2. Test current time-series implementation")
        print("   3. Add playlist categorization and change detection")
        print("   4. Set up automated scheduling")

if __name__ == "__main__":
    main()
    