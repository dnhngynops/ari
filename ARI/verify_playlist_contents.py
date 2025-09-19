#!/usr/bin/env python3
"""
Verify Playlist Contents
Shows the first few songs from each playlist in curated_playlists.txt to verify we're looking at the right data
"""

import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def load_curated_playlists(file_path: str = "data/curated_playlists.txt") -> list:
    """Load playlist URLs from curated_playlists.txt"""
    playlist_urls = []
    
    if not os.path.exists(file_path):
        print(f"❌ Curated playlists file not found: {file_path}")
        return []
    
    print(f"📄 Loading playlists from: {file_path}")
    
    with open(file_path, 'r') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue
            
            # Extract URL (before any # comment)
            url = line.split('#')[0].strip()
            
            # Validate URL
            if url.startswith('https://open.spotify.com/playlist/'):
                playlist_urls.append(url)
    
    print(f"📊 Found {len(playlist_urls)} valid playlist URLs")
    return playlist_urls

def show_playlist_contents(sp: spotipy.Spotify, playlist_urls: list, songs_to_show: int = 5):
    """Show the contents of each playlist for verification"""
    
    print(f"\n🎵 PLAYLIST CONTENTS VERIFICATION")
    print("=" * 80)
    print(f"Showing first {songs_to_show} songs from each playlist")
    print()
    
    for i, url in enumerate(playlist_urls, 1):
        playlist_id = url.split('/')[-1].split('?')[0]
        
        try:
            # Get playlist info
            playlist = sp.playlist(playlist_id)
            name = playlist['name']
            total_tracks = playlist['tracks']['total']
            
            print(f"{i:2d}. 📋 {name}")
            print(f"     Total tracks: {total_tracks}")
            print(f"     URL: {url}")
            print(f"     ID: {playlist_id}")
            
            # Get first few tracks
            tracks = sp.playlist_tracks(playlist_id, limit=songs_to_show)
            
            if tracks['items']:
                print(f"     🎵 First {len(tracks['items'])} songs:")
                for j, item in enumerate(tracks['items'], 1):
                    if item['track']:
                        track = item['track']
                        song_name = track['name']
                        artist_name = track['artists'][0]['name'] if track['artists'] else 'Unknown'
                        print(f"        {j}. {song_name} - {artist_name}")
                    else:
                        print(f"        {j}. [Track unavailable]")
            else:
                print(f"     ⚠️ No tracks found")
            
            print()
            
        except Exception as e:
            print(f"     ❌ Error accessing playlist: {e}")
            print()

def main():
    print("🔍 Playlist Contents Verification Tool")
    print("=" * 50)
    
    # Get credentials
    client_id = os.getenv('SPOTIFY_CLIENT_ID')
    client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
    
    if not client_id or not client_secret:
        print("❌ Missing Spotify credentials in .env file")
        return
    
    # Set up OAuth
    scope = "playlist-read-private playlist-read-collaborative"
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
        
        # Load curated playlists
        playlist_urls = load_curated_playlists()
        
        if not playlist_urls:
            print("❌ No playlist URLs found")
            return
        
        # Show playlist contents
        songs_to_show = 3  # Show first 3 songs from each playlist
        show_playlist_contents(sp, playlist_urls, songs_to_show)
        
        print("✅ Verification completed!")
        print("\n💡 Next steps:")
        print("   1. Confirm these are the correct playlists with current content")
        print("   2. If any playlist shows wrong content, check the URLs in curated_playlists.txt")
        print("   3. Once verified, we can build the automation system!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main() 