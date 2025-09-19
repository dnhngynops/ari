#!/usr/bin/env python3
"""
Spotify Podcast Tracker - Main Application
Track and analyze your Spotify podcast listening habits
"""

import spotipy
from spotipy.oauth2 import SpotifyOAuth
import pandas as pd
import json
import os
from datetime import datetime, timedelta
from config import (
    SPOTIFY_CLIENT_ID, 
    SPOTIFY_CLIENT_SECRET, 
    SPOTIFY_REDIRECT_URI,
    SPOTIFY_SCOPES,
    DATA_DIR,
    CACHE_DIR
)

class SpotifyPodcastTracker:
    def __init__(self):
        """Initialize the Spotify Podcast Tracker"""
        self.sp = None
        self.user_id = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Spotify API"""
        try:
            # Check if credentials are provided
            if not SPOTIFY_CLIENT_ID or not SPOTIFY_CLIENT_SECRET:
                print("❌ Missing Spotify API credentials!")
                print("Please set up your .env file with SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET")
                print("See README.md for setup instructions.")
                return False
            
            # Set up OAuth
            auth_manager = SpotifyOAuth(
                client_id=SPOTIFY_CLIENT_ID,
                client_secret=SPOTIFY_CLIENT_SECRET,
                redirect_uri=SPOTIFY_REDIRECT_URI,
                scope=' '.join(SPOTIFY_SCOPES),
                cache_path=os.path.join(CACHE_DIR, '.cache')
            )
            
            self.sp = spotipy.Spotify(auth_manager=auth_manager)
            
            # Get user info
            user_info = self.sp.current_user()
            self.user_id = user_info['id']
            
            print(f"✅ Successfully authenticated as: {user_info['display_name']}")
            return True
            
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
    
    def get_recently_played_podcasts(self, limit=50):
        """Get recently played podcast episodes"""
        try:
            # Get recently played tracks
            results = self.sp.current_user_recently_played(limit=limit)
            
            podcasts = []
            for item in results['items']:
                track = item['track']
                
                # Filter for podcast episodes (show type)
                if track.get('type') == 'episode':
                    podcast_data = {
                        'played_at': item['played_at'],
                        'episode_name': track['name'],
                        'episode_id': track['id'],
                        'show_name': track['show']['name'],
                        'show_id': track['show']['id'],
                        'description': track['description'][:200] + '...' if len(track['description']) > 200 else track['description'],
                        'duration_ms': track['duration_ms'],
                        'explicit': track['explicit'],
                        'release_date': track['release_date'],
                        'publisher': track['show']['publisher']
                    }
                    podcasts.append(podcast_data)
            
            return podcasts
            
        except Exception as e:
            print(f"❌ Error fetching recently played podcasts: {e}")
            return []
    
    def save_data(self, data, filename):
        """Save podcast data to JSON and CSV files"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Save as JSON
            json_path = os.path.join(DATA_DIR, f"{filename}_{timestamp}.json")
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            # Save as CSV if data exists
            if data:
                df = pd.DataFrame(data)
                csv_path = os.path.join(DATA_DIR, f"{filename}_{timestamp}.csv")
                df.to_csv(csv_path, index=False)
                
                print(f"✅ Data saved to:")
                print(f"   📄 {json_path}")
                print(f"   📊 {csv_path}")
            else:
                print("ℹ️  No podcast data to save")
                
        except Exception as e:
            print(f"❌ Error saving data: {e}")
    
    def display_recent_podcasts(self, podcasts):
        """Display recently played podcasts in a formatted way"""
        if not podcasts:
            print("🎧 No recent podcast episodes found.")
            print("   Make sure you've been listening to podcasts on Spotify!")
            return
        
        print(f"\n🎧 Found {len(podcasts)} recent podcast episodes:")
        print("=" * 80)
        
        for i, podcast in enumerate(podcasts, 1):
            played_time = datetime.fromisoformat(podcast['played_at'].replace('Z', '+00:00'))
            duration_minutes = podcast['duration_ms'] // 60000
            
            print(f"\n{i}. 🎙️  {podcast['episode_name']}")
            print(f"   📺 Show: {podcast['show_name']}")
            print(f"   👤 Publisher: {podcast['publisher']}")
            print(f"   ⏰ Played: {played_time.strftime('%Y-%m-%d %H:%M')}")
            print(f"   ⏱️  Duration: {duration_minutes} minutes")
            if podcast['description']:
                print(f"   📝 Description: {podcast['description']}")
    
    def run(self):
        """Main application loop"""
        print("🎧 Spotify Podcast Tracker")
        print("=" * 40)
        
        if not self.sp:
            return
        
        print("\n🔍 Fetching your recent podcast listening history...")
        podcasts = self.get_recently_played_podcasts()
        
        if podcasts:
            self.display_recent_podcasts(podcasts)
            
            # Save data
            print("\n💾 Saving data...")
            self.save_data(podcasts, "recent_podcasts")
            
            # Show summary stats
            unique_shows = len(set(p['show_name'] for p in podcasts))
            total_duration = sum(p['duration_ms'] for p in podcasts) // 60000
            
            print(f"\n📊 Quick Stats:")
            print(f"   🎙️  Episodes: {len(podcasts)}")
            print(f"   📺 Unique Shows: {unique_shows}")
            print(f"   ⏱️  Total Duration: {total_duration} minutes")
        else:
            print("🎧 No recent podcast episodes found in your listening history.")
            print("   Your recent tracks are all music! 🎵")
            print("\n💡 To test the podcast tracker:")
            print("   1. Listen to any podcast episode on Spotify")
            print("   2. Run this tracker again")
            print("   3. Watch it capture your podcast data! 🎙️")
        
        print("\n✨ Tracking complete!")

def main():
    """Main entry point"""
    try:
        tracker = SpotifyPodcastTracker()
        tracker.run()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")

if __name__ == "__main__":
    main() 