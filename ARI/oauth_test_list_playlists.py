#!/usr/bin/env python3
"""
Simple Spotify OAuth Test - List User's Playlists
Tests OAuth authentication and playlist access
"""

import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    print("🎵 Spotify OAuth Test - List Your Playlists")
    print("=" * 50)
    
    # Get credentials from environment
    client_id = os.getenv('SPOTIFY_CLIENT_ID')
    client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
    
    if not client_id or not client_secret:
        print("❌ Missing Spotify credentials in .env file")
        return
    
    print(f"✅ Client ID found: {client_id[:8]}...")
    print(f"✅ Client Secret found: {client_secret[:8]}...")
    
    # Set up OAuth with required scopes
    scope = "playlist-read-private playlist-read-collaborative"
    redirect_uri = "http://localhost:8888/callback"
    
    print(f"\n🔐 OAuth Configuration:")
    print(f"   Scopes: {scope}")
    print(f"   Redirect URI: {redirect_uri}")
    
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
        
        print(f"\n🚀 Attempting to authenticate...")
        
        # Get user info first
        user = sp.current_user()
        print(f"✅ Successfully authenticated!")
        print(f"   User: {user['display_name']} ({user['id']})")
        print(f"   Followers: {user['followers']['total']}")
        
        # Get user's playlists
        print(f"\n📋 Fetching your playlists...")
        playlists = sp.current_user_playlists(limit=50)
        
        print(f"✅ Found {playlists['total']} playlists:")
        print("-" * 60)
        
        for i, playlist in enumerate(playlists['items'], 1):
            name = playlist['name']
            tracks = playlist['tracks']['total']
            public = "Public" if playlist['public'] else "Private"
            owner = playlist['owner']['display_name']
            
            print(f"{i:2d}. {name}")
            print(f"     {tracks} tracks | {public} | Owner: {owner}")
            
            # Show URL for our curated playlists
            url = playlist['external_urls']['spotify']
            playlist_id = playlist['id']
            print(f"     URL: {url}")
            print(f"     ID: {playlist_id}")
            print()
        
        print("🎉 OAuth test completed successfully!")
        print("\n💡 Next steps:")
        print("   1. This proves OAuth authentication works")
        print("   2. We can now build playlist content automation")
        print("   3. Ready to automate your weekly playlist updates!")
        
    except Exception as e:
        print(f"❌ OAuth test failed: {e}")
        print("\n🔧 Troubleshooting:")
        print("   1. Check if redirect URI is configured in Spotify Developer Dashboard")
        print("   2. Make sure your Spotify app has the right permissions")
        print("   3. Try deleting .spotify_oauth_cache and running again")

if __name__ == "__main__":
    main() 