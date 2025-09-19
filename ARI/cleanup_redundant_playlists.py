#!/usr/bin/env python3
"""
Cleanup Redundant Playlists
Identifies and optionally deletes duplicate playlists, keeping only the active ones from curated_playlists.txt
"""

import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv
from typing import List, Dict, Set

# Load environment variables
load_dotenv()

def load_active_playlist_ids(file_path: str = "data/curated_playlists.txt") -> Set[str]:
    """Load the playlist IDs that are actively used from curated_playlists.txt"""
    active_ids = set()
    
    if not os.path.exists(file_path):
        print(f"❌ Curated playlists file not found: {file_path}")
        return active_ids
    
    print(f"📄 Loading active playlist IDs from: {file_path}")
    
    with open(file_path, 'r') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue
            
            # Extract URL (before any # comment)
            url = line.split('#')[0].strip()
            
            # Extract playlist ID
            if url.startswith('https://open.spotify.com/playlist/'):
                playlist_id = url.split('/')[-1].split('?')[0]
                active_ids.add(playlist_id)
                print(f"   ✓ Active: {playlist_id}")
    
    print(f"📊 Found {len(active_ids)} active playlist IDs")
    return active_ids

def get_all_user_playlists(sp: spotipy.Spotify) -> List[Dict]:
    """Get all user's playlists"""
    print(f"\n📋 Fetching all your playlists...")
    
    all_playlists = []
    limit = 50
    offset = 0
    
    while True:
        playlists = sp.current_user_playlists(limit=limit, offset=offset)
        all_playlists.extend(playlists['items'])
        
        if len(playlists['items']) < limit:
            break
        
        offset += limit
    
    print(f"✅ Found {len(all_playlists)} total playlists")
    return all_playlists

def analyze_playlists(active_ids: Set[str], all_playlists: List[Dict]) -> Dict:
    """Analyze playlists to identify active vs redundant ones"""
    
    active_playlists = []
    redundant_playlists = []
    
    # Group playlists by name to find duplicates
    playlists_by_name = {}
    
    for playlist in all_playlists:
        name = playlist['name'].lower().strip()
        playlist_id = playlist['id']
        
        if name not in playlists_by_name:
            playlists_by_name[name] = []
        
        playlists_by_name[name].append(playlist)
        
        # Categorize as active or redundant
        if playlist_id in active_ids:
            active_playlists.append(playlist)
        else:
            # Check if this is a duplicate of an active playlist
            is_duplicate = False
            for active_id in active_ids:
                active_playlist = next((p for p in all_playlists if p['id'] == active_id), None)
                if active_playlist and active_playlist['name'].lower().strip() == name:
                    is_duplicate = True
                    break
            
            if is_duplicate or any(name in active_playlist['name'].lower() for active_playlist in active_playlists):
                redundant_playlists.append(playlist)
    
    return {
        'active': active_playlists,
        'redundant': redundant_playlists,
        'by_name': playlists_by_name
    }

def show_cleanup_plan(analysis: Dict):
    """Show the cleanup plan to the user"""
    
    active = analysis['active']
    redundant = analysis['redundant']
    by_name = analysis['by_name']
    
    print(f"\n🎯 PLAYLIST CLEANUP ANALYSIS")
    print("=" * 60)
    
    print(f"✅ ACTIVE PLAYLISTS ({len(active)}):")
    print("   These are from your curated_playlists.txt - KEEP THESE")
    print("-" * 40)
    for playlist in sorted(active, key=lambda p: p['name']):
        tracks = playlist['tracks']['total']
        print(f"   ✅ {playlist['name']} ({tracks} tracks)")
        print(f"      ID: {playlist['id']}")
    
    print(f"\n🗑️ REDUNDANT PLAYLISTS ({len(redundant)}):")
    print("   These appear to be duplicates - CANDIDATES FOR DELETION")
    print("-" * 40)
    
    # Group redundant by name to show duplicates clearly
    redundant_by_name = {}
    for playlist in redundant:
        name = playlist['name']
        if name not in redundant_by_name:
            redundant_by_name[name] = []
        redundant_by_name[name].append(playlist)
    
    for name, playlists in sorted(redundant_by_name.items()):
        if len(playlists) > 1 or any(name.lower() in active_playlist['name'].lower() for active_playlist in active):
            print(f"\n   🔄 {name} ({len(playlists)} versions):")
            for playlist in playlists:
                tracks = playlist['tracks']['total']
                public = "Public" if playlist['public'] else "Private"
                print(f"      ❌ {tracks} tracks | {public} | ID: {playlist['id']}")
    
    # Show duplicate summary
    print(f"\n📊 DUPLICATE SUMMARY:")
    duplicates_found = []
    for name, playlists in by_name.items():
        if len(playlists) > 1:
            active_count = sum(1 for p in playlists if p['id'] in {ap['id'] for ap in active})
            total_count = len(playlists)
            if active_count > 0:  # Only show if there's at least one active version
                duplicates_found.append((name, total_count, active_count))
    
    for name, total, active_count in sorted(duplicates_found):
        redundant_count = total - active_count
        if redundant_count > 0:
            print(f"   🔄 '{name}': {total} total ({active_count} active, {redundant_count} redundant)")
    
    return len([p for p in redundant if any(p['name'].lower() in ap['name'].lower() for ap in active)])

def delete_redundant_playlists(sp: spotipy.Spotify, redundant_playlists: List[Dict], active_playlists: List[Dict]):
    """Delete the redundant playlists"""
    
    # Filter to only delete clear duplicates
    to_delete = []
    active_names = {ap['name'].lower().strip() for ap in active_playlists}
    
    for playlist in redundant_playlists:
        playlist_name = playlist['name'].lower().strip()
        
        # Only delete if it's clearly a duplicate of an active playlist
        if playlist_name in active_names:
            to_delete.append(playlist)
    
    if not to_delete:
        print("✅ No clear duplicates found to delete safely")
        return
    
    print(f"\n🗑️ DELETING {len(to_delete)} REDUNDANT PLAYLISTS:")
    print("-" * 50)
    
    deleted_count = 0
    failed_count = 0
    
    for playlist in to_delete:
        try:
            print(f"   Deleting: {playlist['name']} (ID: {playlist['id']})")
            sp.current_user_unfollow_playlist(playlist['id'])
            deleted_count += 1
            print(f"   ✅ Deleted successfully")
            
        except Exception as e:
            print(f"   ❌ Failed to delete: {e}")
            failed_count += 1
    
    print(f"\n📊 DELETION SUMMARY:")
    print(f"   ✅ Successfully deleted: {deleted_count}")
    print(f"   ❌ Failed to delete: {failed_count}")
    
    if deleted_count > 0:
        print(f"\n🎉 Cleanup completed! Your playlist library is now cleaner.")

def main():
    print("🧹 Spotify Playlist Cleanup Tool")
    print("=" * 50)
    
    # Get credentials
    client_id = os.getenv('SPOTIFY_CLIENT_ID')
    client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
    
    if not client_id or not client_secret:
        print("❌ Missing Spotify credentials in .env file")
        return
    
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
        
        # Load active playlist IDs
        active_ids = load_active_playlist_ids()
        
        if not active_ids:
            print("❌ No active playlist IDs found")
            return
        
        # Get all playlists
        all_playlists = get_all_user_playlists(sp)
        
        # Analyze playlists
        analysis = analyze_playlists(active_ids, all_playlists)
        
        # Show cleanup plan
        redundant_count = show_cleanup_plan(analysis)
        
        if redundant_count == 0:
            print("\n✅ No redundant playlists found! Your library is already clean.")
            return
        
        # Ask user if they want to proceed
        print(f"\n⚠️ WARNING: This will permanently delete {redundant_count} redundant playlists!")
        print("   Your active playlists from curated_playlists.txt will be preserved.")
        
        confirm = input("\nDo you want to proceed with deletion? (type 'DELETE' to confirm): ").strip()
        
        if confirm == 'DELETE':
            delete_redundant_playlists(sp, analysis['redundant'], analysis['active'])
        else:
            print("❌ Deletion cancelled. No playlists were deleted.")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main() 