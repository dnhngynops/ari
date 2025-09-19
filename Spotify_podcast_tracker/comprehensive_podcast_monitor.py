#!/usr/bin/env python3
"""
Comprehensive Podcast Monitor
Tracks podcast engagement across subscribed shows with historical data
"""

import spotipy
from spotipy.oauth2 import SpotifyOAuth
import pandas as pd
import json
import os
from datetime import datetime, timedelta
from collections import defaultdict
from config import (
    SPOTIFY_CLIENT_ID, 
    SPOTIFY_CLIENT_SECRET, 
    SPOTIFY_REDIRECT_URI,
    DATA_DIR,
    CACHE_DIR
)

class ComprehensivePodcastMonitor:
    def __init__(self):
        """Initialize the Comprehensive Podcast Monitor"""
        self.sp = None
        self.user_id = None
        self.historical_data_file = os.path.join(DATA_DIR, 'podcast_tracking_history.json')
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Spotify"""
        try:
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
                cache_path=os.path.join(CACHE_DIR, '.cache_monitor')
            )
            
            self.sp = spotipy.Spotify(auth_manager=auth_manager)
            user_info = self.sp.current_user()
            self.user_id = user_info['id']
            
            print(f"✅ Authenticated as: {user_info['display_name']}")
            return True
            
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
    
    def load_historical_data(self):
        """Load historical podcast tracking data"""
        if os.path.exists(self.historical_data_file):
            try:
                with open(self.historical_data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {'tracking_sessions': [], 'show_history': {}}
        return {'tracking_sessions': [], 'show_history': {}}
    
    def save_historical_data(self, data):
        """Save historical podcast tracking data"""
        with open(self.historical_data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def get_all_saved_shows(self):
        """Get all user's saved podcast shows"""
        try:
            print("🔍 Fetching all saved podcast shows...")
            shows = []
            offset = 0
            limit = 50
            
            while True:
                batch = self.sp.current_user_saved_shows(limit=limit, offset=offset)
                if not batch or not batch.get('items'):
                    break
                
                shows.extend(batch['items'])
                
                if len(batch['items']) < limit:
                    break
                offset += limit
            
            print(f"✅ Found {len(shows)} saved podcast shows")
            return shows
            
        except Exception as e:
            print(f"❌ Error fetching saved shows: {e}")
            return []
    
    def get_show_episodes_with_details(self, show_id, show_name, limit=10):
        """Get episodes from a specific show with detailed info"""
        try:
            episodes = self.sp.show_episodes(show_id, limit=limit)
            
            if not episodes or not episodes.get('items'):
                return []
            
            detailed_episodes = []
            for episode in episodes['items']:
                detailed_episodes.append({
                    'episode_id': episode['id'],
                    'episode_name': episode['name'],
                    'show_name': show_name,
                    'show_id': show_id,
                    'release_date': episode['release_date'],
                    'duration_ms': episode['duration_ms'],
                    'duration_minutes': round(episode['duration_ms'] / 60000, 1),
                    'description': episode.get('description', '')[:300] + '...' if episode.get('description', '') else '',
                    'explicit': episode.get('explicit', False),
                    'languages': episode.get('languages', []),
                    'external_urls': episode.get('external_urls', {}),
                    'fetched_at': datetime.now().isoformat()
                })
            
            return detailed_episodes
            
        except Exception as e:
            print(f"⚠️  Error getting episodes from {show_name}: {e}")
            return []
    
    def get_saved_episodes_fixed(self):
        """Get saved episodes with proper error handling"""
        try:
            print("🔍 Fetching saved podcast episodes...")
            saved_data = self.sp.current_user_saved_episodes(limit=50)
            
            if not saved_data:
                print("📱 No saved episodes data returned")
                return []
            
            items = saved_data.get('items', [])
            if not items:
                print("📱 No saved episodes found")
                return []
            
            episodes = []
            for item in items:
                episode = item['episode']
                episodes.append({
                    'added_at': item['added_at'],
                    'episode_name': episode['name'],
                    'episode_id': episode['id'],
                    'show_name': episode['show']['name'],
                    'show_id': episode['show']['id'],
                    'duration_minutes': round(episode['duration_ms'] / 60000, 1),
                    'release_date': episode['release_date'],
                    'resume_point_ms': episode.get('resume_point', {}).get('resume_position_ms', 0),
                    'fully_played': episode.get('resume_point', {}).get('fully_played', False)
                })
            
            print(f"✅ Found {len(episodes)} saved episodes")
            return episodes
            
        except Exception as e:
            print(f"📱 No saved episodes or error: {e}")
            return []
    
    def get_current_playback_detailed(self):
        """Get detailed current playback information"""
        try:
            current = self.sp.current_playback()
            
            if not current or not current.get('item'):
                return {'status': 'nothing_playing'}
            
            item = current['item']
            
            if item.get('type') == 'episode':
                progress_ms = current.get('progress_ms', 0)
                duration_ms = item['duration_ms']
                progress_pct = (progress_ms / duration_ms) * 100 if duration_ms > 0 else 0
                
                return {
                    'status': 'podcast_playing',
                    'episode_name': item['name'],
                    'show_name': item['show']['name'],
                    'progress_ms': progress_ms,
                    'duration_ms': duration_ms,
                    'progress_minutes': round(progress_ms / 60000, 1),
                    'duration_minutes': round(duration_ms / 60000, 1),
                    'progress_percentage': round(progress_pct, 1),
                    'is_playing': current.get('is_playing', False),
                    'device_name': current.get('device', {}).get('name', 'Unknown'),
                    'device_type': current.get('device', {}).get('type', 'Unknown')
                }
            else:
                return {
                    'status': 'music_playing',
                    'track_name': item['name'],
                    'artist_name': item['artists'][0]['name'] if item.get('artists') else 'Unknown'
                }
                
        except Exception as e:
            print(f"❌ Error checking current playback: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def analyze_podcast_engagement(self, shows_data, saved_episodes, current_playback):
        """Analyze podcast engagement patterns"""
        print(f"\n📊 COMPREHENSIVE PODCAST ENGAGEMENT ANALYSIS")
        print("=" * 70)
        
        # Current activity
        if current_playback['status'] == 'podcast_playing':
            pb = current_playback
            print(f"🎧 Currently Listening:")
            print(f"   ▶️  {pb['episode_name']}")
            print(f"   📺 {pb['show_name']}")
            print(f"   📊 Progress: {pb['progress_minutes']:.1f}/{pb['duration_minutes']:.1f} min ({pb['progress_percentage']:.1f}%)")
            print(f"   📱 Device: {pb['device_name']} ({pb['device_type']})")
        elif current_playback['status'] == 'music_playing':
            print(f"🎵 Currently playing music: {current_playback['track_name']} by {current_playback['artist_name']}")
        else:
            print(f"🎧 Nothing currently playing")
        
        # Show subscriptions analysis
        print(f"\n📺 PODCAST SUBSCRIPTIONS ({len(shows_data)} shows)")
        print("-" * 50)
        
        total_episodes = 0
        total_duration_hours = 0
        publishers = defaultdict(int)
        languages = defaultdict(int)
        
        for show_data in shows_data[:10]:  # Show top 10
            show = show_data['show']
            episodes = show_data.get('recent_episodes', [])
            total_episodes += len(episodes)
            
            # Calculate total duration
            show_duration = sum(ep['duration_minutes'] for ep in episodes)
            total_duration_hours += show_duration / 60
            
            publishers[show.get('publisher', 'Unknown')] += 1
            
            # Show languages
            for ep in episodes:
                for lang in ep.get('languages', ['en']):
                    languages[lang] += 1
            
            print(f"🎙️  {show['name']}")
            print(f"    📊 {len(episodes)} recent episodes ({show_duration:.1f} min total)")
            print(f"    📅 Latest: {episodes[0]['release_date'] if episodes else 'No episodes'}")
            print(f"    🏢 {show.get('publisher', 'Unknown Publisher')}")
        
        # Saved episodes analysis
        if saved_episodes:
            print(f"\n💾 SAVED EPISODES ({len(saved_episodes)} episodes)")
            print("-" * 50)
            
            fully_played = sum(1 for ep in saved_episodes if ep.get('fully_played'))
            in_progress = sum(1 for ep in saved_episodes if ep.get('resume_point_ms', 0) > 0 and not ep.get('fully_played'))
            
            print(f"✅ Fully played: {fully_played}")
            print(f"🔄 In progress: {in_progress}")
            print(f"📚 Not started: {len(saved_episodes) - fully_played - in_progress}")
            
            # Most recent saves
            recent_saves = sorted(saved_episodes, key=lambda x: x['added_at'], reverse=True)[:5]
            print(f"\n📅 Recently Saved:")
            for i, ep in enumerate(recent_saves, 1):
                added_date = datetime.fromisoformat(ep['added_at'].replace('Z', '+00:00'))
                print(f"   {i}. {ep['episode_name'][:50]}...")
                print(f"      📺 {ep['show_name']} | 📅 {added_date.strftime('%m/%d %H:%M')}")
        
        # Overall statistics
        print(f"\n📈 OVERALL STATISTICS")
        print("-" * 50)
        print(f"📺 Total subscribed shows: {len(shows_data)}")
        print(f"🎙️  Recent episodes available: {total_episodes}")
        print(f"⏰ Total recent content: {total_duration_hours:.1f} hours")
        print(f"💾 Saved episodes: {len(saved_episodes)}")
        
        # Top publishers
        if publishers:
            top_publishers = sorted(publishers.items(), key=lambda x: x[1], reverse=True)[:5]
            print(f"\n🏢 Top Publishers:")
            for pub, count in top_publishers:
                print(f"   • {pub}: {count} shows")
        
        return {
            'total_shows': len(shows_data),
            'total_recent_episodes': total_episodes,
            'total_content_hours': total_duration_hours,
            'saved_episodes_count': len(saved_episodes),
            'current_status': current_playback['status'],
            'top_publishers': dict(publishers)
        }
    
    def create_comprehensive_tracking_session(self):
        """Create a comprehensive tracking session"""
        timestamp = datetime.now().isoformat()
        
        print("🔍 Starting comprehensive podcast tracking session...")
        
        # 1. Get all saved shows
        saved_shows = self.get_all_saved_shows()
        
        # 2. Get recent episodes from each show
        shows_with_episodes = []
        for show_item in saved_shows:
            show = show_item['show']
            episodes = self.get_show_episodes_with_details(show['id'], show['name'])
            shows_with_episodes.append({
                'show': show,
                'recent_episodes': episodes,
                'added_at': show_item['added_at']
            })
        
        # 3. Get saved episodes
        saved_episodes = self.get_saved_episodes_fixed()
        
        # 4. Get current playback
        current_playback = self.get_current_playback_detailed()
        
        # 5. Analyze engagement
        analysis = self.analyze_podcast_engagement(shows_with_episodes, saved_episodes, current_playback)
        
        # 6. Create tracking session data
        session_data = {
            'timestamp': timestamp,
            'shows_data': shows_with_episodes,
            'saved_episodes': saved_episodes,
            'current_playback': current_playback,
            'analysis': analysis
        }
        
        return session_data
    
    def save_tracking_session(self, session_data):
        """Save tracking session data"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save individual session
        session_file = os.path.join(DATA_DIR, f"podcast_session_{timestamp}.json")
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2, ensure_ascii=False)
        
        # Update historical data
        historical_data = self.load_historical_data()
        historical_data['tracking_sessions'].append({
            'timestamp': session_data['timestamp'],
            'analysis_summary': session_data['analysis'],
            'session_file': session_file
        })
        
        # Keep only last 100 sessions
        historical_data['tracking_sessions'] = historical_data['tracking_sessions'][-100:]
        
        self.save_historical_data(historical_data)
        
        print(f"\n💾 Tracking session saved:")
        print(f"   📄 Session data: {session_file}")
        print(f"   📊 Historical data: {self.historical_data_file}")
    
    def run_monitoring_session(self):
        """Run a complete monitoring session"""
        print("🎧 COMPREHENSIVE Spotify Podcast Monitor")
        print("=" * 60)
        print("Advanced podcast engagement tracking with historical data")
        print("=" * 60)
        
        if not self.sp:
            return
        
        # Create comprehensive tracking session
        session_data = self.create_comprehensive_tracking_session()
        
        # Save the session
        self.save_tracking_session(session_data)
        
        print(f"\n✨ Comprehensive monitoring session complete!")
        print(f"\n🎯 MONITORING INSIGHTS:")
        print(f"   • Tracked {session_data['analysis']['total_shows']} podcast subscriptions")
        print(f"   • Found {session_data['analysis']['total_recent_episodes']} recent episodes")
        print(f"   • {session_data['analysis']['total_content_hours']:.1f} hours of content available")
        print(f"   • Current status: {session_data['analysis']['current_status']}")
        print(f"\n💡 This system can now track your podcast engagement over time!")
        print(f"   Run this regularly to build historical listening patterns")

def main():
    """Main entry point"""
    try:
        monitor = ComprehensivePodcastMonitor()
        monitor.run_monitoring_session()
    except KeyboardInterrupt:
        print("\n👋 Monitoring cancelled!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 