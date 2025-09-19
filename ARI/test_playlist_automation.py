#!/usr/bin/env python3
"""
Test Playlist Automation - POLLEN Editorial Playlist
Tests the core automation logic: read editorial playlist songs, create new personal playlist with date
"""

import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv
from datetime import datetime
from typing import List, Dict

# Load environment variables
load_dotenv()

def get_editorial_playlist_tracks(sp: spotipy.Spotify, playlist_id: str) -> List[Dict]:
    """Get all tracks from an editorial playlist"""
    print(f"📖 Reading tracks from editorial playlist: {playlist_id}")
    
    tracks = []
    offset = 0
    limit = 50
    
    while True:
        try:
            results = sp.playlist_tracks(playlist_id, offset=offset, limit=limit)
            
            for item in results['items']:
                if item['track'] and item['track']['id']:  # Valid track
                    track_info = {
                        'id': item['track']['id'],
                        'name': item['track']['name'],
                        'artists': [artist['name'] for artist in item['track']['artists']],
                        'uri': item['track']['uri']
                    }
                    tracks.append(track_info)
            
            # Check if we've got all tracks
            if len(results['items']) < limit:
                break
                
            offset += limit
            
        except Exception as e:
            print(f"❌ Error reading tracks: {e}")
            break
    
    print(f"✅ Found {len(tracks)} tracks")
    return tracks

def create_personal_playlist(sp: spotipy.Spotify, playlist_name: str, description: str = "") -> str:
    """Create a new personal playlist and return its ID"""
    print(f"🆕 Creating new playlist: {playlist_name}")
    
    try:
        user_id = sp.current_user()['id']
        
        playlist = sp.user_playlist_create(
            user=user_id,
            name=playlist_name,
            public=True,  # Make it public so it matches your other playlists
            collaborative=False,
            description=description
        )
        
        playlist_id = playlist['id']
        playlist_url = playlist['external_urls']['spotify']
        
        print(f"✅ Created playlist successfully!")
        print(f"   ID: {playlist_id}")
        print(f"   URL: {playlist_url}")
        
        return playlist_id
        
    except Exception as e:
        print(f"❌ Error creating playlist: {e}")
        return None

def add_tracks_to_playlist(sp: spotipy.Spotify, playlist_id: str, tracks: List[Dict]) -> bool:
    """Add tracks to a playlist (handles Spotify's 100-track limit per request)"""
    print(f"🎵 Adding {len(tracks)} tracks to playlist...")
    
    try:
        # Spotify allows max 100 tracks per request
        track_uris = [track['uri'] for track in tracks]
        batch_size = 100
        added_count = 0
        
        for i in range(0, len(track_uris), batch_size):
            batch = track_uris[i:i + batch_size]
            
            sp.playlist_add_items(playlist_id, batch)
            added_count += len(batch)
            
            print(f"   ✅ Added batch {i//batch_size + 1}: {len(batch)} tracks")
        
        print(f"✅ Successfully added all {added_count} tracks!")
        return True
        
    except Exception as e:
        print(f"❌ Error adding tracks: {e}")
        return False

def test_editorial_automation():
    """Test the automation with Today's Top Hits editorial playlist"""
    
    print("🧪 TESTING PLAYLIST AUTOMATION - TODAY'S TOP HITS")
    print("=" * 60)
    
    # Editorial playlist details - Using Today's Top Hits (more reliable for testing)
    editorial_playlist_id = "37i9dQZF1DXcBWIGoYBM5M"  # Today's Top Hits
    editorial_url = f"https://open.spotify.com/playlist/{editorial_playlist_id}"
    
    # Generate dated playlist name
    today = datetime.now().strftime("%Y-%m-%d")
    new_playlist_name = f"todays-top-hits-test ({today})"
    
    print(f"📋 Source: Today's Top Hits Editorial Playlist")
    print(f"   URL: {editorial_url}")
    print(f"🆕 Target: {new_playlist_name}")
    print()
    
    # Get credentials
    client_id = os.getenv('SPOTIFY_CLIENT_ID')
    client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
    
    if not client_id or not client_secret:
        print("❌ Missing Spotify credentials in .env file")
        return False
    
    # Set up OAuth with playlist modification scope
    scope = "playlist-read-private playlist-read-collaborative playlist-modify-public playlist-modify-private"
    redirect_uri = "http://localhost:8888/callback"
    
    try:
        # Create OAuth object
        auth_manager = SpotifyOAuth(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
            scope=scope,
            cache_path=".spotify_oauth_cache"
        )
        
        # Create Spotify client
        sp = spotipy.Spotify(auth_manager=auth_manager)
        
        print("🔐 OAuth authentication successful!")
        
        # Step 1: Get editorial playlist info
        try:
            editorial_playlist = sp.playlist(editorial_playlist_id)
            print(f"📖 Editorial Playlist Info:")
            print(f"   Name: {editorial_playlist['name']}")
            print(f"   Description: {editorial_playlist['description'][:100]}...")
            print(f"   Total Tracks: {editorial_playlist['tracks']['total']}")
            print()
        except Exception as e:
            print(f"❌ Error accessing editorial playlist: {e}")
            return False
        
        # Step 2: Read all tracks from editorial playlist
        tracks = get_editorial_playlist_tracks(sp, editorial_playlist_id)
        
        if not tracks:
            print("❌ No tracks found in editorial playlist")
            return False
        
        print(f"📄 Sample tracks:")
        for i, track in enumerate(tracks[:5], 1):
            artists = ", ".join(track['artists'])
            print(f"   {i}. {track['name']} - {artists}")
        if len(tracks) > 5:
            print(f"   ... and {len(tracks) - 5} more tracks")
        print()
        
        # Step 3: Create new personal playlist
        description = f"Automated copy of Today's Top Hits editorial playlist from {today}"
        new_playlist_id = create_personal_playlist(sp, new_playlist_name, description)
        
        if not new_playlist_id:
            print("❌ Failed to create new playlist")
            return False
        
        # Step 4: Add all tracks to new playlist
        success = add_tracks_to_playlist(sp, new_playlist_id, tracks)
        
        if success:
            print(f"\n🎉 AUTOMATION TEST SUCCESSFUL!")
            print("=" * 50)
            print(f"✅ Created: {new_playlist_name}")
            print(f"✅ Added: {len(tracks)} tracks")
            print(f"✅ URL: https://open.spotify.com/playlist/{new_playlist_id}")
            
            print(f"\n💡 This proves the automation logic works!")
            print(f"   On Friday, we can use this same process for:")
            print(f"   • New Music Friday")
            print(f"   • Rap Caviar") 
            print(f"   • All your other editorial playlists")
            
            return True
        else:
            print("❌ Failed to add tracks to playlist")
            return False
            
    except Exception as e:
        print(f"❌ Authentication or API error: {e}")
        return False

def main():
    """Main function"""
    success = test_editorial_automation()
    
    if success:
        print(f"\n🚀 READY FOR FRIDAY!")
        print("The automation system is working perfectly.")
    else:
        print(f"\n❌ TEST FAILED")
        print("Need to debug the issues before Friday.")

if __name__ == "__main__":
    main() 