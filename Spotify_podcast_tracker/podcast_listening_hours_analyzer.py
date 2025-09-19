#!/usr/bin/env python3
"""
Podcast Listening Hours Analyzer
Analyzes the /me/episodes data to calculate actual podcast listening hours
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

class PodcastListeningHoursAnalyzer:
    def __init__(self):
        """Initialize the Podcast Listening Hours Analyzer"""
        self.sp = None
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
                cache_path=os.path.join(CACHE_DIR, '.cache_hours_analyzer')
            )
            
            self.sp = spotipy.Spotify(auth_manager=auth_manager)
            user_info = self.sp.current_user()
            
            print(f"✅ Authenticated as: {user_info['display_name']}")
            return True
            
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
    
    def get_podcast_listening_history(self, limit=50):
        """Get complete podcast listening history from /me/episodes"""
        try:
            print(f"🔍 Fetching your podcast listening history...")
            
            episodes_data = self.sp.current_user_saved_episodes(limit=limit)
            
            if not episodes_data or not episodes_data.get('items'):
                print("❌ No podcast listening history found")
                return []
            
            listening_history = []
            
            for item in episodes_data['items']:
                episode = item['episode']
                
                # Calculate actual listening time - handle None values
                duration_ms = episode.get('duration_ms', 0) or 0
                resume_point = episode.get('resume_point', {}) or {}
                resume_position_ms = resume_point.get('resume_position_ms', 0) or 0
                fully_played = resume_point.get('fully_played', False)
                
                # Skip episodes with no duration data
                if duration_ms == 0:
                    continue
                
                # Estimate listening time
                if fully_played:
                    listening_time_ms = duration_ms  # Listened to the whole episode
                else:
                    listening_time_ms = resume_position_ms  # Listened up to resume point
                
                listening_minutes = listening_time_ms / 60000 if listening_time_ms else 0
                
                # Parse the timestamp
                listened_at = item['added_at']
                listened_date = datetime.fromisoformat(listened_at.replace('Z', '+00:00'))
                
                listening_history.append({
                    'episode_name': episode.get('name', 'Unknown Episode'),
                    'show_name': episode.get('show', {}).get('name', 'Unknown Show'),
                    'publisher': episode.get('show', {}).get('publisher', 'Unknown'),
                    'listened_at': listened_at,
                    'listened_date': listened_date,
                    'duration_minutes': round(duration_ms / 60000, 1),
                    'listening_minutes': round(listening_minutes, 1),
                    'listening_hours': round(listening_minutes / 60, 2),
                    'fully_played': fully_played,
                    'progress_percentage': round((resume_position_ms / duration_ms) * 100, 1) if duration_ms > 0 else 0,
                    'release_date': episode.get('release_date', 'Unknown'),
                    'episode_id': episode.get('id', 'Unknown'),
                    'show_id': episode.get('show', {}).get('id', 'Unknown')
                })
            
            # Sort by listened date (most recent first)
            listening_history.sort(key=lambda x: x['listened_date'], reverse=True)
            
            print(f"✅ Found {len(listening_history)} episodes in your listening history")
            return listening_history
            
        except Exception as e:
            print(f"❌ Error fetching listening history: {e}")
            return []
    
    def analyze_weekly_listening_patterns(self, listening_history):
        """Analyze weekly podcast listening patterns"""
        print(f"\n📊 WEEKLY PODCAST LISTENING ANALYSIS")
        print("=" * 60)
        
        if not listening_history:
            print("❌ No listening history to analyze")
            return {}
        
        # Group by week
        weekly_data = defaultdict(lambda: {
            'episodes': [],
            'total_hours': 0,
            'total_episodes': 0,
            'shows': set(),
            'publishers': set()
        })
        
        for episode in listening_history:
            # Get week start (Monday)
            listened_date = episode['listened_date']
            week_start = listened_date - timedelta(days=listened_date.weekday())
            week_key = week_start.strftime('%Y-%m-%d')
            
            weekly_data[week_key]['episodes'].append(episode)
            weekly_data[week_key]['total_hours'] += episode['listening_hours']
            weekly_data[week_key]['total_episodes'] += 1
            weekly_data[week_key]['shows'].add(episode['show_name'])
            weekly_data[week_key]['publishers'].add(episode['publisher'])
        
        # Convert sets to lists for JSON serialization
        for week_data in weekly_data.values():
            week_data['shows'] = list(week_data['shows'])
            week_data['publishers'] = list(week_data['publishers'])
        
        # Sort weeks (most recent first)
        sorted_weeks = sorted(weekly_data.items(), key=lambda x: x[0], reverse=True)
        
        # Display results
        print(f"📅 WEEKLY BREAKDOWN:")
        print("-" * 50)
        
        total_weeks_with_data = len(sorted_weeks)
        total_hours_all_time = sum(week['total_hours'] for week in weekly_data.values())
        
        for i, (week_start, week_data) in enumerate(sorted_weeks[:8], 1):  # Show last 8 weeks
            week_date = datetime.strptime(week_start, '%Y-%m-%d')
            week_label = f"Week of {week_date.strftime('%B %d, %Y')}"
            
            print(f"\n🗓️  {week_label}")
            print(f"   🎧 {week_data['total_hours']:.1f} hours ({week_data['total_episodes']} episodes)")
            print(f"   📺 {len(week_data['shows'])} shows: {', '.join(week_data['shows'][:3])}")
            if len(week_data['shows']) > 3:
                print(f"      + {len(week_data['shows']) - 3} more...")
        
        # Overall statistics
        print(f"\n📈 OVERALL STATISTICS:")
        print("-" * 50)
        print(f"📊 Total listening time: {total_hours_all_time:.1f} hours")
        print(f"📅 Weeks with data: {total_weeks_with_data}")
        print(f"⏰ Average per week: {total_hours_all_time/total_weeks_with_data:.1f} hours" if total_weeks_with_data > 0 else "N/A")
        print(f"🎙️  Total episodes: {len(listening_history)}")
        
        # Recent activity (last 7 days)
        now = datetime.now(tz=listening_history[0]['listened_date'].tzinfo) if listening_history else datetime.now()
        last_week = now - timedelta(days=7)
        
        recent_episodes = [ep for ep in listening_history if ep['listened_date'] >= last_week]
        recent_hours = sum(ep['listening_hours'] for ep in recent_episodes)
        
        print(f"\n🔥 LAST 7 DAYS:")
        print(f"   🎧 {recent_hours:.1f} hours ({len(recent_episodes)} episodes)")
        
        if recent_episodes:
            recent_shows = set(ep['show_name'] for ep in recent_episodes)
            print(f"   📺 Shows: {', '.join(list(recent_shows)[:3])}")
        
        return {
            'weekly_data': dict(weekly_data),
            'total_hours': total_hours_all_time,
            'total_episodes': len(listening_history),
            'weeks_with_data': total_weeks_with_data,
            'recent_7_days_hours': recent_hours,
            'recent_7_days_episodes': len(recent_episodes)
        }
    
    def analyze_show_preferences(self, listening_history):
        """Analyze which shows you listen to most"""
        print(f"\n🎙️  TOP PODCAST SHOWS BY LISTENING TIME")
        print("=" * 60)
        
        # Group by show
        show_stats = defaultdict(lambda: {
            'total_hours': 0,
            'episodes': 0,
            'publisher': 'Unknown',
            'avg_completion': 0,
            'recent_episode': None
        })
        
        for episode in listening_history:
            show_name = episode['show_name']
            show_stats[show_name]['total_hours'] += episode['listening_hours']
            show_stats[show_name]['episodes'] += 1
            show_stats[show_name]['publisher'] = episode['publisher']
            
            if not show_stats[show_name]['recent_episode'] or episode['listened_date'] > show_stats[show_name]['recent_episode']['listened_date']:
                show_stats[show_name]['recent_episode'] = episode
        
        # Calculate average completion rate
        for show_name, stats in show_stats.items():
            show_episodes = [ep for ep in listening_history if ep['show_name'] == show_name]
            avg_completion = sum(ep['progress_percentage'] for ep in show_episodes) / len(show_episodes)
            stats['avg_completion'] = round(avg_completion, 1)
        
        # Sort by total listening time
        sorted_shows = sorted(show_stats.items(), key=lambda x: x[1]['total_hours'], reverse=True)
        
        print(f"📊 TOP 10 SHOWS:")
        print("-" * 50)
        
        for i, (show_name, stats) in enumerate(sorted_shows[:10], 1):
            recent_ep = stats['recent_episode']
            recent_date = recent_ep['listened_date'].strftime('%m/%d') if recent_ep else 'N/A'
            
            print(f"{i:2d}. {show_name}")
            print(f"    ⏰ {stats['total_hours']:.1f}h ({stats['episodes']} episodes)")
            print(f"    📊 {stats['avg_completion']:.1f}% avg completion")
            print(f"    📅 Last: {recent_date} | 🏢 {stats['publisher']}")
        
        return dict(show_stats)
    
    def create_listening_report(self):
        """Create comprehensive listening report"""
        print("🎧 COMPREHENSIVE PODCAST LISTENING HOURS REPORT")
        print("=" * 70)
        print("Analyzing your actual podcast listening history and hours")
        print("=" * 70)
        
        # Get listening history
        listening_history = self.get_podcast_listening_history()
        
        if not listening_history:
            print("❌ No listening history found. You may need to save/like episodes as you listen.")
            return
        
        # Analyze weekly patterns
        weekly_analysis = self.analyze_weekly_listening_patterns(listening_history)
        
        # Analyze show preferences
        show_analysis = self.analyze_show_preferences(listening_history)
        
        # Save comprehensive report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        report_data = {
            'timestamp': timestamp,
            'listening_history': listening_history,
            'weekly_analysis': weekly_analysis,
            'show_analysis': show_analysis,
            'summary': {
                'total_hours': weekly_analysis['total_hours'],
                'total_episodes': weekly_analysis['total_episodes'],
                'last_7_days_hours': weekly_analysis['recent_7_days_hours'],
                'top_show': max(show_analysis.items(), key=lambda x: x[1]['total_hours'])[0] if show_analysis else None
            }
        }
        
        # Save detailed JSON report
        report_file = os.path.join(DATA_DIR, f"listening_hours_report_{timestamp}.json")
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False, default=str)
        
        # Save CSV for easy analysis
        if listening_history:
            df = pd.DataFrame(listening_history)
            csv_file = os.path.join(DATA_DIR, f"listening_history_{timestamp}.csv")
            df.to_csv(csv_file, index=False)
            
            print(f"\n💾 Reports saved:")
            print(f"   📄 Detailed report: {report_file}")
            print(f"   📊 CSV data: {csv_file}")
        
        print(f"\n✨ Analysis complete!")
        print(f"\n🎯 KEY INSIGHTS:")
        print(f"   • Found {weekly_analysis['total_episodes']} episodes in your history")
        print(f"   • Total listening time: {weekly_analysis['total_hours']:.1f} hours")
        print(f"   • Last 7 days: {weekly_analysis['recent_7_days_hours']:.1f} hours")
        print(f"   • This data comes from episodes you've saved/liked while listening")

def main():
    """Main entry point"""
    try:
        analyzer = PodcastListeningHoursAnalyzer()
        analyzer.create_listening_report()
    except KeyboardInterrupt:
        print("\n👋 Analysis cancelled!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 