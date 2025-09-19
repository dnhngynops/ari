#!/usr/bin/env python3
"""
Continuous Podcast Tracker - Build Historical Data
Run this regularly (daily/weekly) to build up your podcast listening history
"""

import spotipy
from spotipy.oauth2 import SpotifyOAuth
import pandas as pd
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from config import (
    SPOTIFY_CLIENT_ID, 
    SPOTIFY_CLIENT_SECRET, 
    SPOTIFY_REDIRECT_URI,
    SPOTIFY_SCOPES,
    DATA_DIR,
    CACHE_DIR
)

class ContinuousPodcastTracker:
    def __init__(self):
        """Initialize the Continuous Podcast Tracker"""
        self.sp = None
        self.user_id = None
        self.history_file = os.path.join(DATA_DIR, 'podcast_history.json')
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Spotify API"""
        try:
            if not SPOTIFY_CLIENT_ID or not SPOTIFY_CLIENT_SECRET:
                print("❌ Missing Spotify API credentials!")
                return False
            
            auth_manager = SpotifyOAuth(
                client_id=SPOTIFY_CLIENT_ID,
                client_secret=SPOTIFY_CLIENT_SECRET,
                redirect_uri=SPOTIFY_REDIRECT_URI,
                scope=' '.join(SPOTIFY_SCOPES),
                cache_path=os.path.join(CACHE_DIR, '.cache')
            )
            
            self.sp = spotipy.Spotify(auth_manager=auth_manager)
            user_info = self.sp.current_user()
            self.user_id = user_info['id']
            
            print(f"✅ Successfully authenticated as: {user_info['display_name']}")
            return True
            
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
    
    def load_existing_history(self):
        """Load existing podcast history from file"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('episodes', [])
            except Exception as e:
                print(f"⚠️  Error loading history: {e}")
                return []
        return []
    
    def save_history(self, episodes):
        """Save updated podcast history to file"""
        try:
            history_data = {
                'last_updated': datetime.now().isoformat(),
                'total_episodes': len(episodes),
                'episodes': episodes
            }
            
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(history_data, f, indent=2, ensure_ascii=False)
            
            print(f"💾 History saved: {len(episodes)} total episodes")
            
        except Exception as e:
            print(f"❌ Error saving history: {e}")
    
    def get_new_podcasts(self):
        """Get new podcast episodes since last run"""
        try:
            print("🔍 Fetching recent podcast episodes...")
            results = self.sp.current_user_recently_played(limit=50)
            
            new_podcasts = []
            for item in results['items']:
                track = item['track']
                
                if track.get('type') == 'episode':
                    podcast_data = {
                        'played_at': item['played_at'],
                        'episode_name': track['name'],
                        'episode_id': track['id'],
                        'show_name': track['show']['name'],
                        'show_id': track['show']['id'],
                        'description': track['description'][:200] + '...' if len(track['description']) > 200 else track['description'],
                        'duration_ms': track['duration_ms'],
                        'release_date': track['release_date'],
                        'publisher': track['show']['publisher'],
                        'tracked_at': datetime.now().isoformat()
                    }
                    new_podcasts.append(podcast_data)
            
            return new_podcasts
            
        except Exception as e:
            print(f"❌ Error fetching podcasts: {e}")
            return []
    
    def deduplicate_episodes(self, existing_episodes, new_episodes):
        """Remove duplicates based on episode_id and played_at"""
        existing_keys = set()
        for ep in existing_episodes:
            key = f"{ep['episode_id']}_{ep['played_at']}"
            existing_keys.add(key)
        
        unique_new = []
        for ep in new_episodes:
            key = f"{ep['episode_id']}_{ep['played_at']}"
            if key not in existing_keys:
                unique_new.append(ep)
        
        return unique_new
    
    def calculate_weekly_summary(self, episodes):
        """Calculate weekly listening summary from all episodes"""
        if not episodes:
            return {}
        
        from collections import defaultdict
        
        weekly_data = defaultdict(lambda: {
            'episodes': 0,
            'total_duration_ms': 0,
            'shows': set(),
            'unique_episodes': set()
        })
        
        for ep in episodes:
            # Parse the played_at time
            played_at = datetime.fromisoformat(ep['played_at'].replace('Z', '+00:00'))
            played_date = played_at.date()
            
            # Find Monday of that week
            days_since_monday = played_date.weekday()
            monday = played_date - timedelta(days=days_since_monday)
            week_key = monday.strftime('%Y-%m-%d')
            
            weekly_data[week_key]['episodes'] += 1
            weekly_data[week_key]['total_duration_ms'] += ep['duration_ms']
            weekly_data[week_key]['shows'].add(ep['show_name'])
            weekly_data[week_key]['unique_episodes'].add(ep['episode_id'])
        
        # Convert to summary format
        weekly_summary = {}
        for week, data in weekly_data.items():
            weekly_summary[week] = {
                'week_start': week,
                'episodes': data['episodes'],
                'hours': data['total_duration_ms'] / (1000 * 60 * 60),
                'unique_shows': len(data['shows']),
                'unique_episodes': len(data['unique_episodes'])
            }
        
        return weekly_summary
    
    def display_summary(self, all_episodes, new_episodes):
        """Display tracking summary"""
        print(f"\n📊 CONTINUOUS TRACKING SUMMARY")
        print("=" * 50)
        
        if new_episodes:
            print(f"🆕 New episodes found: {len(new_episodes)}")
            for ep in new_episodes[-5:]:  # Show last 5 new episodes
                played_time = datetime.fromisoformat(ep['played_at'].replace('Z', '+00:00'))
                duration_min = ep['duration_ms'] // 60000
                print(f"   🎙️  {ep['episode_name']}")
                print(f"      📺 {ep['show_name']} • {duration_min}min")
                print(f"      ⏰ {played_time.strftime('%m/%d %H:%M')}")
        else:
            print("ℹ️  No new podcast episodes since last run")
        
        if all_episodes:
            print(f"\n📈 Total tracked episodes: {len(all_episodes)}")
            
            # Calculate recent weekly stats
            weekly_summary = self.calculate_weekly_summary(all_episodes)
            if weekly_summary:
                recent_weeks = sorted(weekly_summary.items())[-4:]  # Last 4 weeks
                
                print(f"\n📅 Recent weekly summary:")
                for week_start, stats in recent_weeks:
                    week_display = datetime.strptime(week_start, '%Y-%m-%d').strftime('%m/%d')
                    print(f"   Week {week_display}: {stats['hours']:.1f}h, {stats['episodes']} episodes")
        
        print(f"\n💡 Tips:")
        print(f"   🔄 Run this script daily/weekly to build comprehensive data")
        print(f"   📊 After a few weeks, you'll have solid baseline metrics")
        print(f"   📈 Consider setting up a cron job for automatic tracking")
    
    def run(self):
        """Run the continuous tracking"""
        print("🔄 Continuous Podcast Tracker")
        print("=" * 40)
        
        if not self.sp:
            return
        
        # Load existing history
        existing_episodes = self.load_existing_history()
        print(f"📚 Loaded {len(existing_episodes)} existing episodes")
        
        # Get new podcasts
        new_episodes = self.get_new_podcasts()
        
        # Deduplicate
        unique_new = self.deduplicate_episodes(existing_episodes, new_episodes)
        
        # Combine and save
        all_episodes = existing_episodes + unique_new
        if unique_new:
            self.save_history(all_episodes)
        
        # Display summary
        self.display_summary(all_episodes, unique_new)
        
        # Export current data
        if all_episodes:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            df = pd.DataFrame(all_episodes)
            csv_path = os.path.join(DATA_DIR, f"podcast_tracking_{timestamp}.csv")
            df.to_csv(csv_path, index=False)
            print(f"\n💾 Current data exported: {csv_path}")
        
        print(f"\n✨ Tracking complete!")

def main():
    """Main entry point"""
    try:
        tracker = ContinuousPodcastTracker()
        tracker.run()
    except KeyboardInterrupt:
        print("\n👋 Tracking cancelled!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")

if __name__ == "__main__":
    main() 