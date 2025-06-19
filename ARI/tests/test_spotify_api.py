#!/usr/bin/env python3
"""
Test Spotify Web API for available track metadata
"""

import os
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# API configuration
SPOTIFY_CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID')
SPOTIFY_CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET')

# Initialize Spotify client
sp = spotipy.Spotify(auth_manager=SpotifyClientCredentials(
    client_id=SPOTIFY_CLIENT_ID, 
    client_secret=SPOTIFY_CLIENT_SECRET
))

def explore_track_metadata(spotify_id):
    """Explore all available metadata for a track"""
    print(f"🔍 Exploring track metadata for Spotify ID: {spotify_id}")
    
    try:
        # Get basic track info
        track = sp.track(spotify_id)
        print("\n📊 Basic Track Info:")
        print(f"   Name: {track['name']}")
        print(f"   Artists: {[artist['name'] for artist in track['artists']]}")
        print(f"   Album: {track['album']['name']}")
        print(f"   Popularity: {track['popularity']}")
        
        # Get audio features
        print("\n🎵 Audio Features:")
        features = sp.audio_features(spotify_id)[0]
        if features:
            for key, value in features.items():
                if key not in ['type', 'id', 'uri', 'track_href', 'analysis_url']:
                    print(f"   {key}: {value}")
        
        # Get audio analysis (more detailed)
        print("\n🔬 Audio Analysis Available: Yes")
        
        # Try to find any credit-related fields
        print("\n🔍 Looking for credit-related fields...")
        
        def search_for_credits(obj, path=""):
            """Recursively search for credit-related fields"""
            if isinstance(obj, dict):
                for key, value in obj.items():
                    current_path = f"{path}.{key}" if path else key
                    if any(word in key.lower() for word in ['credit', 'writer', 'producer', 'composer', 'author']):
                        print(f"   🎯 Found potential credit field: {current_path} = {value}")
                    if isinstance(value, (dict, list)):
                        search_for_credits(value, current_path)
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    current_path = f"{path}[{i}]"
                    if isinstance(item, (dict, list)):
                        search_for_credits(item, current_path)
        
        search_for_credits(track)
        
        # Check album info for credits
        print("\n📀 Album Info (checking for credits):")
        album_id = track['album']['id']
        album = sp.album(album_id)
        search_for_credits(album, "album")
        
        # Look for artist info
        print("\n👤 Artist Info:")
        for artist in track['artists']:
            artist_info = sp.artist(artist['id'])
            print(f"   {artist_info['name']}: {artist_info.get('genres', [])} (followers: {artist_info['followers']['total']})")
        
        print("\n📋 Full Track JSON (for manual inspection):")
        print(json.dumps(track, indent=2)[:1000] + "..." if len(json.dumps(track, indent=2)) > 1000 else json.dumps(track, indent=2))
        
    except Exception as e:
        print(f"❌ Error exploring track: {e}")

def main():
    # Test on "DON'T WANNA GO HOME" by Adrien Nunez
    spotify_id = "3ZuIruaanYV4SRdVM9cLUM"
    explore_track_metadata(spotify_id)

if __name__ == "__main__":
    main() 