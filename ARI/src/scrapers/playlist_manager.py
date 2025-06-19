#!/usr/bin/env python3
"""
Playlist Collection Manager
Helps organize and analyze large-scale playlist collections with genre tagging
"""

import re
import sqlite3
from typing import Dict, List, Tuple
from datetime import datetime

class PlaylistManager:
    """Manage curated playlist collections with genre organization"""
    
    def __init__(self, db_name: str = "music_industry.db"):
        self.db_name = db_name
    
    def parse_curated_file(self, file_path: str) -> Dict[str, List[Dict]]:
        """Parse the curated playlists file and extract genre-organized URLs"""
        genres = {}
        current_genre = None
        
        with open(file_path, 'r') as f:
            for line_num, line in enumerate(f.readlines(), 1):
                line = line.strip()
                
                # Skip empty lines
                if not line:
                    continue
                
                # Detect genre headers
                if line.startswith('# ===') and '# 🏆' in line or '# 🎤' in line or '# 🤠' in line or '# 🎵' in line or '# 🔊' in line or '# 🎸' in line or '# 🌟' in line or '# 🎺' in line or '# 🌍' in line or '# 🎹' in line:
                    # Extract genre name
                    genre_match = re.search(r'# [🏆🎤🤠🎵🔊🎸🌟🎺🌍🎹] (.+)', line)
                    if genre_match:
                        current_genre = genre_match.group(1).strip()
                        if current_genre not in genres:
                            genres[current_genre] = []
                    continue
                
                # Skip comments and dividers
                if line.startswith('#'):
                    continue
                
                # Extract active playlist URLs
                if line.startswith('https://open.spotify.com/playlist/'):
                    # Parse URL and comment
                    parts = line.split('#', 1)
                    url = parts[0].strip()
                    comment = parts[1].strip() if len(parts) > 1 else ""
                    
                    playlist_id = url.split('/')[-1].split('?')[0]
                    status = "✅" if "✅" in comment else "pending"
                    
                    playlist_info = {
                        'url': url,
                        'playlist_id': playlist_id,
                        'comment': comment,
                        'status': status,
                        'line_number': line_num
                    }
                    
                    if current_genre:
                        genres[current_genre].append(playlist_info)
        
        return genres
    
    def get_database_stats(self) -> Dict:
        """Get current database statistics"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        stats = {}
        
        # Total counts
        cursor.execute("SELECT COUNT(DISTINCT id) FROM songs")
        stats['total_songs'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT name) FROM songwriters")
        stats['total_songwriters'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM playlist_songs")
        stats['total_positions'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT id) FROM playlists")
        stats['total_playlists'] = cursor.fetchone()[0]
        
        # Playlist breakdown
        cursor.execute("""
            SELECT p.name, COUNT(DISTINCT s.id) as songs, COUNT(DISTINCT sw.name) as songwriters
            FROM playlists p 
            JOIN playlist_songs ps ON p.id = ps.playlist_id 
            JOIN songs s ON ps.song_id = s.id 
            LEFT JOIN song_credits sc ON s.id = sc.song_id 
            LEFT JOIN songwriters sw ON sc.songwriter_id = sw.id 
            GROUP BY p.name 
            ORDER BY p.name
        """)
        stats['playlist_breakdown'] = cursor.fetchall()
        
        conn.close()
        return stats
    
    def analyze_collection(self, file_path: str) -> None:
        """Analyze the curated playlist collection"""
        print("🎵 PLAYLIST COLLECTION ANALYSIS")
        print("=" * 60)
        
        # Parse file
        genres = self.parse_curated_file(file_path)
        
        total_playlists = 0
        active_playlists = 0
        pending_playlists = 0
        
        for genre, playlists in genres.items():
            print(f"\n🎯 {genre.upper()}")
            print("-" * 40)
            
            genre_active = 0
            genre_pending = 0
            
            for playlist in playlists:
                status_icon = "✅" if playlist['status'] == "✅" else "⏳"
                print(f"{status_icon} {playlist['comment']}")
                
                if playlist['status'] == "✅":
                    genre_active += 1
                    active_playlists += 1
                else:
                    genre_pending += 1
                    pending_playlists += 1
                
                total_playlists += 1
            
            print(f"   Active: {genre_active} | Pending: {genre_pending}")
        
        print(f"\n📊 COLLECTION SUMMARY")
        print("=" * 30)
        print(f"Total playlists: {total_playlists}")
        print(f"✅ Active: {active_playlists}")
        print(f"⏳ Pending: {pending_playlists}")
        print(f"🎯 Genres: {len(genres)}")
        
        # Database stats
        db_stats = self.get_database_stats()
        print(f"\n💾 DATABASE STATUS")
        print("=" * 30)
        print(f"Songs: {db_stats['total_songs']:,}")
        print(f"Songwriters: {db_stats['total_songwriters']:,}")
        print(f"Playlists: {db_stats['total_playlists']}")
        print(f"Position entries: {db_stats['total_positions']:,}")
    
    def get_next_batch(self, file_path: str, batch_size: int = 10) -> List[str]:
        """Get the next batch of pending playlists to scrape"""
        genres = self.parse_curated_file(file_path)
        pending_urls = []
        
        for genre, playlists in genres.items():
            for playlist in playlists:
                if playlist['status'] != "✅" and len(pending_urls) < batch_size:
                    pending_urls.append(playlist['url'])
        
        return pending_urls
    
    def mark_as_complete(self, file_path: str, playlist_url: str) -> None:
        """Mark a playlist as complete in the curated file"""
        # This would require file editing - implement if needed
        pass

def main():
    """Interactive playlist management"""
    manager = PlaylistManager()
    
    print("🎵 Playlist Collection Manager")
    print("=" * 40)
    print("1. Analyze curated collection")
    print("2. Get next batch for scraping")
    print("3. Database statistics")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice == "1":
        manager.analyze_collection("curated_playlists.txt")
    
    elif choice == "2":
        batch_size = input("Batch size (default 10): ").strip()
        batch_size = int(batch_size) if batch_size.isdigit() else 10
        
        urls = manager.get_next_batch("curated_playlists.txt", batch_size)
        
        print(f"\n🎯 Next {len(urls)} playlists to scrape:")
        for i, url in enumerate(urls, 1):
            print(f"{i}. {url}")
        
        # Create temp file for batch scraping
        with open("next_batch.txt", "w") as f:
            f.write("# Next batch for scraping\n")
            for url in urls:
                f.write(f"{url}\n")
        
        print(f"\n✅ Saved to next_batch.txt")
        print(f"Run: python playlist_scraper_v2.py --file next_batch.txt")
    
    elif choice == "3":
        stats = manager.get_database_stats()
        print(f"\n💾 DATABASE STATISTICS")
        print("=" * 40)
        print(f"Total songs: {stats['total_songs']:,}")
        print(f"Total songwriters: {stats['total_songwriters']:,}")
        print(f"Total playlists: {stats['total_playlists']}")
        print(f"Total positions: {stats['total_positions']:,}")
        
        print(f"\n📋 PLAYLIST BREAKDOWN")
        print("-" * 40)
        for name, songs, songwriters in stats['playlist_breakdown']:
            print(f"{name}: {songs} songs, {songwriters} songwriters")

if __name__ == "__main__":
    main() 