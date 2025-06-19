#!/usr/bin/env python3
"""
Database Query Tool - Check status and explore the music industry database
"""

import sqlite3
import json
from datetime import datetime

DB_NAME = "music_industry.db"

def connect_db():
    """Create database connection"""
    return sqlite3.connect(DB_NAME)

def get_database_status():
    """Get overall database statistics"""
    conn = connect_db()
    cursor = conn.cursor()
    
    print("🎵 MUSIC INDUSTRY DATABASE STATUS")
    print("=" * 60)
    
    # Total songs
    cursor.execute('SELECT COUNT(*) FROM songs')
    total_songs = cursor.fetchone()[0]
    
    # Songs with credits (any credit type)
    cursor.execute('SELECT COUNT(DISTINCT song_id) FROM song_credits')
    songs_with_credits = cursor.fetchone()[0]
    
    # Songs without credits
    songs_without_credits = total_songs - songs_with_credits
    success_rate = (songs_with_credits / total_songs * 100) if total_songs > 0 else 0
    
    print(f"📊 SONGS:")
    print(f"   Total songs: {total_songs:,}")
    print(f"   With credits: {songs_with_credits:,}")
    print(f"   Without credits: {songs_without_credits:,}")
    print(f"   Success rate: {success_rate:.1f}%")
    
    # Breakdown by credit type
    cursor.execute("SELECT credit_type, COUNT(DISTINCT song_id) FROM song_credits GROUP BY credit_type")
    credit_breakdown = cursor.fetchall()
    
    print(f"\n📝 CREDIT BREAKDOWN:")
    for credit_type, count in credit_breakdown:
        print(f"   Songs with {credit_type}s: {count:,}")
    
    # Scrape sessions
    cursor.execute('SELECT COUNT(*) FROM scrape_sessions')
    total_sessions = cursor.fetchone()[0]
    
    cursor.execute('SELECT session_name, scrape_date, total_playlists, total_songs FROM scrape_sessions ORDER BY scrape_timestamp DESC LIMIT 5')
    recent_sessions = cursor.fetchall()
    
    print(f"\n🕒 SCRAPE SESSIONS: {total_sessions} total")
    print("   Recent sessions:")
    for session_name, scrape_date, playlists, songs in recent_sessions:
        print(f"   • {session_name} ({scrape_date}): {playlists} playlists, {songs} songs")
    
    # Playlist snapshots
    cursor.execute('SELECT COUNT(*) FROM playlist_snapshots')
    total_snapshots = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(DISTINCT id) FROM playlists')
    unique_playlists = cursor.fetchone()[0]
    
    print(f"\n📋 PLAYLISTS:")
    print(f"   Unique playlists: {unique_playlists}")
    print(f"   Total snapshots: {total_snapshots}")
    
    conn.close()

def get_songs_without_credits(limit=20):
    """Show songs that still need credits"""
    conn = connect_db()
    cursor = conn.cursor()
    
    print(f"\n❌ SONGS WITHOUT CREDITS (showing {limit}):")
    print("-" * 60)
    
    cursor.execute("""
        SELECT s.title, s.artist_name, s.popularity 
        FROM songs s 
        LEFT JOIN song_credits sc ON s.id = sc.song_id 
        WHERE sc.song_id IS NULL 
        ORDER BY s.popularity DESC
        LIMIT ?
    """, (limit,))
    
    songs_without_credits = cursor.fetchall()
    
    for i, (title, artist, popularity) in enumerate(songs_without_credits, 1):
        print(f"{i:2d}. \"{title}\" by {artist} (popularity: {popularity})")
    
    conn.close()
    return len(songs_without_credits)

def get_top_songwriters(limit=15):
    """Show most prolific songwriters"""
    conn = connect_db()
    cursor = conn.cursor()
    
    print(f"\n✍️ TOP SONGWRITERS (showing {limit}):")
    print("-" * 60)
    
    cursor.execute("""
        SELECT sw.name, 
               COUNT(CASE WHEN sc.credit_type = 'writer' THEN 1 END) as writer_credits,
               COUNT(CASE WHEN sc.credit_type = 'producer' THEN 1 END) as producer_credits,
               COUNT(*) as total_credits
        FROM songwriters sw
        JOIN song_credits sc ON sw.id = sc.songwriter_id
        GROUP BY sw.id, sw.name
        ORDER BY total_credits DESC
        LIMIT ?
    """, (limit,))
    
    writers = cursor.fetchall()
    
    for i, (name, writer_credits, producer_credits, total) in enumerate(writers, 1):
        print(f"{i:2d}. {name}: {writer_credits} writes, {producer_credits} produces ({total} total)")
    
    conn.close()

def search_songs(query, limit=10):
    """Search for songs by title or artist"""
    conn = connect_db()
    cursor = conn.cursor()
    
    print(f"\n🔍 SEARCH RESULTS for '{query}' (showing {limit}):")
    print("-" * 60)
    
    cursor.execute("""
        SELECT s.title, s.artist_name, s.popularity,
               GROUP_CONCAT(CASE WHEN sc.credit_type = 'writer' THEN sw.name END) as writers,
               GROUP_CONCAT(CASE WHEN sc.credit_type = 'producer' THEN sw.name END) as producers
        FROM songs s
        LEFT JOIN song_credits sc ON s.id = sc.song_id
        LEFT JOIN songwriters sw ON sc.songwriter_id = sw.id
        WHERE s.title LIKE ? OR s.artist_name LIKE ?
        GROUP BY s.id
        ORDER BY s.popularity DESC
        LIMIT ?
    """, (f'%{query}%', f'%{query}%', limit))
    
    results = cursor.fetchall()
    
    for i, (title, artist, popularity, writers, producers) in enumerate(results, 1):
        print(f"{i}. \"{title}\" by {artist}")
        print(f"   Popularity: {popularity}")
        if writers:
            print(f"   Writers: {writers}")
        if producers:
            print(f"   Producers: {producers}")
        print()
    
    conn.close()
    return len(results)

def interactive_menu():
    """Interactive menu for database exploration"""
    while True:
        print("\n" + "="*60)
        print("🎵 MUSIC INDUSTRY DATABASE EXPLORER")
        print("="*60)
        print("1. 📊 Database Status")
        print("2. ❌ Songs Without Credits")
        print("3. ✍️ Top Songwriters")
        print("4. 🔍 Search Songs")
        print("5. 🚪 Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            get_database_status()
        elif choice == '2':
            limit = input("How many songs to show? (default 20): ").strip()
            limit = int(limit) if limit.isdigit() else 20
            get_songs_without_credits(limit)
        elif choice == '3':
            limit = input("How many songwriters to show? (default 15): ").strip()
            limit = int(limit) if limit.isdigit() else 15
            get_top_songwriters(limit)
        elif choice == '4':
            query = input("Enter search query (title or artist): ").strip()
            if query:
                search_songs(query)
        elif choice == '5':
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please try again.")

def main():
    """Main function"""
    import sys
    
    if len(sys.argv) > 1:
        # Command line argument provided
        if sys.argv[1] == 'status':
            get_database_status()
        elif sys.argv[1] == 'missing':
            limit = int(sys.argv[2]) if len(sys.argv) > 2 else 20
            get_songs_without_credits(limit)
        elif sys.argv[1] == 'writers':
            limit = int(sys.argv[2]) if len(sys.argv) > 2 else 15
            get_top_songwriters(limit)
        elif sys.argv[1] == 'search':
            query = sys.argv[2] if len(sys.argv) > 2 else ""
            if query:
                search_songs(query)
            else:
                print("Please provide a search query")
        else:
            print("Usage: python database_query.py [status|missing|writers|search] [args...]")
    else:
        # Interactive mode
        interactive_menu()

if __name__ == "__main__":
    main() 