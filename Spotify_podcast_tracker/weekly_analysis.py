#!/usr/bin/env python3
"""
Weekly Podcast Analysis - Enhanced Spotify Tracker
Analyzes your podcast listening patterns over time to calculate weekly hours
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
    SPOTIFY_SCOPES,
    DATA_DIR,
    CACHE_DIR
)

class WeeklyPodcastAnalyzer:
    def __init__(self):
        """Initialize the Weekly Podcast Analyzer"""
        self.sp = None
        self.user_id = None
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
    
    def get_all_recent_items(self, limit=50):
        """Get all recent items (up to 50) with timestamps"""
        try:
            print(f"🔍 Fetching last {limit} played items...")
            results = self.sp.current_user_recently_played(limit=limit)
            
            all_items = []
            podcasts = []
            
            for item in results['items']:
                track = item['track']
                played_at = datetime.fromisoformat(item['played_at'].replace('Z', '+00:00'))
                
                # Add to all items for analysis
                item_data = {
                    'played_at': played_at,
                    'name': track['name'],
                    'type': track.get('type', 'track'),
                    'duration_ms': track['duration_ms']
                }
                
                # Add type-specific info
                if track.get('type') == 'episode':
                    item_data.update({
                        'show_name': track['show']['name'],
                        'publisher': track['show']['publisher'],
                        'episode_id': track['id'],
                        'show_id': track['show']['id']
                    })
                    podcasts.append(item_data)
                else:
                    item_data.update({
                        'artist': track['artists'][0]['name'],
                        'album': track['album']['name']
                    })
                
                all_items.append(item_data)
            
            return all_items, podcasts
            
        except Exception as e:
            print(f"❌ Error fetching data: {e}")
            return [], []
    
    def analyze_time_coverage(self, items):
        """Analyze the time range covered by the data"""
        if not items:
            return None
        
        times = [item['played_at'] for item in items]
        earliest = min(times)
        latest = max(times)
        
        time_span = latest - earliest
        days_covered = time_span.days + 1
        
        return {
            'earliest': earliest,
            'latest': latest,
            'days_covered': days_covered,
            'time_span': time_span
        }
    
    def calculate_weekly_stats(self, podcasts):
        """Calculate weekly podcast listening statistics"""
        if not podcasts:
            return {}
        
        # Group by week
        weekly_data = defaultdict(lambda: {
            'episodes': 0,
            'total_duration_ms': 0,
            'shows': set(),
            'dates': []
        })
        
        for podcast in podcasts:
            # Get the Monday of the week (ISO week)
            played_date = podcast['played_at'].date()
            # Find Monday of that week
            days_since_monday = played_date.weekday()
            monday = played_date - timedelta(days=days_since_monday)
            week_key = monday.strftime('%Y-%m-%d')
            
            weekly_data[week_key]['episodes'] += 1
            weekly_data[week_key]['total_duration_ms'] += podcast['duration_ms']
            weekly_data[week_key]['shows'].add(podcast['show_name'])
            weekly_data[week_key]['dates'].append(played_date)
        
        # Convert to readable format
        weekly_stats = {}
        for week, data in weekly_data.items():
            weekly_stats[week] = {
                'week_start': week,
                'episodes': data['episodes'],
                'hours': data['total_duration_ms'] / (1000 * 60 * 60),  # Convert to hours
                'minutes': data['total_duration_ms'] / (1000 * 60),     # Convert to minutes
                'unique_shows': len(data['shows']),
                'shows': list(data['shows']),
                'days_active': len(set(data['dates']))
            }
        
        return weekly_stats
    
    def display_analysis(self, all_items, podcasts, time_coverage, weekly_stats):
        """Display comprehensive analysis"""
        print("\n📊 PODCAST LISTENING ANALYSIS")
        print("=" * 60)
        
        # Overall stats
        total_items = len(all_items)
        podcast_count = len(podcasts)
        music_count = total_items - podcast_count
        
        print(f"\n🎯 Data Overview:")
        print(f"   📊 Total items analyzed: {total_items}")
        print(f"   🎙️  Podcast episodes: {podcast_count}")
        print(f"   🎵 Music tracks: {music_count}")
        
        if time_coverage:
            print(f"\n⏰ Time Coverage:")
            print(f"   📅 From: {time_coverage['earliest'].strftime('%Y-%m-%d %H:%M')}")
            print(f"   📅 To: {time_coverage['latest'].strftime('%Y-%m-%d %H:%M')}")
            print(f"   📆 Days covered: {time_coverage['days_covered']} days")
        
        if not podcasts:
            print(f"\n🎧 No podcast episodes found in your recent listening history.")
            print(f"   Consider listening to some podcasts and running this again!")
            return
        
        # Weekly breakdown
        if weekly_stats:
            print(f"\n📈 WEEKLY PODCAST BREAKDOWN:")
            print("=" * 60)
            
            total_weeks = len(weekly_stats)
            total_hours = sum(week['hours'] for week in weekly_stats.values())
            avg_hours_per_week = total_hours / total_weeks if total_weeks > 0 else 0
            
            print(f"\n🎯 Weekly Summary:")
            print(f"   📊 Weeks analyzed: {total_weeks}")
            print(f"   ⏱️  Total podcast hours: {total_hours:.1f} hours")
            print(f"   📊 Average per week: {avg_hours_per_week:.1f} hours/week")
            
            # Show each week
            sorted_weeks = sorted(weekly_stats.items())
            for week_start, stats in sorted_weeks:
                week_end = (datetime.strptime(week_start, '%Y-%m-%d') + timedelta(days=6)).strftime('%m/%d')
                week_start_display = datetime.strptime(week_start, '%Y-%m-%d').strftime('%m/%d')
                
                print(f"\n📅 Week {week_start_display}-{week_end}:")
                print(f"   🎙️  Episodes: {stats['episodes']}")
                print(f"   ⏱️  Time: {stats['hours']:.1f} hours ({stats['minutes']:.0f} minutes)")
                print(f"   📺 Shows: {stats['unique_shows']} unique")
                print(f"   📆 Active days: {stats['days_active']}")
                
                if len(stats['shows']) <= 3:
                    print(f"   🎧 Shows: {', '.join(stats['shows'])}")
                else:
                    print(f"   🎧 Top shows: {', '.join(list(stats['shows'])[:3])}...")
        
        # Show recent episodes
        if podcasts:
            print(f"\n🎧 RECENT PODCAST EPISODES:")
            print("=" * 60)
            
            recent_podcasts = sorted(podcasts, key=lambda x: x['played_at'], reverse=True)[:10]
            
            for i, podcast in enumerate(recent_podcasts, 1):
                duration_minutes = podcast['duration_ms'] // 60000
                played_time = podcast['played_at'].strftime('%m/%d %H:%M')
                
                print(f"\n{i}. 🎙️  {podcast['name']}")
                print(f"   📺 {podcast['show_name']}")
                print(f"   ⏰ {played_time} • {duration_minutes} min")
    
    def save_analysis(self, all_items, podcasts, weekly_stats):
        """Save analysis data"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save detailed podcast data
        if podcasts:
            # Convert datetime objects to strings for JSON serialization
            podcasts_json = []
            for p in podcasts:
                p_copy = p.copy()
                p_copy['played_at'] = p_copy['played_at'].isoformat()
                podcasts_json.append(p_copy)
            
            json_path = os.path.join(DATA_DIR, f"podcast_analysis_{timestamp}.json")
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump({
                    'analysis_date': datetime.now().isoformat(),
                    'total_items': len(all_items),
                    'podcast_episodes': podcasts_json,
                    'weekly_stats': weekly_stats
                }, f, indent=2, ensure_ascii=False)
            
            # Save CSV for easy analysis
            df = pd.DataFrame(podcasts)
            csv_path = os.path.join(DATA_DIR, f"podcast_analysis_{timestamp}.csv")
            df.to_csv(csv_path, index=False)
            
            print(f"\n💾 Analysis saved:")
            print(f"   📄 {json_path}")
            print(f"   📊 {csv_path}")
    
    def run(self):
        """Run the weekly analysis"""
        print("📊 Spotify Weekly Podcast Analyzer")
        print("=" * 50)
        
        if not self.sp:
            return
        
        # Get data
        all_items, podcasts = self.get_all_recent_items(50)
        
        if not all_items:
            print("❌ No data retrieved from Spotify")
            return
        
        # Analyze
        time_coverage = self.analyze_time_coverage(all_items)
        weekly_stats = self.calculate_weekly_stats(podcasts)
        
        # Display results
        self.display_analysis(all_items, podcasts, time_coverage, weekly_stats)
        
        # Save data
        if podcasts:
            self.save_analysis(all_items, podcasts, weekly_stats)
        
        print(f"\n✨ Analysis complete!")
        
        # Recommendations
        if podcasts and weekly_stats:
            avg_hours = sum(week['hours'] for week in weekly_stats.values()) / len(weekly_stats)
            print(f"\n💡 Insights:")
            if avg_hours < 2:
                print(f"   📊 You're a light podcast listener (~{avg_hours:.1f}h/week)")
            elif avg_hours < 5:
                print(f"   📊 You're a moderate podcast listener (~{avg_hours:.1f}h/week)")
            else:
                print(f"   📊 You're a heavy podcast listener (~{avg_hours:.1f}h/week)")
            
            print(f"   🔄 Run this tool regularly to build long-term listening data!")

def main():
    """Main entry point"""
    try:
        analyzer = WeeklyPodcastAnalyzer()
        analyzer.run()
    except KeyboardInterrupt:
        print("\n👋 Analysis cancelled!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")

if __name__ == "__main__":
    main() 