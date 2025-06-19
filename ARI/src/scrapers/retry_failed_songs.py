import sqlite3
import sys
from spotify_playlist_scraper_with_logging import (
    enrich_song_data, insert_song, create_connection, 
    log_song_attempt, logger
)

def get_songs_with_zero_credits():
    """Get all songs that have zero credits"""
    conn = create_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                s.id,
                s.spotify_id,
                s.title,
                s.artist_name,
                s.duration_ms,
                s.popularity,
                s.explicit
            FROM songs s
            LEFT JOIN song_credits sc ON s.id = sc.song_id
            GROUP BY s.id, s.title, s.artist_name
            HAVING COUNT(sc.id) = 0
            ORDER BY s.title
        """)
        
        songs = []
        for row in cursor.fetchall():
            songs.append({
                'id': row[0],
                'spotify_id': row[1],
                'name': row[2],
                'artist_name': row[3],
                'artists': [row[3].split(', ')[0]],  # Use first artist for API calls
                'duration_ms': row[4],
                'popularity': row[5],
                'explicit': row[6]
            })
        
        return songs
    
    finally:
        conn.close()

def retry_failed_songs():
    """Retry processing songs with zero credits"""
    logger.info("🔄 Starting retry process for songs with zero credits")
    
    # Get songs with no credits
    failed_songs = get_songs_with_zero_credits()
    
    if not failed_songs:
        print("✅ No songs with zero credits found!")
        return
    
    print(f"🔍 Found {len(failed_songs)} songs with zero credits:")
    for song in failed_songs:
        print(f"   • {song['name']} - {song['artist_name']}")
    
    print(f"\n🔄 Retrying credit retrieval...")
    
    conn = create_connection()
    if not conn:
        print("❌ Failed to connect to database")
        return
    
    try:
        successful = 0
        still_failed = 0
        
        for i, track in enumerate(failed_songs, 1):
            print(f"\n📊 Processing {i}/{len(failed_songs)}: {track['name']}")
            
            try:
                # Retry enrichment
                enriched_song = enrich_song_data(track, retry_count=2, delay=2)
                
                # Check if we got credits
                writers = enriched_song.get('writers', 'Failed to retrieve')
                producers = enriched_song.get('producers', 'Failed to retrieve')
                
                if (writers not in ['Failed to retrieve', 'Information not available', None] or 
                    producers not in ['Failed to retrieve', 'Information not available', None]):
                    
                    # We got some credits, update the database
                    # First, delete the existing song record
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM songs WHERE id = ?", (track['id'],))
                    
                    # Then insert with new credits
                    success, result = insert_song(enriched_song, conn)
                    if success:
                        successful += 1
                        print(f"   ✅ Success! Writers: {writers[:50]}..., Producers: {producers[:50]}...")
                    else:
                        still_failed += 1
                        print(f"   ❌ Database error: {result}")
                else:
                    still_failed += 1
                    print(f"   ❌ Still no credits found")
                
            except Exception as e:
                still_failed += 1
                logger.error(f"Error retrying {track['name']}: {e}")
                print(f"   ❌ Error: {e}")
    
    finally:
        conn.close()
    
    print(f"\n🎯 Retry Results:")
    print(f"✅ Successfully retrieved credits: {successful}")
    print(f"❌ Still failed: {still_failed}")
    print(f"📄 Detailed logs in: playlist_scraper.log")

if __name__ == "__main__":
    retry_failed_songs() 