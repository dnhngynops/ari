#!/usr/bin/env python3
"""
PROPER Spotify Podcast Tracker
Uses the correct API endpoints for podcast data (/me/episodes instead of recently-played)
"""

import spotipy
from spotipy.oauth2 import SpotifyOAuth
import pandas as pd
import json
import os
import requests
from datetime import datetime, timedelta
from collections import defaultdict
from config import (
    SPOTIFY_CLIENT_ID, 
    SPOTIFY_CLIENT_SECRET, 
    SPOTIFY_REDIRECT_URI,
    DATA_DIR,
    CACHE_DIR
)

class ProperPodcastTracker:
    def __init__(self):
        """Initialize the Proper Podcast Tracker"""
        self.sp = None
        self.user_id = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with expanded scopes for podcast access"""
        try:
            if not SPOTIFY_CLIENT_ID or not SPOTIFY_CLIENT_SECRET:
                print("❌ Missing Spotify API credentials!")
                return False
            
            # Use expanded scopes for full podcast access
            all_scopes = [
                'user-read-recently-played',
                'user-read-playback-state', 
                'user-read-currently-playing',
                'user-library-read',
                'user-read-playback-position',
                'user-read-private',
                'user-read-email',
                'user-follow-read'
            ]
            
            auth_manager = SpotifyOAuth(
                client_id=SPOTIFY_CLIENT_ID,
                client_secret=SPOTIFY_CLIENT_SECRET,
                redirect_uri=SPOTIFY_REDIRECT_URI,
                scope=' '.join(all_scopes),
                cache_path=os.path.join(CACHE_DIR, '.cache_proper')
            )
            
            self.sp = spotipy.Spotify(auth_manager=auth_manager)
            self.auth_manager = auth_manager
            
            # Get user info
            user_info = self.sp.current_user()
            self.user_id = user_info['id']
            
            print(f"✅ Successfully authenticated as: {user_info['display_name']}")
            return True
            
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
    
    def get_saved_episodes(self, limit=50):
        """Get user's saved/liked podcast episodes"""
        try:
            print(f"🔍 Fetching saved podcast episodes...")
            episodes_data = self.sp.current_user_saved_episodes(limit=limit)
            
            episodes = []
            if episodes_data and episodes_data.get('items'):
                for item in episodes_data['items']:
                    episode = item['episode']
                    episodes.append({
                        'added_at': item['added_at'],
                        'episode_name': episode['name'],
                        'episode_id': episode['id'],
                        'show_name': episode['show']['name'],
                        'show_id': episode['show']['id'],
                        'description': episode['description'][:200] + '...' if len(episode['description']) > 200 else episode['description'],
                        'duration_ms': episode['duration_ms'],
                        'release_date': episode['release_date'],
                        'publisher': episode['show']['publisher'],
                        'resume_point_ms': episode.get('resume_point', {}).get('resume_position_ms', 0),
                        'fully_played': episode.get('resume_point', {}).get('fully_played', False)
                    })
            
            return episodes
            
        except Exception as e:
            print(f"❌ Error fetching saved episodes: {e}")
            return []
    
    def get_recent_episodes_from_shows(self, max_episodes_per_show=5):
        """Get recent episodes from user's saved shows"""
        try:
            print(f"🔍 Fetching recent episodes from your saved shows...")
            
            # Get saved shows
            shows = self.sp.current_user_saved_shows(limit=50)
            
            if not shows or not shows.get('items'):
                print("❌ No saved shows found")
                return []
            
            all_episodes = []
            
            for show_item in shows['items'][:10]:  # Limit to first 10 shows for performance
                show = show_item['show']
                show_id = show['id']
                show_name = show['name']
                
                try:
                    # Get recent episodes from this show
                    episodes = self.sp.show_episodes(show_id, limit=max_episodes_per_show)
                    
                    if episodes and episodes.get('items'):
                        for episode in episodes['items']:
                            all_episodes.append({
                                'episode_name': episode['name'],
                                'episode_id': episode['id'],
                                'show_name': show_name,
                                'show_id': show_id,
                                'description': episode['description'][:200] + '...' if len(episode['description']) > 200 else episode['description'],
                                'duration_ms': episode['duration_ms'],
                                'release_date': episode['release_date'],
                                'publisher': show['publisher'],
                                'from_saved_shows': True
                            })
                
                except Exception as e:
                    print(f"⚠️  Error getting episodes from {show_name}: {e}")
                    continue
            
            # Sort by release date (most recent first)
            all_episodes.sort(key=lambda x: x['release_date'], reverse=True)
            
            return all_episodes
            
        except Exception as e:
            print(f"❌ Error fetching episodes from shows: {e}")
            return []
    
    def get_current_podcast_playback(self):
        """Check if currently playing a podcast"""
        try:
            current = self.sp.current_playback()
            
            if current and current.get('item'):
                item = current['item']
                if item.get('type') == 'episode':
                    return {
                        'currently_playing': True,
                        'episode_name': item['name'],
                        'show_name': item['show']['name'],
                        'progress_ms': current.get('progress_ms', 0),
                        'duration_ms': item['duration_ms'],
                        'is_playing': current.get('is_playing', False)
                    }
            
            return {'currently_playing': False}
            
        except Exception as e:
            print(f"❌ Error checking current playback: {e}")
            return {'currently_playing': False}
    
    def get_comprehensive_podcast_data(self):
        """Get comprehensive podcast data from all available sources"""
        print("\n📊 COMPREHENSIVE PODCAST DATA COLLECTION")
        print("=" * 60)
        
        data = {
            'saved_episodes': [],
            'recent_from_shows': [],
            'current_playback': {}
        }
        
        # 1. Get saved episodes
        data['saved_episodes'] = self.get_saved_episodes()
        
        # 2. Get recent episodes from saved shows
        data['recent_from_shows'] = self.get_recent_episodes_from_shows()
        
        # 3. Check current playback
        data['current_playback'] = self.get_current_podcast_playback()
        
        return data
    
    def analyze_podcast_listening(self, data):
        """Analyze podcast listening patterns"""
        print(f"\n📈 PODCAST LISTENING ANALYSIS")
        print("=" * 60)
        
        saved_episodes = data['saved_episodes']
        recent_from_shows = data['recent_from_shows']
        current_playback = data['current_playback']
        
        # Current playback
        if current_playback.get('currently_playing'):
            cp = current_playback
            progress_pct = (cp['progress_ms'] / cp['duration_ms']) * 100 if cp['duration_ms'] > 0 else 0
            status = "▶️  Playing" if cp['is_playing'] else "⏸️  Paused"
            
            print(f"🎧 Currently Playing:")
            print(f"   {status}: {cp['episode_name']}")
            print(f"   📺 {cp['show_name']}")
            print(f"   📊 Progress: {progress_pct:.1f}%")
        else:
            print(f"🎧 Nothing currently playing")
        
        # Saved episodes analysis
        if saved_episodes:
            print(f"\n💾 Saved Episodes: {len(saved_episodes)}")
            
            # Show listening progress
            fully_played = sum(1 for ep in saved_episodes if ep.get('fully_played'))
            in_progress = sum(1 for ep in saved_episodes if ep.get('resume_point_ms', 0) > 0 and not ep.get('fully_played'))
            
            print(f"   ✅ Fully played: {fully_played}")
            print(f"   🔄 In progress: {in_progress}")
            print(f"   📚 Not started: {len(saved_episodes) - fully_played - in_progress}")
            
            # Recent saves
            print(f"\n📅 Recently Saved Episodes:")
            for i, ep in enumerate(saved_episodes[:5], 1):
                added_date = datetime.fromisoformat(ep['added_at'].replace('Z', '+00:00'))
                print(f"   {i}. {ep['episode_name']}")
                print(f"      📺 {ep['show_name']}")
                print(f"      📅 Saved: {added_date.strftime('%m/%d %H:%M')}")
        else:
            print(f"\n💾 No saved episodes found")
        
        # Show analysis
        if recent_from_shows:
            print(f"\n📺 Recent Episodes from Your Shows: {len(recent_from_shows)}")
            
            # Group by show
            by_show = defaultdict(list)
            for ep in recent_from_shows:
                by_show[ep['show_name']].append(ep)
            
            print(f"   📊 Shows with recent episodes: {len(by_show)}")
            
            for show_name, episodes in list(by_show.items())[:5]:
                latest_ep = max(episodes, key=lambda x: x['release_date'])
                print(f"   🎙️  {show_name}: {len(episodes)} recent episodes")
                print(f"      📅 Latest: {latest_ep['episode_name']} ({latest_ep['release_date']})")
        
        return {
            'total_saved': len(saved_episodes),
            'total_shows_with_recent': len(set(ep['show_name'] for ep in recent_from_shows)),
            'currently_playing': current_playback.get('currently_playing', False)
        }
    
    def save_podcast_data(self, data, analysis):
        """Save comprehensive podcast data"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save comprehensive data
        json_path = os.path.join(DATA_DIR, f"proper_podcast_data_{timestamp}.json")
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump({
                'timestamp': timestamp,
                'analysis_summary': analysis,
                'podcast_data': data
            }, f, indent=2, ensure_ascii=False)
        
        # Save saved episodes as CSV if any exist
        if data['saved_episodes']:
            df = pd.DataFrame(data['saved_episodes'])
            csv_path = os.path.join(DATA_DIR, f"saved_episodes_{timestamp}.csv")
            df.to_csv(csv_path, index=False)
            
            print(f"\n💾 Podcast data saved:")
            print(f"   📄 Comprehensive: {json_path}")
            print(f"   📊 Episodes CSV: {csv_path}")
        else:
            print(f"\n💾 Data saved: {json_path}")
    
    def run(self):
        """Run the proper podcast tracker"""
        print("🎧 PROPER Spotify Podcast Tracker")
        print("=" * 50)
        print("Using the CORRECT API endpoints for podcast data!")
        print("=" * 50)
        
        if not self.sp:
            return
        
        # Get comprehensive data
        data = self.get_comprehensive_podcast_data()
        
        # Analyze the data
        analysis = self.analyze_podcast_listening(data)
        
        # Save the data
        self.save_podcast_data(data, analysis)
        
        print(f"\n✨ Analysis complete!")
        print(f"\n🎯 KEY INSIGHTS:")
        print(f"   • This tracker uses the CORRECT podcast endpoints")
        print(f"   • /me/episodes for saved episodes")
        print(f"   • /shows/{{id}}/episodes for recent episodes")
        print(f"   • /me/player for current podcast playback")
        print(f"   • This should give you the podcast data you've been looking for!")

def main():
    """Main entry point"""
    try:
        tracker = ProperPodcastTracker()
        tracker.run()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 