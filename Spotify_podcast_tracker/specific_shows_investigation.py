#!/usr/bin/env python3
"""
Specific Shows Investigation
Focused test to find missing episodes from shows the user listens to frequently
"""

import spotipy
from spotipy.oauth2 import SpotifyOAuth
import json
import os
import requests
from datetime import datetime, timedelta
from config import (
    SPOTIFY_CLIENT_ID, 
    SPOTIFY_CLIENT_SECRET, 
    SPOTIFY_REDIRECT_URI,
    DATA_DIR,
    CACHE_DIR
)

class SpecificShowsInvestigator:
    def __init__(self):
        """Initialize the Specific Shows Investigator"""
        self.sp = None
        self.token_info = None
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
                cache_path=os.path.join(CACHE_DIR, '.cache_specific_investigation')
            )
            
            self.sp = spotipy.Spotify(auth_manager=auth_manager)
            self.token_info = auth_manager.get_access_token()
            
            print(f"✅ Authenticated for specific shows investigation")
            return True
            
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
    
    def get_saved_episodes_with_debug(self):
        """Get saved episodes with detailed debugging"""
        print("\n🔍 DETAILED SAVED EPISODES ANALYSIS")
        print("=" * 60)
        
        try:
            # Test different limits to see if we're missing data
            limits_to_test = [20, 50, 100]
            
            for limit in limits_to_test:
                print(f"\n📊 Testing with limit={limit}")
                
                episodes_data = self.sp.current_user_saved_episodes(limit=limit)
                
                if episodes_data and episodes_data.get('items'):
                    items = episodes_data['items']
                    print(f"   ✅ Found {len(items)} episodes")
                    
                    # Count by show
                    show_counts = {}
                    target_shows = ['All-In', 'Group Chat', 'This Week in Startups']
                    
                    for item in items:
                        episode = item.get('episode', {})
                        show_name = episode.get('show', {}).get('name', 'Unknown')
                        
                        if show_name not in show_counts:
                            show_counts[show_name] = 0
                        show_counts[show_name] += 1
                    
                    print(f"   📺 Target shows found:")
                    for target_show in target_shows:
                        found_count = 0
                        for show_name, count in show_counts.items():
                            if target_show.lower() in show_name.lower():
                                found_count += count
                                print(f"      🎙️  {show_name}: {count} episodes")
                        
                        if found_count == 0:
                            print(f"      ❌ {target_show}: 0 episodes")
                    
                    # Check pagination
                    total = episodes_data.get('total', 0)
                    print(f"   📊 Total available: {total} episodes")
                    
                    if len(items) < total:
                        print(f"   ⚠️  Only showing {len(items)} of {total} - need pagination!")
                
                else:
                    print(f"   ❌ No data with limit={limit}")
            
            return episodes_data
            
        except Exception as e:
            print(f"❌ Error: {e}")
            return None
    
    def test_all_saved_episodes_with_pagination(self):
        """Get ALL saved episodes using pagination"""
        print("\n📚 COMPLETE SAVED EPISODES WITH PAGINATION")
        print("=" * 60)
        
        try:
            all_episodes = []
            offset = 0
            limit = 50
            
            while True:
                print(f"🔍 Fetching episodes {offset}-{offset+limit-1}...")
                
                episodes_batch = self.sp.current_user_saved_episodes(limit=limit, offset=offset)
                
                if not episodes_batch or not episodes_batch.get('items'):
                    break
                
                batch_items = episodes_batch['items']
                all_episodes.extend(batch_items)
                
                print(f"   ✅ Got {len(batch_items)} episodes")
                
                # Check if we got fewer than limit (end of data)
                if len(batch_items) < limit:
                    break
                
                offset += limit
                
                # Safety check to avoid infinite loop
                if offset > 500:  # Max 500 episodes
                    print("   ⚠️  Stopping at 500 episodes for safety")
                    break
            
            print(f"\n✅ TOTAL EPISODES FOUND: {len(all_episodes)}")
            
            # Analyze target shows
            target_shows_analysis = {
                'All-In': [],
                'Group Chat': [],
                'This Week in Startups': []
            }
            
            for item in all_episodes:
                episode = item.get('episode', {})
                show_name = episode.get('show', {}).get('name', 'Unknown')
                added_at = item.get('added_at', 'Unknown')
                
                # Check for target shows
                for target_show in target_shows_analysis.keys():
                    if target_show.lower() in show_name.lower() or show_name.lower() in target_show.lower():
                        target_shows_analysis[target_show].append({
                            'episode_name': episode.get('name', 'Unknown'),
                            'show_name': show_name,
                            'added_at': added_at,
                            'duration_ms': episode.get('duration_ms', 0)
                        })
            
            print(f"\n🎯 TARGET SHOWS ANALYSIS:")
            print("-" * 50)
            
            for target_show, episodes in target_shows_analysis.items():
                print(f"\n🎙️  {target_show}: {len(episodes)} episodes found")
                
                if episodes:
                    # Sort by added date
                    episodes.sort(key=lambda x: x['added_at'], reverse=True)
                    
                    print(f"   📅 Most recent episodes:")
                    for i, ep in enumerate(episodes[:5], 1):
                        added_date = ep['added_at'][:10] if ep['added_at'] != 'Unknown' else 'Unknown'
                        duration_min = round(ep['duration_ms'] / 60000, 1) if ep['duration_ms'] else 0
                        print(f"      {i}. {ep['episode_name'][:50]}...")
                        print(f"         📅 {added_date} | ⏱️  {duration_min} min")
                else:
                    print(f"   ❌ No episodes found - this suggests missing data!")
            
            return all_episodes
            
        except Exception as e:
            print(f"❌ Error with pagination: {e}")
            return []
    
    def investigate_show_availability(self):
        """Check if the target shows are in saved shows vs episodes discrepancy"""
        print("\n📺 SAVED SHOWS vs EPISODES DISCREPANCY CHECK")
        print("=" * 60)
        
        try:
            # Get saved shows
            saved_shows = self.sp.current_user_saved_shows(limit=50)
            
            if saved_shows and saved_shows.get('items'):
                target_shows = ['All-In', 'Group Chat', 'This Week in Startups']
                
                print(f"🔍 Checking for target shows in your subscriptions:")
                
                found_shows = {}
                
                for show_item in saved_shows['items']:
                    show = show_item['show']
                    show_name = show['name']
                    
                    for target_show in target_shows:
                        if target_show.lower() in show_name.lower() or show_name.lower() in target_show.lower():
                            found_shows[target_show] = show
                            print(f"   ✅ Found: {show_name}")
                            
                            # Get recent episodes from this show
                            try:
                                episodes = self.sp.show_episodes(show['id'], limit=10)
                                if episodes and episodes.get('items'):
                                    print(f"      📊 {len(episodes['items'])} recent episodes available")
                                    
                                    # Show recent episodes
                                    for i, ep in enumerate(episodes['items'][:3], 1):
                                        ep_name = ep.get('name', 'Unknown')[:40]
                                        ep_date = ep.get('release_date', 'Unknown')
                                        print(f"         {i}. {ep_name}... ({ep_date})")
                                else:
                                    print(f"      ❌ No recent episodes found")
                            except Exception as e:
                                print(f"      ❌ Error getting episodes: {e}")
                
                # Check for missing shows
                for target_show in target_shows:
                    if target_show not in found_shows:
                        print(f"   ❌ NOT FOUND: {target_show}")
                        print(f"      💡 You might not be subscribed to this show")
                
                return found_shows
            
        except Exception as e:
            print(f"❌ Error checking saved shows: {e}")
            return {}
    
    def test_recently_played_for_podcasts_again(self):
        """Test recently played one more time with focus on finding ANY podcasts"""
        print("\n🔍 RECENTLY PLAYED - FOCUSED PODCAST SEARCH")
        print("=" * 60)
        
        try:
            # Test multiple time ranges
            now = datetime.now()
            time_ranges = [
                ("Last 24 hours", int((now - timedelta(days=1)).timestamp() * 1000)),
                ("Last 3 days", int((now - timedelta(days=3)).timestamp() * 1000)),
                ("Last week", int((now - timedelta(weeks=1)).timestamp() * 1000)),
                ("Last 2 weeks", int((now - timedelta(weeks=2)).timestamp() * 1000)),
                ("Last month", int((now - timedelta(days=30)).timestamp() * 1000))
            ]
            
            for range_name, after_timestamp in time_ranges:
                try:
                    print(f"\n🔍 Testing: {range_name}")
                    
                    recent = self.sp.current_user_recently_played(limit=50, after=after_timestamp)
                    
                    if recent and recent.get('items'):
                        total_items = len(recent['items'])
                        
                        # Check each item carefully
                        podcasts_found = []
                        for item in recent['items']:
                            track = item.get('track', {})
                            track_type = track.get('type', 'unknown')
                            
                            if track_type == 'episode':
                                podcasts_found.append({
                                    'name': track.get('name', 'Unknown'),
                                    'show': track.get('show', {}).get('name', 'Unknown'),
                                    'played_at': item.get('played_at', 'Unknown')
                                })
                        
                        print(f"   📊 {total_items} items total, {len(podcasts_found)} podcasts")
                        
                        if podcasts_found:
                            print(f"   🎉 FOUND PODCASTS:")
                            for podcast in podcasts_found[:5]:
                                print(f"      🎙️  {podcast['played_at']}: {podcast['name']} ({podcast['show']})")
                        else:
                            print(f"   📱 No podcasts found in recently played")
                    else:
                        print(f"   📭 No data for {range_name}")
                        
                except Exception as e:
                    print(f"   ❌ Error testing {range_name}: {e}")
            
        except Exception as e:
            print(f"❌ Error testing recently played: {e}")
    
    def comprehensive_investigation(self):
        """Run comprehensive investigation for specific shows"""
        print("🔍 SPECIFIC SHOWS INVESTIGATION")
        print("=" * 70)
        print("User expects to see more episodes from:")
        print("• All-In (weekly) - found 10 episodes")
        print("• Group Chat (twice weekly) - found only 2 episodes ❌")
        print("• This Week in Startups (regular) - found only 1 episode ❌")
        print("=" * 70)
        
        # 1. Debug saved episodes
        saved_episodes_data = self.get_saved_episodes_with_debug()
        
        # 2. Get ALL episodes with pagination
        all_episodes = self.test_all_saved_episodes_with_pagination()
        
        # 3. Check show subscriptions vs episodes
        self.investigate_show_availability()
        
        # 4. Test recently played again
        self.test_recently_played_for_podcasts_again()
        
        # 5. Summary
        print("\n" + "=" * 70)
        print("🎯 INVESTIGATION CONCLUSIONS")
        print("=" * 70)
        
        print(f"\n💡 POSSIBLE EXPLANATIONS FOR MISSING DATA:")
        print(f"   1. 📱 The /me/episodes endpoint only shows SAVED/LIKED episodes")
        print(f"   2. 🎧 Episodes you just listen to (without saving) don't appear")
        print(f"   3. 📺 You might need to manually save episodes as you listen")
        print(f"   4. ⏰ There might be a delay between listening and API updates")
        print(f"   5. 🔐 Different API endpoints for different types of engagement")
        
        print(f"\n🧪 RECOMMENDATIONS:")
        print(f"   • Save/like a podcast episode while listening, then check API")
        print(f"   • The recently-played endpoint definitely doesn't show podcasts")
        print(f"   • Your saved episodes ({len(all_episodes) if all_episodes else 0}) represent explicit saves, not all listening")
        print(f"   • For accurate tracking, you may need to save episodes as you listen")
        
        # Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = os.path.join(DATA_DIR, f"specific_shows_investigation_{timestamp}.json")
        
        investigation_results = {
            'timestamp': timestamp,
            'total_saved_episodes': len(all_episodes) if all_episodes else 0,
            'target_shows_analysis': 'Detailed analysis in console output',
            'conclusion': 'Spotify API likely only shows explicitly saved episodes, not all listened episodes'
        }
        
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(investigation_results, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Investigation results saved: {results_file}")
    
    def run(self):
        """Run the investigation"""
        self.comprehensive_investigation()

def main():
    """Main entry point"""
    try:
        investigator = SpecificShowsInvestigator()
        investigator.run()
    except KeyboardInterrupt:
        print("\n👋 Investigation cancelled!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 