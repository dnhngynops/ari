#!/usr/bin/env python3
"""
Fixed Spotify Audio Features Client
Uses User Authorization OAuth flow to access audio features endpoint
"""

import os
import sys
import json
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from typing import Dict, List, Optional, Any

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

class SpotifyAudioFeaturesClient:
    """
    Fixed Spotify client using User Authorization OAuth for audio features access
    """
    
    def __init__(self):
        # Get credentials from environment
        client_id = os.getenv('SPOTIFY_CLIENT_ID')
        client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
        
        if not client_id or not client_secret:
            raise ValueError("Spotify credentials not found in environment variables")
        
        # Use User Authorization OAuth flow for audio features access
        # This requires user consent but allows access to audio features
        scope = "user-read-private user-read-email"
        redirect_uri = "http://localhost:8888/callback"
        
        auth_manager = SpotifyOAuth(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
            scope=scope,
            cache_path=".spotify_cache"
        )
        
        self.sp = spotipy.Spotify(auth_manager=auth_manager)
        
        # Audio feature to genre mapping (enhanced)
        self.audio_feature_genres = {
            'electronic': {
                'danceability': (0.7, 1.0),
                'energy': (0.6, 1.0),
                'acousticness': (0.0, 0.3),
                'instrumentalness': (0.0, 1.0),
                'valence': (0.4, 1.0)
            },
            'hip-hop': {
                'danceability': (0.6, 1.0),
                'energy': (0.5, 1.0),
                'speechiness': (0.15, 1.0),
                'acousticness': (0.0, 0.4),
                'tempo': (70, 140)
            },
            'rock': {
                'energy': (0.7, 1.0),
                'acousticness': (0.0, 0.5),
                'instrumentalness': (0.0, 0.8),
                'loudness': (-10, 0),
                'tempo': (100, 180)
            },
            'country': {
                'acousticness': (0.3, 1.0),
                'valence': (0.4, 1.0),
                'danceability': (0.4, 0.8),
                'energy': (0.3, 0.8),
                'speechiness': (0.0, 0.2)
            },
            'pop': {
                'danceability': (0.5, 0.9),
                'energy': (0.4, 0.9),
                'valence': (0.3, 1.0),
                'acousticness': (0.0, 0.6),
                'speechiness': (0.0, 0.3)
            },
            'r&b': {
                'danceability': (0.6, 0.9),
                'energy': (0.3, 0.8),
                'valence': (0.2, 0.8),
                'acousticness': (0.0, 0.6),
                'speechiness': (0.0, 0.4)
            },
            'folk': {
                'acousticness': (0.6, 1.0),
                'energy': (0.0, 0.6),
                'instrumentalness': (0.0, 0.8),
                'valence': (0.2, 0.8),
                'tempo': (60, 130)
            },
            'latin': {
                'danceability': (0.7, 1.0),
                'valence': (0.5, 1.0),
                'energy': (0.5, 1.0),
                'acousticness': (0.0, 0.7),
                'tempo': (90, 180)
            },
            'alternative': {
                'energy': (0.4, 0.9),
                'valence': (0.2, 0.8),
                'acousticness': (0.0, 0.8),
                'danceability': (0.3, 0.8),
                'speechiness': (0.0, 0.3)
            },
            'jazz': {
                'acousticness': (0.4, 1.0),
                'energy': (0.2, 0.7),
                'instrumentalness': (0.1, 0.9),
                'valence': (0.2, 0.8),
                'tempo': (60, 200)
            }
        }
    
    def get_audio_features(self, spotify_id: str) -> Optional[Dict[str, float]]:
        """Get audio features for a track"""
        
        try:
            # Get audio features
            features = self.sp.audio_features([spotify_id])
            
            if not features or not features[0]:
                return None
            
            feature_data = features[0]
            
            # Extract relevant features
            audio_features = {
                'danceability': feature_data.get('danceability', 0),
                'energy': feature_data.get('energy', 0),
                'speechiness': feature_data.get('speechiness', 0),
                'acousticness': feature_data.get('acousticness', 0),
                'instrumentalness': feature_data.get('instrumentalness', 0),
                'valence': feature_data.get('valence', 0),
                'tempo': feature_data.get('tempo', 0),
                'loudness': feature_data.get('loudness', 0)
            }
            
            return audio_features
            
        except Exception as e:
            print(f"   ❌ Error getting audio features: {e}")
            return None
    
    def classify_by_audio_features(self, audio_features: Dict[str, float]) -> tuple:
        """Classify genre based on audio features"""
        
        genre_scores = {}
        
        # Calculate scores for each genre based on audio feature ranges
        for genre, feature_ranges in self.audio_feature_genres.items():
            score = 0
            total_features = len(feature_ranges)
            
            for feature_name, (min_val, max_val) in feature_ranges.items():
                feature_value = audio_features.get(feature_name, 0)
                
                # Normalize loudness and tempo for scoring
                if feature_name == 'loudness':
                    feature_value = max(-30, min(0, feature_value))  # Clamp to reasonable range
                    feature_value = (feature_value + 30) / 30  # Normalize to 0-1
                elif feature_name == 'tempo':
                    feature_value = min(200, max(60, feature_value))  # Clamp to reasonable range
                    feature_value = (feature_value - 60) / 140  # Normalize to 0-1
                
                # Check if feature value falls within genre range
                if feature_name in ['tempo', 'loudness']:
                    # For tempo and loudness, use original values
                    original_value = audio_features.get(feature_name, 0)
                    if min_val <= original_value <= max_val:
                        # Calculate how well it fits (closer to center = higher score)
                        center = (min_val + max_val) / 2
                        range_size = max_val - min_val
                        distance_from_center = abs(original_value - center)
                        fit_score = 1 - (distance_from_center / (range_size / 2))
                        score += max(0, fit_score)
                else:
                    # For normalized features (0-1)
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
    
    def test_audio_features(self, spotify_id: str) -> Dict[str, Any]:
        """Test audio features extraction for a song"""
        
        try:
            # Get track info
            track = self.sp.track(spotify_id)
            track_name = track['name']
            artist_name = track['artists'][0]['name']
            
            print(f"🎵 Testing: '{track_name}' by {artist_name}")
            print(f"🆔 Spotify ID: {spotify_id}")
            
            # Get audio features
            audio_features = self.get_audio_features(spotify_id)
            
            if audio_features:
                print(f"✅ Audio features retrieved successfully!")
                
                # Show key features
                print(f"   🎯 Danceability: {audio_features['danceability']:.3f}")
                print(f"   ⚡ Energy: {audio_features['energy']:.3f}")
                print(f"   🎤 Speechiness: {audio_features['speechiness']:.3f}")
                print(f"   🎸 Acousticness: {audio_features['acousticness']:.3f}")
                print(f"   😊 Valence: {audio_features['valence']:.3f}")
                print(f"   🎵 Tempo: {audio_features['tempo']:.0f} BPM")
                print(f"   🔊 Loudness: {audio_features['loudness']:.1f} dB")
                
                # Classify genre
                genre, confidence, secondary = self.classify_by_audio_features(audio_features)
                print(f"   🎭 Classified as: {genre.upper()} ({confidence:.1%})")
                
                if secondary:
                    print(f"   📋 Secondary genres: {', '.join(secondary)}")
                
                return {
                    'track_name': track_name,
                    'artist_name': artist_name,
                    'spotify_id': spotify_id,
                    'audio_features': audio_features,
                    'genre': genre,
                    'confidence': confidence,
                    'secondary_genres': secondary,
                    'success': True
                }
            else:
                print(f"❌ Failed to get audio features")
                return {'success': False, 'error': 'No audio features'}
                
        except Exception as e:
            print(f"❌ Error testing audio features: {e}")
            return {'success': False, 'error': str(e)}

def test_spotify_audio_features_fix():
    """Test the fixed Spotify audio features client"""
    
    print("🎵 TESTING FIXED SPOTIFY AUDIO FEATURES")
    print("=" * 60)
    print("This will test the User Authorization OAuth flow for audio features access")
    print("You may need to authorize the app in your browser...")
    print()
    
    try:
        # Initialize client
        client = SpotifyAudioFeaturesClient()
        
        # Test with some popular songs
        test_songs = [
            "6dOtVTDdiauQNBQEDOtlAB",  # Billie Eilish - BIRDS OF A FEATHER
            "7ne4VBA60CxGM75vw0EYad",  # Gracie Abrams - That's So True
            "2plbrEY59IikOBgBGLjaoe",  # Bruno Mars, Lady Gaga - Die With A Smile
        ]
        
        successful_tests = 0
        
        for i, spotify_id in enumerate(test_songs, 1):
            print(f"\n🧪 Test {i}/{len(test_songs)}")
            print("-" * 40)
            
            result = client.test_audio_features(spotify_id)
            
            if result.get('success'):
                successful_tests += 1
            
            print()
        
        print("=" * 60)
        print(f"📊 TEST RESULTS: {successful_tests}/{len(test_songs)} successful")
        
        if successful_tests == len(test_songs):
            print("✅ Spotify audio features are working perfectly!")
            print("🚀 Ready to use for Phase 3 song classification!")
        elif successful_tests > 0:
            print("⚠️  Spotify audio features partially working")
            print("🔧 May need additional debugging")
        else:
            print("❌ Spotify audio features not working")
            print("🔧 Need to debug OAuth flow")
        
        return successful_tests == len(test_songs)
        
    except Exception as e:
        print(f"❌ Error initializing Spotify client: {e}")
        return False

if __name__ == "__main__":
    test_spotify_audio_features_fix() 