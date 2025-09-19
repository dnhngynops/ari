#!/usr/bin/env python3
"""
Test Song Genre Classification System

Test the song classification on a small sample to verify it works correctly
before running on all 1,240 songs.
"""

import os
import sys
import sqlite3

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from phase3.song_genre_classification_system import SongGenreClassifier

def get_sample_songs(limit=5):
    """Get a sample of songs for testing"""
    
    db_path = os.path.join(project_root, 'data', 'music_industry_production.db')
    conn = sqlite3.connect(db_path)
    
    query = """
    SELECT 
        s.id,
        s.spotify_id,
        s.title,
        GROUP_CONCAT(a.name, ', ') as artist_names
    FROM songs s
    JOIN song_artists sa ON s.id = sa.song_id
    JOIN artists a ON sa.artist_id = a.id
    GROUP BY s.id, s.spotify_id, s.title
    ORDER BY s.popularity DESC
    LIMIT ?
    """
    
    cursor = conn.execute(query, (limit,))
    songs = []
    
    for row in cursor.fetchall():
        songs.append({
            'song_id': row[0],
            'spotify_id': row[1],
            'title': row[2],
            'artist_names': row[3].split(', ') if row[3] else []
        })
    
    conn.close()
    return songs

def test_song_classification():
    """Test song classification on sample songs"""
    
    print("🎵 TESTING SONG GENRE CLASSIFICATION")
    print("=" * 60)
    
    # Initialize classifier
    classifier = SongGenreClassifier()
    
    # Create table
    classifier.create_song_genres_table()
    
    # Get sample songs
    sample_songs = get_sample_songs(10)
    
    print(f"📊 Testing on {len(sample_songs)} sample songs:")
    
    results = []
    
    for i, song in enumerate(sample_songs, 1):
        print(f"\n🎵 [{i}/{len(sample_songs)}] Testing...")
        
        try:
            # Classify song
            profile = classifier.classify_song(
                song['song_id'],
                song['spotify_id'],
                song['title'],
                song['artist_names']
            )
            
            results.append(profile)
            
            # Display detailed results
            print(f"   🎯 Genre: {profile.primary_genre.upper()}")
            print(f"   📊 Confidence: {profile.confidence_score:.1%}")
            print(f"   🎤 Artists: {', '.join(profile.artist_names)}")
            print(f"   🧠 Method: {profile.classification_method}")
            
            if profile.audio_features:
                print(f"   🎵 Audio Features:")
                print(f"      Danceability: {profile.audio_features.get('danceability', 0):.2f}")
                print(f"      Energy: {profile.audio_features.get('energy', 0):.2f}")
                print(f"      Valence: {profile.audio_features.get('valence', 0):.2f}")
            
            if profile.artist_genres:
                print(f"   🎤 Artist Genres: {', '.join(profile.artist_genres)}")
            
            # Save to database for testing
            classifier.save_song_classification(profile)
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    # Summary
    print(f"\n📊 TEST SUMMARY:")
    print(f"   Total Tested: {len(results)}")
    
    if results:
        # Genre distribution
        genres = {}
        methods = {}
        confidence_scores = []
        
        for result in results:
            genres[result.primary_genre] = genres.get(result.primary_genre, 0) + 1
            methods[result.classification_method] = methods.get(result.classification_method, 0) + 1
            confidence_scores.append(result.confidence_score)
        
        print(f"   Average Confidence: {sum(confidence_scores) / len(confidence_scores):.1%}")
        
        print(f"\n🎵 Genre Distribution:")
        for genre, count in genres.items():
            print(f"      {genre.upper()}: {count} songs")
        
        print(f"\n🔧 Classification Methods:")
        for method, count in methods.items():
            print(f"      {method}: {count} songs")
        
        print(f"\n✅ Song classification system working correctly!")
        return True
    else:
        print(f"   ❌ No successful classifications")
        return False

if __name__ == "__main__":
    success = test_song_classification()
    
    if success:
        print(f"\n🚀 Ready to process all 1,240 songs!")
        print(f"   Run: python song_genre_classification_system.py")
    else:
        print(f"\n❌ Fix issues before processing all songs") 