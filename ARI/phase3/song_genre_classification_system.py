#!/usr/bin/env python3
"""
Song Genre Classification System

A streamlined approach to classifying individual songs using:
1. Spotify audio features (primary)
2. Artist genre inheritance (secondary)
3. Simple confidence-based reasoning

This system is designed to be efficient and effective without the complexity
of the artist classification system.
"""

import os
import sys
import json
import sqlite3
import requests
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from datetime import datetime
import time

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

@dataclass
class SongGenreProfile:
    """Song genre classification result"""
    song_id: int
    spotify_id: str
    title: str
    artist_names: List[str]
    primary_genre: str
    confidence_score: float
    secondary_genres: List[str]
    audio_features: Dict[str, float]
    artist_genres: List[str]
    classification_method: str
    processed_at: str

class SongGenreClassifier:
    """
    Streamlined song genre classification using audio features and artist inheritance
    """
    
    def __init__(self):
        # Initialize Spotify client using environment variables
        self.spotify_client_id = os.getenv('SPOTIFY_CLIENT_ID')
        self.spotify_client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
        
        if not self.spotify_client_id or not self.spotify_client_secret:
            raise ValueError("Spotify credentials not found. Please set SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET environment variables.")
        
        client_credentials_manager = SpotifyClientCredentials(
            client_id=self.spotify_client_id,
            client_secret=self.spotify_client_secret
        )
        self.spotify = spotipy.Spotify(client_credentials_manager=client_credentials_manager)
        
        # Initialize Last.fm client
        self.lastfm_api_key = os.getenv('LASTFM_API_KEY', 'b337bfd175ef8d4ff131a03537e72fb0')
        self.lastfm_shared_secret = os.getenv('LASTFM_SHARED_SECRET', '92b4f24deb3af5f551b80f08d92a2999')
        
        # Initialize Genius client
        self.genius_access_token = os.getenv('GENIUS_ACCESS_TOKEN')
        
        # Audio feature to genre mappings
        self.audio_feature_genres = {
            'electronic': {
                'danceability': (0.7, 1.0),
                'energy': (0.6, 1.0),
                'acousticness': (0.0, 0.3),
                'instrumentalness': (0.0, 1.0)
            },
            'hip-hop': {
                'danceability': (0.6, 1.0),
                'energy': (0.5, 1.0),
                'speechiness': (0.15, 1.0),
                'acousticness': (0.0, 0.4)
            },
            'rock': {
                'energy': (0.7, 1.0),
                'acousticness': (0.0, 0.5),
                'instrumentalness': (0.0, 0.8),
                'loudness': (-10, 0)
            },
            'country': {
                'acousticness': (0.3, 1.0),
                'valence': (0.4, 1.0),
                'danceability': (0.4, 0.8),
                'energy': (0.3, 0.8)
            },
            'pop': {
                'danceability': (0.5, 0.9),
                'energy': (0.4, 0.9),
                'valence': (0.3, 1.0),
                'acousticness': (0.0, 0.6)
            },
            'r&b': {
                'danceability': (0.6, 0.9),
                'energy': (0.3, 0.8),
                'valence': (0.2, 0.8),
                'acousticness': (0.0, 0.6)
            },
            'folk': {
                'acousticness': (0.6, 1.0),
                'energy': (0.0, 0.6),
                'instrumentalness': (0.0, 0.8),
                'valence': (0.2, 0.8)
            },
            'latin': {
                'danceability': (0.7, 1.0),
                'valence': (0.5, 1.0),
                'energy': (0.5, 1.0),
                'acousticness': (0.0, 0.7)
            },
            'alternative': {
                'energy': (0.4, 0.9),
                'valence': (0.2, 0.8),
                'acousticness': (0.0, 0.8),
                'danceability': (0.3, 0.8)
            }
        }
        
        # Genre hierarchy for inheritance logic
        self.genre_inheritance_map = {
            'HIP-HOP': 'hip-hop',
            'POP': 'pop',
            'COUNTRY': 'country',
            'ALTERNATIVE': 'alternative',
            'R&B': 'r&b',
            'ELECTRONIC': 'electronic',
            'ROCK': 'rock',
            'FOLK': 'folk',
            'LATIN': 'latin',
            'OTHER': 'alternative'  # Default fallback
        }
    
    def get_spotify_audio_features(self, spotify_id: str) -> Optional[Dict[str, float]]:
        """Get audio features from Spotify API"""
        
        try:
            features = self.spotify.audio_features([spotify_id])
            if features and features[0]:
                feature_data = features[0]
                return {
                    'danceability': feature_data.get('danceability', 0),
                    'energy': feature_data.get('energy', 0),
                    'speechiness': feature_data.get('speechiness', 0),
                    'acousticness': feature_data.get('acousticness', 0),
                    'instrumentalness': feature_data.get('instrumentalness', 0),
                    'liveness': feature_data.get('liveness', 0),
                    'valence': feature_data.get('valence', 0),
                    'loudness': feature_data.get('loudness', -10),
                    'tempo': feature_data.get('tempo', 120)
                }
        except Exception as e:
            print(f"   ⚠️  Spotify audio features error: {e}")
            return None
        
        return None
    
    def get_lastfm_track_tags(self, artist_name: str, track_name: str) -> Optional[List[Dict[str, Any]]]:
        """Get genre tags from Last.fm API"""
        
        try:
            # Clean artist and track names for API
            artist_clean = artist_name.strip().replace('&', 'and')
            track_clean = track_name.strip()
            
            # Get top tags for track
            url = 'https://ws.audioscrobbler.com/2.0/'
            params = {
                'method': 'track.getTopTags',
                'artist': artist_clean,
                'track': track_clean,
                'api_key': self.lastfm_api_key,
                'format': 'json'
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'toptags' in data and 'tag' in data['toptags']:
                    tags = data['toptags']['tag']
                    
                    # Ensure tags is a list
                    if isinstance(tags, dict):
                        tags = [tags]
                    
                    # Filter and normalize tags
                    genre_tags = []
                    for tag in tags[:10]:  # Top 10 tags
                        tag_name = tag.get('name', '').lower()
                        tag_count = int(tag.get('count', 0))
                        
                        # Filter relevant genre tags
                        if tag_count > 0 and len(tag_name) > 2:
                            genre_tags.append({
                                'name': tag_name,
                                'count': tag_count,
                                'url': tag.get('url', '')
                            })
                    
                    return genre_tags
                    
        except Exception as e:
            print(f"   ⚠️  Last.fm API error: {e}")
            
        return None
    
    def get_genius_track_info(self, artist_name: str, track_name: str) -> Optional[Dict[str, Any]]:
        """Get track information from Genius API"""
        
        if not self.genius_access_token:
            return None
        
        try:
            # Search for the song
            search_url = 'https://api.genius.com/search'
            headers = {'Authorization': f'Bearer {self.genius_access_token}'}
            params = {
                'q': f'{artist_name} {track_name}',
                'per_page': 1
            }
            
            response = requests.get(search_url, headers=headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('response', {}).get('hits'):
                    hit = data['response']['hits'][0]
                    result = hit.get('result', {})
                    
                    # Extract useful information
                    track_info = {
                        'title': result.get('full_title', ''),
                        'artist': result.get('artist_names', ''),
                        'album': result.get('album', {}).get('name', '') if result.get('album') else '',
                        'primary_artist': result.get('primary_artist', {}).get('name', ''),
                        'description': result.get('description', {}).get('plain', '') if result.get('description') else '',
                        'release_date': result.get('release_date_for_display', ''),
                        'url': result.get('url', '')
                    }
                    
                    return track_info
                    
        except Exception as e:
            print(f"   ⚠️  Genius API error: {e}")
            
        return None
    
    def normalize_genre_from_sources(self, lastfm_tags: List[Dict[str, Any]], 
                                   genius_info: Dict[str, Any]) -> Tuple[str, float]:
        """Normalize and classify genre from multiple sources"""
        
        # Genre mapping from various sources to our standard genres
        genre_mappings = {
            'hip hop': 'hip-hop',
            'hip-hop': 'hip-hop',
            'rap': 'hip-hop',
            'trap': 'hip-hop',
            'drill': 'hip-hop',
            'pop': 'pop',
            'pop rock': 'pop',
            'dance pop': 'pop',
            'country': 'country',
            'country pop': 'country',
            'alternative': 'alternative',
            'alternative rock': 'alternative',
            'indie': 'alternative',
            'indie rock': 'alternative',
            'rock': 'rock',
            'hard rock': 'rock',
            'metal': 'rock',
            'electronic': 'electronic',
            'edm': 'electronic',
            'house': 'electronic',
            'techno': 'electronic',
            'r&b': 'r&b',
            'rnb': 'r&b',
            'soul': 'r&b',
            'funk': 'r&b',
            'latin': 'latin',
            'reggaeton': 'latin',
            'salsa': 'latin',
            'bachata': 'latin',
            'folk': 'folk',
            'acoustic': 'folk',
            'singer-songwriter': 'folk'
        }
        
        genre_scores = {}
        
        # Process Last.fm tags
        if lastfm_tags:
            total_count = sum(tag['count'] for tag in lastfm_tags)
            
            for tag in lastfm_tags:
                tag_name = tag['name'].lower()
                tag_weight = tag['count'] / total_count if total_count > 0 else 0
                
                # Check direct mappings
                for source_genre, target_genre in genre_mappings.items():
                    if source_genre in tag_name:
                        genre_scores[target_genre] = genre_scores.get(target_genre, 0) + tag_weight
                        break
        
        # Process Genius description for genre hints
        if genius_info and genius_info.get('description'):
            description = genius_info['description'].lower()
            
            for source_genre, target_genre in genre_mappings.items():
                if source_genre in description:
                    genre_scores[target_genre] = genre_scores.get(target_genre, 0) + 0.1
        
        # Find the highest scoring genre
        if genre_scores:
            best_genre = max(genre_scores, key=genre_scores.get)
            confidence = min(genre_scores[best_genre], 1.0)
            return best_genre, confidence
        
        return 'alternative', 0.3  # Default fallback
    
    def classify_by_audio_features(self, audio_features: Dict[str, float]) -> Tuple[str, float, List[str]]:
        """Classify genre based on audio features"""
        
        genre_scores = {}
        
        # Calculate scores for each genre based on audio feature ranges
        for genre, feature_ranges in self.audio_feature_genres.items():
            score = 0
            total_features = len(feature_ranges)
            
            for feature_name, (min_val, max_val) in feature_ranges.items():
                feature_value = audio_features.get(feature_name, 0)
                
                # Normalize loudness for scoring
                if feature_name == 'loudness':
                    feature_value = max(-30, min(0, feature_value))  # Clamp to reasonable range
                    feature_value = (feature_value + 30) / 30  # Normalize to 0-1
                
                # Check if feature value falls within genre range
                if min_val <= feature_value <= max_val:
                    # Calculate how well it fits (closer to center = higher score)
                    center = (min_val + max_val) / 2
                    range_size = max_val - min_val
                    distance_from_center = abs(feature_value - center)
                    fit_score = 1 - (distance_from_center / (range_size / 2))
                    score += max(0, fit_score)
                
            # Average score for this genre
            genre_scores[genre] = score / total_features if total_features > 0 else 0
        
        # Get top genres
        sorted_genres = sorted(genre_scores.items(), key=lambda x: x[1], reverse=True)
        
        if not sorted_genres or sorted_genres[0][1] == 0:
            return 'alternative', 0.3, []
        
        primary_genre = sorted_genres[0][0]
        confidence = min(sorted_genres[0][1], 1.0)
        
        # Get secondary genres (score > 0.3)
        secondary_genres = [genre for genre, score in sorted_genres[1:] if score > 0.3]
        
        return primary_genre, confidence, secondary_genres
    
    def get_artist_genres_for_song(self, song_id: int) -> List[str]:
        """Get genres from all artists associated with this song"""
        
        db_path = os.path.join(project_root, 'data', 'music_industry_production.db')
        conn = sqlite3.connect(db_path)
        
        # Get artist genres from our previous classification
        query = """
        SELECT DISTINCT primary_genre
        FROM song_artists sa
        JOIN artists a ON sa.artist_id = a.id
        LEFT JOIN artist_genres ag ON a.id = ag.artist_id
        WHERE sa.song_id = ? AND ag.primary_genre IS NOT NULL
        """
        
        cursor = conn.execute(query, (song_id,))
        artist_genres = [row[0] for row in cursor.fetchall()]
        
        conn.close()
        return artist_genres
    
    def apply_artist_genre_inheritance(self, audio_genre: str, audio_confidence: float, 
                                     artist_genres: List[str]) -> Tuple[str, float, str]:
        """Apply artist genre inheritance logic"""
        
        if not artist_genres:
            return audio_genre, audio_confidence, 'audio_features_only'
        
        # Convert artist genres to song genre format
        song_format_artist_genres = []
        for artist_genre in artist_genres:
            if artist_genre.upper() in self.genre_inheritance_map:
                song_format_artist_genres.append(self.genre_inheritance_map[artist_genre.upper()])
        
        if not song_format_artist_genres:
            return audio_genre, audio_confidence, 'audio_features_only'
        
        # Check if audio classification matches any artist genre
        if audio_genre in song_format_artist_genres:
            # Strong match - boost confidence
            boosted_confidence = min(audio_confidence + 0.2, 1.0)
            return audio_genre, boosted_confidence, 'audio_features_with_artist_validation'
        
        # If audio confidence is low, prefer artist genre
        if audio_confidence < 0.5 and song_format_artist_genres:
            most_common_artist_genre = max(set(song_format_artist_genres), 
                                         key=song_format_artist_genres.count)
            return most_common_artist_genre, 0.7, 'artist_genre_inheritance'
        
        # Otherwise, stick with audio classification
        return audio_genre, audio_confidence, 'audio_features_primary'
    
    def classify_song(self, song_id: int, spotify_id: str, title: str, 
                     artist_names: List[str]) -> SongGenreProfile:
        """Classify a single song's genre using multiple sources"""
        
        print(f"🎵 Classifying: '{title}' by {', '.join(artist_names)}")
        
        # Initialize data containers
        classification_data = {
            'audio_features': {},
            'lastfm_tags': [],
            'genius_info': {},
            'artist_genres': [],
            'sources_used': []
        }
        
        # Get data from all sources
        primary_artist = artist_names[0] if artist_names else 'Unknown'
        
        # 1. Spotify Audio Features
        audio_features = self.get_spotify_audio_features(spotify_id)
        if audio_features:
            classification_data['audio_features'] = audio_features
            classification_data['sources_used'].append('spotify_audio')
            print(f"   🎧 Spotify: Audio features retrieved")
        
        # 2. Last.fm Tags
        lastfm_tags = self.get_lastfm_track_tags(primary_artist, title)
        if lastfm_tags:
            classification_data['lastfm_tags'] = lastfm_tags
            classification_data['sources_used'].append('lastfm')
            print(f"   🏷️  Last.fm: {len(lastfm_tags)} genre tags found")
        
        # 3. Genius Information
        genius_info = self.get_genius_track_info(primary_artist, title)
        if genius_info:
            classification_data['genius_info'] = genius_info
            classification_data['sources_used'].append('genius')
            print(f"   🧠 Genius: Track info retrieved")
        
        # 4. Artist Genre Inheritance
        artist_genres = self.get_artist_genres_for_song(song_id)
        if artist_genres:
            classification_data['artist_genres'] = artist_genres
            classification_data['sources_used'].append('artist_inheritance')
            print(f"   🎤 Artist genres: {', '.join(artist_genres)}")
        
        # Classify using multiple sources
        final_genre, final_confidence, method = self.multi_source_classification(classification_data)
        
        print(f"   ✅ {final_genre.upper()} ({final_confidence:.1%}) via {method}")
        
        return SongGenreProfile(
            song_id=song_id,
            spotify_id=spotify_id,
            title=title,
            artist_names=artist_names,
            primary_genre=final_genre,
            confidence_score=final_confidence,
            secondary_genres=[],
            audio_features=classification_data['audio_features'],
            artist_genres=classification_data['artist_genres'],
            classification_method=method,
            processed_at=datetime.now().isoformat()
        )
    
    def multi_source_classification(self, data: Dict[str, Any]) -> Tuple[str, float, str]:
        """Classify genre using multiple sources with weighted confidence"""
        
        genre_candidates = {}
        method_details = []
        
        # 1. Last.fm + Genius Analysis (highest priority for explicit genres)
        if data['lastfm_tags'] or data['genius_info']:
            api_genre, api_confidence = self.normalize_genre_from_sources(
                data['lastfm_tags'], data['genius_info']
            )
            if api_confidence > 0.5:
                genre_candidates['api_consensus'] = (api_genre, api_confidence * 0.9)
                method_details.append(f"API({api_genre}:{api_confidence:.1%})")
        
        # 2. Spotify Audio Features Analysis
        if data['audio_features']:
            audio_genre, audio_confidence, _ = self.classify_by_audio_features(data['audio_features'])
            if audio_confidence > 0.4:
                genre_candidates['spotify_audio'] = (audio_genre, audio_confidence * 0.8)
                method_details.append(f"Audio({audio_genre}:{audio_confidence:.1%})")
        
        # 3. Artist Genre Inheritance
        if data['artist_genres']:
            artist_genre = self.genre_inheritance_map.get(data['artist_genres'][0].upper(), 'alternative')
            genre_candidates['artist_inheritance'] = (artist_genre, 0.7)
            method_details.append(f"Artist({artist_genre}:70%)")
        
        # Select best classification
        if genre_candidates:
            # Check for consensus between sources
            genre_votes = {}
            for source, (genre, confidence) in genre_candidates.items():
                genre_votes[genre] = genre_votes.get(genre, 0) + confidence
            
            # Find the highest voted genre
            best_genre = max(genre_votes, key=genre_votes.get)
            total_confidence = min(genre_votes[best_genre], 1.0)
            
            # Determine method description
            participating_sources = [source for source, (genre, _) in genre_candidates.items() if genre == best_genre]
            
            if len(participating_sources) > 1:
                method = f"multi_source_consensus({'+'.join(participating_sources)})"
            else:
                method = f"single_source({participating_sources[0]})"
            
            return best_genre, total_confidence, method
        
        # Ultimate fallback
        return 'alternative', 0.3, 'fallback'
    
    def create_song_genres_table(self):
        """Create table to store song genre classifications"""
        
        db_path = os.path.join(project_root, 'data', 'music_industry_production.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS song_genres (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                song_id INTEGER NOT NULL,
                primary_genre TEXT NOT NULL,
                confidence_score REAL NOT NULL,
                secondary_genres TEXT,
                audio_features TEXT,
                artist_genres TEXT,
                classification_method TEXT,
                processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (song_id) REFERENCES songs (id),
                UNIQUE(song_id)
            )
        """)
        
        # Create index for performance
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_song_genres_song_id ON song_genres(song_id)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_song_genres_primary_genre ON song_genres(primary_genre)
        """)
        
        conn.commit()
        conn.close()
        
        print("✅ Song genres table created")
    
    def save_song_classification(self, profile: SongGenreProfile):
        """Save song classification to database"""
        
        db_path = os.path.join(project_root, 'data', 'music_industry_production.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO song_genres 
            (song_id, primary_genre, confidence_score, secondary_genres, audio_features, 
             artist_genres, classification_method, processed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            profile.song_id,
            profile.primary_genre,
            profile.confidence_score,
            json.dumps(profile.secondary_genres),
            json.dumps(profile.audio_features),
            json.dumps(profile.artist_genres),
            profile.classification_method,
            profile.processed_at
        ))
        
        conn.commit()
        conn.close()

class SongGenreBatchProcessor:
    """
    Batch processor for classifying all songs in the database
    """
    
    def __init__(self):
        self.classifier = SongGenreClassifier()
        self.results = []
        self.checkpoint_interval = 50  # Save every 50 songs
        
    def get_all_songs_for_classification(self) -> List[Dict[str, Any]]:
        """Get all songs that need genre classification"""
        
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
        LEFT JOIN song_genres sg ON s.id = sg.song_id
        WHERE sg.song_id IS NULL  -- Only unclassified songs
        GROUP BY s.id, s.spotify_id, s.title
        ORDER BY s.id
        """
        
        cursor = conn.execute(query)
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
    
    def process_all_songs(self):
        """Process all songs for genre classification"""
        
        # Create table if needed
        self.classifier.create_song_genres_table()
        
        # Get songs to process
        songs = self.get_all_songs_for_classification()
        
        print(f"🎵 SONG GENRE CLASSIFICATION BATCH PROCESSOR")
        print("=" * 70)
        print(f"📅 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🎵 Total Songs: {len(songs)}")
        print(f"🎯 Estimated Time: ~{(len(songs) * 3) // 60} minutes")
        print("=" * 70)
        
        input("\nPress Enter to begin song classification...")
        
        start_time = time.time()
        successful = 0
        failed = 0
        
        for i, song_data in enumerate(songs, 1):
            elapsed = time.time() - start_time
            eta = (elapsed / i) * (len(songs) - i) if i > 0 else 0
            
            print(f"\n🎵 [{i:4d}/{len(songs)}] Processing...")
            print(f"⏱️  Elapsed: {elapsed/60:.1f}m | ETA: {eta/60:.1f}m")
            print("-" * 50)
            
            try:
                # Classify song
                profile = self.classifier.classify_song(
                    song_data['song_id'],
                    song_data['spotify_id'],
                    song_data['title'],
                    song_data['artist_names']
                )
                
                # Save to database
                self.classifier.save_song_classification(profile)
                
                self.results.append(profile)
                successful += 1
                
                # Brief pause for API limits
                time.sleep(0.5)
                
            except Exception as e:
                print(f"❌ Error processing song: {e}")
                failed += 1
                
            # Checkpoint
            if i % self.checkpoint_interval == 0:
                print(f"💾 Checkpoint: {i}/{len(songs)} songs processed")
        
        # Final summary
        total_time = time.time() - start_time
        print(f"\n🎉 SONG GENRE CLASSIFICATION COMPLETE!")
        print("=" * 70)
        print(f"✅ Successful: {successful}/{len(songs)} ({successful/len(songs)*100:.1f}%)")
        print(f"❌ Failed: {failed}")
        print(f"⏱️  Total Time: {total_time/60:.1f} minutes")
        print(f"⚡ Average per song: {total_time/len(songs):.1f} seconds")
        
        return self.results
    
    def generate_song_genre_report(self) -> Dict[str, Any]:
        """Generate comprehensive song genre analysis report"""
        
        if not self.results:
            return {'error': 'No results to analyze'}
        
        # Analyze results
        genre_distribution = {}
        confidence_scores = []
        method_usage = {}
        
        for result in self.results:
            # Genre distribution
            genre = result.primary_genre
            genre_distribution[genre] = genre_distribution.get(genre, 0) + 1
            
            # Confidence scores
            confidence_scores.append(result.confidence_score)
            
            # Method usage
            method = result.classification_method
            method_usage[method] = method_usage.get(method, 0) + 1
        
        return {
            'total_songs_classified': len(self.results),
            'genre_distribution': dict(sorted(genre_distribution.items(), key=lambda x: x[1], reverse=True)),
            'average_confidence': sum(confidence_scores) / len(confidence_scores) * 100,
            'confidence_distribution': {
                'high_confidence_80_plus': len([c for c in confidence_scores if c >= 0.8]),
                'medium_confidence_60_79': len([c for c in confidence_scores if 0.6 <= c < 0.8]),
                'low_confidence_below_60': len([c for c in confidence_scores if c < 0.6])
            },
            'classification_methods': dict(sorted(method_usage.items(), key=lambda x: x[1], reverse=True))
        }

def main():
    """Main function for song genre classification"""
    
    print("🎵 SONG GENRE CLASSIFICATION SYSTEM")
    print("=" * 50)
    print("This will classify all songs in your database using:")
    print("• Spotify audio features")
    print("• Artist genre inheritance")
    print("• Confidence-based reasoning")
    
    proceed = input("\nProceed with song classification? (y/N): ")
    if proceed.lower() != 'y':
        print("Classification cancelled.")
        return
    
    processor = SongGenreBatchProcessor()
    results = processor.process_all_songs()
    
    # Generate report
    report = processor.generate_song_genre_report()
    
    print(f"\n📊 SONG GENRE CLASSIFICATION REPORT")
    print("=" * 50)
    print(f"Total Songs Classified: {report['total_songs_classified']}")
    print(f"Average Confidence: {report['average_confidence']:.1f}%")
    
    print(f"\n🎵 Genre Distribution:")
    for genre, count in list(report['genre_distribution'].items())[:10]:
        percentage = (count / report['total_songs_classified']) * 100
        print(f"   {genre.upper()}: {count} songs ({percentage:.1f}%)")
    
    print(f"\n📊 Classification Methods:")
    for method, count in report['classification_methods'].items():
        percentage = (count / report['total_songs_classified']) * 100
        print(f"   {method}: {count} songs ({percentage:.1f}%)")
    
    print("\n🎉 Song genre classification complete!")

if __name__ == "__main__":
    import time
    main() 