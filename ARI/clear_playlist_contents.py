#!/usr/bin/env python3
"""
Clear Playlist Contents
Removes all songs from a specified playlist while keeping the playlist itself intact
Perfect for testing the repopulation workflow
"""

import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv
from typing import List, Optional

# Load environment variables
load_dotenv()

class PlaylistCleaner:
    """Clears playlist contents while preserving the playlist"""
    
    def __init__(self):
        self.sp = self._setup_spotify_client()
    
    def _setup_spotify_client(self):
        """Setup Spotify API client with OAuth"""
        client_id = os.getenv('SPOTIFY_CLIENT_ID')
        client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
        
        if not client_id or not client_secret:
            raise ValueError("Missing Spotify credentials in .env file")
        
        scope = "playlist-read-private playlist-read-collaborative playlist-modify-public playlist-modify-private"
        redirect_uri = "http://localhost:8888/callback"
        
        auth_manager = SpotifyOAuth(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
            scope=scope,
            cache_path=".spotify_oauth_cache"
        )
        
        return spotipy.Spotify(auth_manager=auth_manager)
    
    def find_playlist_by_name(self, playlist_name: str) -> Optional[str]:
        """Find a playlist by name and return its ID"""
        print(f"🔍 Searching for playlist: {playlist_name}")
        
        try:
            # Get user's playlists
            offset = 0
            limit = 50
            
            while True:
                playlists = self.sp.current_user_playlists(limit=limit, offset=offset)
                
                for playlist in playlists['items']:
                    if playlist['name'] == playlist_name:
                        print(f"✅ Found playlist!")
                        print(f"   Name: {playlist['name']}")
                        print(f"   ID: {playlist['id']}")
                        print(f"   Tracks: {playlist['tracks']['total']}")
                        print(f"   URL: {playlist['external_urls']['spotify']}")
                        return playlist['id']
                
                # Check if we've got all playlists
                if len(playlists['items']) < limit:
                    break
                    
                offset += limit
            
            print(f"❌ Playlist '{playlist_name}' not found")
            return None
            
        except Exception as e:
            print(f"❌ Error searching for playlist: {e}")
            return None
    
    def get_all_playlist_tracks(self, playlist_id: str) -> List[str]:
        """Get all track URIs from a playlist"""
        print(f"📋 Getting all tracks from playlist...")
        
        track_uris = []
        offset = 0
        limit = 100
        
        try:
            while True:
                results = self.sp.playlist_tracks(playlist_id, offset=offset, limit=limit)
                
                for item in results['items']:
                    if item['track'] and item['track']['uri']:
                        track_uris.append(item['track']['uri'])
                
                # Check if we've got all tracks
                if len(results['items']) < limit:
                    break
                
                offset += limit
            
            print(f"✅ Found {len(track_uris)} tracks to remove")
            return track_uris
            
        except Exception as e:
            print(f"❌ Error getting playlist tracks: {e}")
            return []
    
    def clear_playlist(self, playlist_id: str) -> bool:
        """Remove all tracks from a playlist"""
        print(f"🧹 Clearing playlist...")
        
        # Get all current tracks
        track_uris = self.get_all_playlist_tracks(playlist_id)
        
        if not track_uris:
            print("✅ Playlist is already empty!")
            return True
        
        try:
            # Remove tracks in batches of 100 (Spotify's limit)
            batch_size = 100
            removed_count = 0
            
            for i in range(0, len(track_uris), batch_size):
                batch = track_uris[i:i + batch_size]
                
                # Remove this batch
                self.sp.playlist_remove_all_occurrences_of_items(playlist_id, batch)
                removed_count += len(batch)
                
                print(f"   ✅ Removed batch {i//batch_size + 1}: {len(batch)} tracks")
            
            print(f"✅ Successfully removed all {removed_count} tracks!")
            return True
            
        except Exception as e:
            print(f"❌ Error clearing playlist: {e}")
            return False
    
    def verify_playlist_empty(self, playlist_id: str) -> bool:
        """Verify that the playlist is now empty"""
        print(f"🔍 Verifying playlist is empty...")
        
        try:
            playlist = self.sp.playlist(playlist_id)
            track_count = playlist['tracks']['total']
            
            print(f"✅ Playlist now has {track_count} tracks")
            return track_count == 0
            
        except Exception as e:
            print(f"❌ Error verifying playlist: {e}")
            return False

def main():
    """Main function to clear the pollen playlist"""
    print("🧹 PLAYLIST CONTENT CLEANER")
    print("=" * 50)
    
    # Target playlist name
    playlist_name = "pollen (2025-07-30)"
    
    print(f"📋 Target: {playlist_name}")
    print(f"🎯 Goal: Clear all songs while keeping playlist intact")
    print()
    
    try:
        # Initialize cleaner
        cleaner = PlaylistCleaner()
        
        # Step 1: Find the playlist
        playlist_id = cleaner.find_playlist_by_name(playlist_name)
        
        if not playlist_id:
            print("❌ Cannot proceed - playlist not found")
            return
        
        # Step 2: Clear the playlist
        print(f"\n🧹 STEP 2: Clearing playlist contents...")
        success = cleaner.clear_playlist(playlist_id)
        
        if not success:
            print("❌ Failed to clear playlist")
            return
        
        # Step 3: Verify it's empty
        print(f"\n✅ STEP 3: Verifying playlist is empty...")
        is_empty = cleaner.verify_playlist_empty(playlist_id)
        
        if is_empty:
            print(f"\n🎉 SUCCESS!")
            print("=" * 30)
            print(f"✅ Playlist '{playlist_name}' is now empty")
            print(f"✅ Playlist URL remains the same")
            print(f"✅ Ready for repopulation test!")
            
            playlist_url = f"https://open.spotify.com/playlist/{playlist_id}"
            print(f"\n🔗 Playlist URL: {playlist_url}")
            
            print(f"\n💡 Next steps:")
            print(f"   1. Run: python3 pollen_automation_selenium.py")
            print(f"   2. Should populate with ALL tracks from POLLEN")
            print(f"   3. URL stays consistent for time-series data")
        else:
            print("❌ Playlist still has tracks - clearing may have failed")
    
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 