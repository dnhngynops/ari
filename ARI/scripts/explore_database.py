#!/usr/bin/env python3
"""
Database Explorer for Music Industry Database
Explores the complete schema and data structure
"""

import sqlite3
import os
import sys

def explore_database(db_path="../data/music_industry.db"):
    """Explore the complete database structure and content"""
    
    if not os.path.exists(db_path):
        print(f"❌ Database not found at: {db_path}")
        return
    
    print("🎵 MUSIC INDUSTRY DATABASE EXPLORER")
    print("=" * 50)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        if not tables:
            print("❌ No tables found in database")
            return
        
        print(f"📊 Found {len(tables)} tables in database")
        
        # Explore each table
        for table in tables:
            table_name = table[0]
            print(f"\n{'='*60}")
            print(f"📋 TABLE: {table_name}")
            print('='*60)
            
            # Get column information
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            print("🏗️  SCHEMA:")
            for col in columns:
                col_id, name, data_type, not_null, default_val, is_pk = col
                pk_indicator = " [PRIMARY KEY]" if is_pk else ""
                not_null_indicator = " [NOT NULL]" if not_null else ""
                default_indicator = f" [DEFAULT: {default_val}]" if default_val else ""
                print(f"   • {name}: {data_type}{pk_indicator}{not_null_indicator}{default_indicator}")
            
            # Get row count
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"\n📈 RECORD COUNT: {count:,}")
            
            # Get sample data if table has records
            if count > 0:
                print(f"\n🔍 SAMPLE DATA (first 3 records):")
                cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
                samples = cursor.fetchall()
                
                # Print column headers
                col_names = [col[1] for col in columns]
                print("   " + " | ".join(f"{name:15}" for name in col_names))
                print("   " + "-" * (len(col_names) * 18))
                
                # Print sample rows
                for i, sample in enumerate(samples, 1):
                    row_str = " | ".join(f"{str(val)[:15]:15}" for val in sample)
                    print(f"   {row_str}")
                
                # Show some interesting statistics
                print(f"\n📊 STATISTICS:")
                
                # For songs table - show unique artists and recent songs
                if table_name == 'songs':
                    cursor.execute("SELECT COUNT(DISTINCT artist_name) FROM songs")
                    unique_artists = cursor.fetchone()[0]
                    print(f"   • Unique artists: {unique_artists}")
                    
                    cursor.execute("SELECT title, artist_name FROM songs ORDER BY id DESC LIMIT 5")
                    recent_songs = cursor.fetchall()
                    print("   • Most recent songs:")
                    for song in recent_songs:
                        print(f"     - {song[0]} by {song[1]}")
                
                # For other tables - show some basic stats
                elif table_name == 'songwriters':
                    cursor.execute("SELECT COUNT(DISTINCT name) FROM songwriters")
                    unique_writers = cursor.fetchone()[0]
                    print(f"   • Unique songwriters: {unique_writers}")
                
                elif table_name == 'song_credits':
                    cursor.execute("SELECT COUNT(DISTINCT credit_type) FROM song_credits")
                    unique_credit_types = cursor.fetchone()[0]
                    print(f"   • Unique credit types: {unique_credit_types}")
                    
                    cursor.execute("SELECT credit_type, COUNT(*) FROM song_credits GROUP BY credit_type")
                    credit_breakdown = cursor.fetchall()
                    print("   • Credit type breakdown:")
                    for credit_type, count in credit_breakdown:
                        print(f"     - {credit_type}: {count}")
                
                elif table_name == 'playlists':
                    cursor.execute("SELECT name, track_count FROM playlists ORDER BY track_count DESC LIMIT 5")
                    top_playlists = cursor.fetchall()
                    print("   • Largest playlists:")
                    for playlist_name, track_count in top_playlists:
                        print(f"     - {playlist_name}: {track_count} tracks")
                
            else:
                print("   [No records in table]")
        
        # Show relationships between tables
        print(f"\n{'='*60}")
        print("🔗 TABLE RELATIONSHIPS")
        print('='*60)
        
        # Check for foreign key relationships
        for table in tables:
            table_name = table[0]
            cursor.execute(f"PRAGMA foreign_key_list({table_name})")
            foreign_keys = cursor.fetchall()
            
            if foreign_keys:
                print(f"\n📎 {table_name}:")
                for fk in foreign_keys:
                    print(f"   • {fk[3]} → {fk[2]}.{fk[4]}")
        
        # Overall database summary
        print(f"\n{'='*60}")
        print("📋 DATABASE SUMMARY")
        print('='*60)
        
        total_records = 0
        for table in tables:
            table_name = table[0]
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            total_records += count
            print(f"   • {table_name}: {count:,} records")
        
        print(f"\n🎯 TOTAL RECORDS: {total_records:,}")
        
        # Database file info
        db_size = os.path.getsize(db_path)
        db_size_mb = db_size / (1024 * 1024)
        print(f"💾 DATABASE SIZE: {db_size_mb:.2f} MB")
        
    except Exception as e:
        print(f"❌ Error exploring database: {e}")
    
    finally:
        conn.close()

def main():
    """Main function"""
    # Try to find the database relative to script location
    script_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(script_dir, "../data/music_industry.db")
    
    if not os.path.exists(db_path):
        # Try alternative paths
        alternative_paths = [
            "../data/music_industry.db",
            "data/music_industry.db",
            "../../music_industry.db"
        ]
        
        for alt_path in alternative_paths:
            if os.path.exists(alt_path):
                db_path = alt_path
                break
    
    explore_database(db_path)

if __name__ == "__main__":
    main() 