#!/usr/bin/env python3
"""
Producer & Songwriter Genre Classification System

Classifies producers and songwriters based on the genres of songs they've worked on.
Simple but effective: count song genres and assign primary genre based on majority.
"""

import os
import sys
import json
import sqlite3
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from datetime import datetime
from collections import Counter

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

@dataclass
class CreatorGenreProfile:
    """Genre profile for a producer or songwriter"""
    creator_id: int
    creator_name: str
    creator_type: str  # 'producer' or 'songwriter'
    primary_genre: str
    confidence_score: float
    genre_distribution: Dict[str, int]
    total_songs: int
    genre_percentage: float
    secondary_genres: List[str]
    processed_at: str

class ProducerSongwriterGenreClassifier:
    """
    Classify producers and songwriters based on the genres of songs they've worked on
    """
    
    def __init__(self):
        self.db_path = os.path.join(project_root, 'data', 'music_industry_production.db')
        
        # Minimum thresholds for classification
        self.min_songs_for_classification = 2  # Need at least 2 songs to classify
        self.high_confidence_threshold = 0.7  # 70%+ of songs in one genre = high confidence
        self.medium_confidence_threshold = 0.5  # 50%+ = medium confidence
    
    def get_producer_song_genres(self, producer_id: int) -> Dict[str, int]:
        """Get genre distribution for a producer's songs"""
        
        conn = sqlite3.connect(self.db_path)
        
        query = """
        SELECT sg.primary_genre, COUNT(*) as count
        FROM song_credits sc
        JOIN song_genres sg ON sc.song_id = sg.song_id
        WHERE sc.songwriter_id = ? AND sc.credit_type = 'producer'
        GROUP BY sg.primary_genre
        ORDER BY count DESC
        """
        
        cursor = conn.execute(query, (producer_id,))
        genre_counts = dict(cursor.fetchall())
        
        conn.close()
        return genre_counts
    
    def get_songwriter_song_genres(self, songwriter_id: int) -> Dict[str, int]:
        """Get genre distribution for a songwriter's songs"""
        
        conn = sqlite3.connect(self.db_path)
        
        query = """
        SELECT sg.primary_genre, COUNT(*) as count
        FROM song_credits sc
        JOIN song_genres sg ON sc.song_id = sg.song_id
        WHERE sc.songwriter_id = ? AND sc.credit_type = 'writer'
        GROUP BY sg.primary_genre
        ORDER BY count DESC
        """
        
        cursor = conn.execute(query, (songwriter_id,))
        genre_counts = dict(cursor.fetchall())
        
        conn.close()
        return genre_counts
    
    def calculate_genre_confidence(self, genre_distribution: Dict[str, int]) -> Tuple[str, float, List[str]]:
        """Calculate primary genre and confidence based on distribution"""
        
        if not genre_distribution:
            return 'unknown', 0.0, []
        
        total_songs = sum(genre_distribution.values())
        
        # Sort genres by count
        sorted_genres = sorted(genre_distribution.items(), key=lambda x: x[1], reverse=True)
        
        # Primary genre
        primary_genre = sorted_genres[0][0]
        primary_count = sorted_genres[0][1]
        
        # Calculate confidence as percentage of songs in primary genre
        confidence = primary_count / total_songs
        
        # Secondary genres (those with significant representation)
        secondary_genres = []
        for genre, count in sorted_genres[1:]:
            percentage = count / total_songs
            if percentage >= 0.15:  # 15% threshold for secondary genres
                secondary_genres.append(genre)
        
        return primary_genre, confidence, secondary_genres
    
    def classify_creator(self, creator_id: int, creator_name: str, creator_type: str) -> Optional[CreatorGenreProfile]:
        """Classify a single creator (producer or songwriter)"""
        
        # Get genre distribution
        if creator_type == 'producer':
            genre_distribution = self.get_producer_song_genres(creator_id)
        elif creator_type == 'songwriter':
            genre_distribution = self.get_songwriter_song_genres(creator_id)
        else:
            raise ValueError(f"Invalid creator_type: {creator_type}")
        
        # Check minimum songs threshold
        total_songs = sum(genre_distribution.values())
        if total_songs < self.min_songs_for_classification:
            return None
        
        # Calculate primary genre and confidence
        primary_genre, confidence, secondary_genres = self.calculate_genre_confidence(genre_distribution)
        
        # Calculate primary genre percentage
        primary_count = genre_distribution.get(primary_genre, 0)
        genre_percentage = (primary_count / total_songs) * 100
        
        return CreatorGenreProfile(
            creator_id=creator_id,
            creator_name=creator_name,
            creator_type=creator_type,
            primary_genre=primary_genre,
            confidence_score=confidence,
            genre_distribution=genre_distribution,
            total_songs=total_songs,
            genre_percentage=genre_percentage,
            secondary_genres=secondary_genres,
            processed_at=datetime.now().isoformat()
        )
    
    def get_all_producers(self) -> List[Tuple[int, str]]:
        """Get all producers from the database"""
        
        conn = sqlite3.connect(self.db_path)
        
        query = """
        SELECT DISTINCT s.id, s.name
        FROM songwriters s
        JOIN song_credits sc ON s.id = sc.songwriter_id
        WHERE sc.credit_type = 'producer'
        ORDER BY s.name
        """
        
        cursor = conn.execute(query)
        producers = cursor.fetchall()
        
        conn.close()
        return producers
    
    def get_all_songwriters(self) -> List[Tuple[int, str]]:
        """Get all songwriters from the database"""
        
        conn = sqlite3.connect(self.db_path)
        
        query = """
        SELECT DISTINCT s.id, s.name
        FROM songwriters s
        JOIN song_credits sc ON s.id = sc.songwriter_id
        WHERE sc.credit_type = 'writer'
        ORDER BY s.name
        """
        
        cursor = conn.execute(query)
        songwriters = cursor.fetchall()
        
        conn.close()
        return songwriters
    
    def create_creator_genres_tables(self):
        """Create tables to store producer and songwriter genre classifications"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Producer genres table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS producer_genres (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producer_id INTEGER NOT NULL,
                primary_genre TEXT NOT NULL,
                confidence_score REAL NOT NULL,
                genre_distribution TEXT NOT NULL,
                total_songs INTEGER NOT NULL,
                genre_percentage REAL NOT NULL,
                secondary_genres TEXT,
                processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (producer_id) REFERENCES songwriters (id),
                UNIQUE(producer_id)
            )
        """)
        
        # Songwriter genres table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS songwriter_genres (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                songwriter_id INTEGER NOT NULL,
                primary_genre TEXT NOT NULL,
                confidence_score REAL NOT NULL,
                genre_distribution TEXT NOT NULL,
                total_songs INTEGER NOT NULL,
                genre_percentage REAL NOT NULL,
                secondary_genres TEXT,
                processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (songwriter_id) REFERENCES songwriters (id),
                UNIQUE(songwriter_id)
            )
        """)
        
        # Create indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_producer_genres_producer_id ON producer_genres(producer_id)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_producer_genres_primary_genre ON producer_genres(primary_genre)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_songwriter_genres_songwriter_id ON songwriter_genres(songwriter_id)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_songwriter_genres_primary_genre ON songwriter_genres(primary_genre)
        """)
        
        conn.commit()
        conn.close()
        
        print("✅ Producer and songwriter genres tables created")
    
    def save_creator_classification(self, profile: CreatorGenreProfile):
        """Save creator classification to database"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        table_name = f"{profile.creator_type}_genres"
        id_column = f"{profile.creator_type}_id"
        
        cursor.execute(f"""
            INSERT OR REPLACE INTO {table_name}
            ({id_column}, primary_genre, confidence_score, genre_distribution, 
             total_songs, genre_percentage, secondary_genres, processed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            profile.creator_id,
            profile.primary_genre,
            profile.confidence_score,
            json.dumps(profile.genre_distribution),
            profile.total_songs,
            profile.genre_percentage,
            json.dumps(profile.secondary_genres),
            profile.processed_at
        ))
        
        conn.commit()
        conn.close()
    
    def process_all_creators(self, creator_type: str = 'both'):
        """Process all creators of specified type(s)"""
        
        # Create tables
        self.create_creator_genres_tables()
        
        results = {'producers': [], 'songwriters': []}
        
        if creator_type in ['both', 'producers']:
            print(f"\n🎵 PROCESSING PRODUCERS...")
            print("=" * 50)
            
            producers = self.get_all_producers()
            print(f"📊 Found {len(producers)} unique producers")
            
            processed_count = 0
            skipped_count = 0
            
            for producer_id, producer_name in producers:
                profile = self.classify_creator(producer_id, producer_name, 'producer')
                
                if profile:
                    self.save_creator_classification(profile)
                    results['producers'].append(profile)
                    processed_count += 1
                    
                    # Display classification
                    confidence_label = "HIGH" if profile.confidence_score >= 0.7 else "MED" if profile.confidence_score >= 0.5 else "LOW"
                    print(f"✅ {producer_name}: {profile.primary_genre.upper()} ({profile.genre_percentage:.1f}% - {confidence_label})")
                else:
                    skipped_count += 1
            
            print(f"\n📊 PRODUCER RESULTS:")
            print(f"   ✅ Classified: {processed_count}")
            print(f"   ⚠️  Skipped (< {self.min_songs_for_classification} songs): {skipped_count}")
        
        if creator_type in ['both', 'songwriters']:
            print(f"\n🎵 PROCESSING SONGWRITERS...")
            print("=" * 50)
            
            songwriters = self.get_all_songwriters()
            print(f"📊 Found {len(songwriters)} unique songwriters")
            
            processed_count = 0
            skipped_count = 0
            
            for songwriter_id, songwriter_name in songwriters:
                profile = self.classify_creator(songwriter_id, songwriter_name, 'songwriter')
                
                if profile:
                    self.save_creator_classification(profile)
                    results['songwriters'].append(profile)
                    processed_count += 1
                    
                    # Display classification
                    confidence_label = "HIGH" if profile.confidence_score >= 0.7 else "MED" if profile.confidence_score >= 0.5 else "LOW"
                    print(f"✅ {songwriter_name}: {profile.primary_genre.upper()} ({profile.genre_percentage:.1f}% - {confidence_label})")
                else:
                    skipped_count += 1
            
            print(f"\n📊 SONGWRITER RESULTS:")
            print(f"   ✅ Classified: {processed_count}")
            print(f"   ⚠️  Skipped (< {self.min_songs_for_classification} songs): {skipped_count}")
        
        return results
    
    def generate_comprehensive_report(self, results: Dict[str, List[CreatorGenreProfile]]) -> Dict[str, Any]:
        """Generate comprehensive report on creator genre classifications"""
        
        report = {
            'summary': {},
            'genre_distributions': {},
            'confidence_analysis': {},
            'top_creators_by_genre': {}
        }
        
        for creator_type, profiles in results.items():
            if not profiles:
                continue
            
            # Summary stats
            total_creators = len(profiles)
            avg_confidence = sum(p.confidence_score for p in profiles) / total_creators * 100
            avg_songs = sum(p.total_songs for p in profiles) / total_creators
            
            report['summary'][creator_type] = {
                'total_classified': total_creators,
                'average_confidence': avg_confidence,
                'average_songs_per_creator': avg_songs
            }
            
            # Genre distribution
            genre_counts = Counter(p.primary_genre for p in profiles)
            report['genre_distributions'][creator_type] = dict(genre_counts.most_common())
            
            # Confidence analysis
            high_conf = len([p for p in profiles if p.confidence_score >= 0.7])
            med_conf = len([p for p in profiles if 0.5 <= p.confidence_score < 0.7])
            low_conf = len([p for p in profiles if p.confidence_score < 0.5])
            
            report['confidence_analysis'][creator_type] = {
                'high_confidence_70_plus': high_conf,
                'medium_confidence_50_69': med_conf,
                'low_confidence_below_50': low_conf
            }
            
            # Top creators by genre
            genre_top_creators = {}
            for genre in genre_counts.keys():
                genre_creators = [p for p in profiles if p.primary_genre == genre]
                # Sort by total songs (most prolific)
                top_creators = sorted(genre_creators, key=lambda x: x.total_songs, reverse=True)[:5]
                genre_top_creators[genre] = [
                    {
                        'name': p.creator_name,
                        'total_songs': p.total_songs,
                        'genre_percentage': p.genre_percentage,
                        'confidence': p.confidence_score
                    } for p in top_creators
                ]
            
            report['top_creators_by_genre'][creator_type] = genre_top_creators
        
        return report

def main():
    """Main function to classify all producers and songwriters"""
    
    print("🎵 PRODUCER & SONGWRITER GENRE CLASSIFICATION")
    print("=" * 60)
    print("This will classify creators based on the genres of songs they've worked on.")
    
    classifier = ProducerSongwriterGenreClassifier()
    
    # Process all creators
    results = classifier.process_all_creators('both')
    
    # Generate comprehensive report
    report = classifier.generate_comprehensive_report(results)
    
    # Display final summary
    print(f"\n🎉 CLASSIFICATION COMPLETE!")
    print("=" * 60)
    
    for creator_type, summary in report['summary'].items():
        print(f"\n📊 {creator_type.upper()} SUMMARY:")
        print(f"   Total Classified: {summary['total_classified']}")
        print(f"   Average Confidence: {summary['average_confidence']:.1f}%")
        print(f"   Average Songs per Creator: {summary['average_songs_per_creator']:.1f}")
        
        print(f"\n🎵 Genre Distribution:")
        for genre, count in list(report['genre_distributions'][creator_type].items())[:8]:
            percentage = (count / summary['total_classified']) * 100
            print(f"      {genre.upper()}: {count} creators ({percentage:.1f}%)")
        
        print(f"\n📊 Confidence Distribution:")
        conf_analysis = report['confidence_analysis'][creator_type]
        print(f"      High (70%+): {conf_analysis['high_confidence_70_plus']} creators")
        print(f"      Medium (50-69%): {conf_analysis['medium_confidence_50_69']} creators")
        print(f"      Low (<50%): {conf_analysis['low_confidence_below_50']} creators")
    
    print(f"\n✅ Producer and songwriter genre classification complete!")
    
    return results, report

if __name__ == "__main__":
    main() 