#!/usr/bin/env python3
"""
Get Top Hip-Hop Producers from Database

Query the producer_genres table (created in phase 3) to get the top 20 
rap/hip-hop producers based on either:
a. Most songs in the database
b. Credits on most popular songs
"""

import os
import sys
import sqlite3
from typing import List, Dict, Tuple

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

class HipHopProducerQuery:
    """Query system to find top hip-hop producers"""
    
    def __init__(self):
        self.db_path = os.path.join(project_root, 'data', 'music_industry_production.db')
    
    def get_top_hiphop_producers_by_song_count(self, limit: int = 20) -> List[Dict]:
        """Get top hip-hop producers by number of songs they've produced"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = """
        SELECT 
            s.name as producer_name,
            pg.primary_genre,
            pg.confidence_score,
            pg.total_songs,
            pg.genre_percentage,
            COUNT(DISTINCT sc.song_id) as songs_in_db,
            AVG(songs.popularity) as avg_popularity
        FROM producer_genres pg
        JOIN songwriters s ON pg.producer_id = s.id
        JOIN song_credits sc ON s.id = sc.songwriter_id
        JOIN songs ON sc.song_id = songs.id
        WHERE pg.primary_genre = 'hip-hop' 
        AND sc.credit_type = 'producer'
        GROUP BY s.id, s.name, pg.primary_genre, pg.confidence_score, pg.total_songs, pg.genre_percentage
        ORDER BY songs_in_db DESC, avg_popularity DESC
        LIMIT ?
        """
        
        cursor.execute(query, (limit,))
        results = cursor.fetchall()
        
        producers = []
        for row in results:
            producers.append({
                'producer_name': row[0],
                'primary_genre': row[1],
                'confidence_score': row[2],
                'total_songs': row[3],
                'genre_percentage': row[4],
                'songs_in_db': row[5],
                'avg_popularity': row[6]
            })
        
        conn.close()
        return producers
    
    def get_top_hiphop_producers_by_popularity(self, limit: int = 20) -> List[Dict]:
        """Get top hip-hop producers by average popularity of their songs"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = """
        SELECT 
            s.name as producer_name,
            pg.primary_genre,
            pg.confidence_score,
            pg.total_songs,
            pg.genre_percentage,
            COUNT(DISTINCT sc.song_id) as songs_in_db,
            AVG(songs.popularity) as avg_popularity,
            MAX(songs.popularity) as max_popularity
        FROM producer_genres pg
        JOIN songwriters s ON pg.producer_id = s.id
        JOIN song_credits sc ON s.id = sc.songwriter_id
        JOIN songs ON sc.song_id = songs.id
        WHERE pg.primary_genre = 'hip-hop' 
        AND sc.credit_type = 'producer'
        GROUP BY s.id, s.name, pg.primary_genre, pg.confidence_score, pg.total_songs, pg.genre_percentage
        HAVING COUNT(DISTINCT sc.song_id) >= 2  -- At least 2 songs
        ORDER BY avg_popularity DESC, songs_in_db DESC
        LIMIT ?
        """
        
        cursor.execute(query, (limit,))
        results = cursor.fetchall()
        
        producers = []
        for row in results:
            producers.append({
                'producer_name': row[0],
                'primary_genre': row[1],
                'confidence_score': row[2],
                'total_songs': row[3],
                'genre_percentage': row[4],
                'songs_in_db': row[5],
                'avg_popularity': row[6],
                'max_popularity': row[7]
            })
        
        conn.close()
        return producers
    
    def get_combined_top_hiphop_producers(self, limit: int = 20) -> List[Dict]:
        """Get top hip-hop producers using combined scoring (song count + popularity)"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = """
        SELECT 
            s.name as producer_name,
            pg.primary_genre,
            pg.confidence_score,
            pg.total_songs,
            pg.genre_percentage,
            COUNT(DISTINCT sc.song_id) as songs_in_db,
            AVG(songs.popularity) as avg_popularity,
            MAX(songs.popularity) as max_popularity,
            -- Combined score: normalize both metrics and average them
            (COUNT(DISTINCT sc.song_id) * 0.6 + AVG(songs.popularity) * 0.4) as combined_score
        FROM producer_genres pg
        JOIN songwriters s ON pg.producer_id = s.id
        JOIN song_credits sc ON s.id = sc.songwriter_id
        JOIN songs ON sc.song_id = songs.id
        WHERE pg.primary_genre = 'hip-hop' 
        AND sc.credit_type = 'producer'
        GROUP BY s.id, s.name, pg.primary_genre, pg.confidence_score, pg.total_songs, pg.genre_percentage
        HAVING COUNT(DISTINCT sc.song_id) >= 2  -- At least 2 songs
        ORDER BY combined_score DESC
        LIMIT ?
        """
        
        cursor.execute(query, (limit,))
        results = cursor.fetchall()
        
        producers = []
        for row in results:
            producers.append({
                'producer_name': row[0],
                'primary_genre': row[1],
                'confidence_score': row[2],
                'total_songs': row[3],
                'genre_percentage': row[4],
                'songs_in_db': row[5],
                'avg_popularity': row[6],
                'max_popularity': row[7],
                'combined_score': row[8]
            })
        
        conn.close()
        return producers
    
    def display_producer_results(self, producers: List[Dict], title: str):
        """Display producer results in a formatted way"""
        
        print(f"\n🎤 {title}")
        print("=" * 80)
        
        for i, producer in enumerate(producers, 1):
            print(f"{i:2d}. {producer['producer_name']}")
            print(f"    Genre: {producer['primary_genre'].upper()} ({producer['genre_percentage']:.1f}% confidence)")
            print(f"    Songs in DB: {producer['songs_in_db']}")
            print(f"    Avg Popularity: {producer['avg_popularity']:.1f}")
            if 'max_popularity' in producer:
                print(f"    Max Popularity: {producer['max_popularity']}")
            if 'combined_score' in producer:
                print(f"    Combined Score: {producer['combined_score']:.1f}")
            print()
    
    def get_hiphop_producer_names(self, method: str = 'combined', limit: int = 20) -> List[str]:
        """Get just the producer names for use in batch URL collection"""
        
        if method == 'song_count':
            producers = self.get_top_hiphop_producers_by_song_count(limit)
        elif method == 'popularity':
            producers = self.get_top_hiphop_producers_by_popularity(limit)
        else:  # combined
            producers = self.get_combined_top_hiphop_producers(limit)
        
        return [p['producer_name'] for p in producers]

def main():
    """Main function to display top hip-hop producers"""
    
    print("🎵 TOP HIP-HOP PRODUCERS QUERY")
    print("=" * 60)
    
    query = HipHopProducerQuery()
    
    # Show all three methods
    print("\n1️⃣ BY SONG COUNT:")
    by_song_count = query.get_top_hiphop_producers_by_song_count(20)
    query.display_producer_results(by_song_count, "TOP 20 HIP-HOP PRODUCERS BY SONG COUNT")
    
    print("\n2️⃣ BY POPULARITY:")
    by_popularity = query.get_top_hiphop_producers_by_popularity(20)
    query.display_producer_results(by_popularity, "TOP 20 HIP-HOP PRODUCERS BY POPULARITY")
    
    print("\n3️⃣ BY COMBINED SCORE:")
    by_combined = query.get_combined_top_hiphop_producers(20)
    query.display_producer_results(by_combined, "TOP 20 HIP-HOP PRODUCERS BY COMBINED SCORE")
    
    # For use in batch URL collection
    print("\n🔗 PRODUCER NAMES FOR BATCH URL COLLECTION:")
    print("=" * 60)
    names = query.get_hiphop_producer_names('combined', 20)
    for i, name in enumerate(names, 1):
        print(f"{i:2d}. {name}")
    
    # Save names to a file for easy copying
    with open('top_hiphop_producers.txt', 'w') as f:
        for name in names:
            f.write(f'"{name}",\n')
    
    print(f"\n📋 Names saved to: top_hiphop_producers.txt")

if __name__ == "__main__":
    main() 