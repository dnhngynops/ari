#!/usr/bin/env python3
"""
Podcast Listening History Investigation
Specifically focused on finding actual podcast listening history (not just available episodes)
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

class PodcastListeningHistoryInvestigator:
    def __init__(self):
        """Initialize the Podcast Listening History Investigator"""
        self.sp = None
        self.token_info = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with all possible scopes"""
        try:
            # Use ALL possible scopes to ensure we don't miss anything
            all_scopes = [
                'user-read-recently-played',
                'user-read-playback-state', 
                'user-read-currently-playing',
                'user-library-read',
                'user-read-playback-position',
                'user-read-private',
                'user-read-email',
                'streaming',
                'app-remote-control',
                'user-modify-playback-state',
                'playlist-read-private',
                'playlist-read-collaborative',
                'user-follow-read',
                'user-top-read'
            ]
            
            auth_manager = SpotifyOAuth(
                client_id=SPOTIFY_CLIENT_ID,
                client_secret=SPOTIFY_CLIENT_SECRET,
                redirect_uri=SPOTIFY_REDIRECT_URI,
                scope=' '.join(all_scopes),
                cache_path=os.path.join(CACHE_DIR, '.cache_history_investigation')
            )
            
            self.sp = spotipy.Spotify(auth_manager=auth_manager)
            self.token_info = auth_manager.get_access_token()
            
            print(f"✅ Authenticated for listening history investigation")
            return True
            
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
    
    def investigate_episodes_endpoint_thoroughly(self):
        """Thoroughly investigate what the /me/episodes endpoint actually returns"""
        print("\n🔍 DEEP DIVE: /me/episodes endpoint")
        print("=" * 60)
        print("Investigating if this shows LISTENED episodes vs just SAVED episodes")
        
        if not self.token_info:
            print("❌ No token available")
            return
        
        access_token = self.token_info['access_token']
        headers = {'Authorization': f'Bearer {access_token}'}
        
        # Test different parameters on episodes endpoint
        test_urls = [
            ("Episodes (default)", "https://api.spotify.com/v1/me/episodes"),
            ("Episodes limit 50", "https://api.spotify.com/v1/me/episodes?limit=50"),
            ("Episodes with market", "https://api.spotify.com/v1/me/episodes?market=US"),
            ("Episodes with offset", "https://api.spotify.com/v1/me/episodes?limit=20&offset=0"),
        ]
        
        for name, url in test_urls:
            try:
                print(f"\n🔍 Testing: {name}")
                print(f"   URL: {url}")
                
                response = requests.get(url, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if 'items' in data and data['items']:
                        print(f"   ✅ Found {len(data['items'])} episodes!")
                        
                        # Analyze the first few episodes
                        for i, item in enumerate(data['items'][:3], 1):
                            episode = item.get('episode', {})
                            added_at = item.get('added_at', 'No date')
                            
                            print(f"   📅 Episode {i}: {episode.get('name', 'No name')[:50]}...")
                            print(f"      🎙️  Show: {episode.get('show', {}).get('name', 'No show')}")
                            print(f"      📅 Added/Played: {added_at}")
                            
                            # Check for listening progress indicators
                            resume_point = episode.get('resume_point', {})
                            if resume_point:
                                print(f"      ⏱️  Resume point: {resume_point}")
                            
                        return data  # Return first successful result
                    else:
                        print(f"   📭 No episodes found")
                else:
                    print(f"   ❌ Failed: {response.status_code} - {response.text[:100]}")
                    
            except Exception as e:
                print(f"   ❌ Error: {e}")
        
        return None
    
    def test_alternative_history_endpoints(self):
        """Test alternative endpoints that might contain podcast listening history"""
        print("\n🔍 TESTING ALTERNATIVE HISTORY ENDPOINTS")
        print("=" * 60)
        
        if not self.token_info:
            print("❌ No token available")
            return
        
        access_token = self.token_info['access_token']
        headers = {'Authorization': f'Bearer {access_token}'}
        
        # Alternative endpoints that might have podcast history
        alternative_endpoints = [
            ("Recently Played with episodes filter", "https://api.spotify.com/v1/me/player/recently-played?limit=50"),
            ("Top Items Episodes", "https://api.spotify.com/v1/me/top/episodes"),
            ("Player Queue", "https://api.spotify.com/v1/me/player/queue"),
            ("Recently Played (extended)", "https://api.spotify.com/v1/me/player/recently-played?limit=50&after=1640995200000"),  # Jan 1, 2022
        ]
        
        for name, url in alternative_endpoints:
            try:
                print(f"\n🔍 Testing: {name}")
                response = requests.get(url, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"   ✅ Success - {len(str(data))} chars")
                    
                    # Look for podcast episodes in the response
                    data_str = json.dumps(data).lower()
                    if 'episode' in data_str:
                        print(f"   🎙️  Contains 'episode' - potential podcast data!")
                        
                        # Try to find actual episodes
                        if 'items' in data:
                            episode_count = 0
                            for item in data['items']:
                                if isinstance(item, dict):
                                    # Check different structures
                                    if item.get('type') == 'episode':
                                        episode_count += 1
                                    elif 'track' in item and item['track'].get('type') == 'episode':
                                        episode_count += 1
                                    elif 'episode' in str(item).lower():
                                        episode_count += 1
                            
                            if episode_count > 0:
                                print(f"   🎉 FOUND {episode_count} EPISODES!")
                    else:
                        print(f"   📱 No episode indicators found")
                        
                elif response.status_code == 404:
                    print(f"   ❌ Endpoint doesn't exist")
                else:
                    print(f"   ❌ Failed: {response.status_code}")
                    
            except Exception as e:
                print(f"   ❌ Error: {e}")
    
    def test_recently_played_time_ranges(self):
        """Test recently played with different time ranges to see if podcasts appear"""
        print("\n🔍 TESTING RECENTLY PLAYED WITH TIME RANGES")
        print("=" * 60)
        print("Testing if podcasts show up in recently-played with different time windows")
        
        # Test different time ranges
        now = datetime.now()
        time_ranges = [
            ("Last hour", int((now - timedelta(hours=1)).timestamp() * 1000)),
            ("Last 6 hours", int((now - timedelta(hours=6)).timestamp() * 1000)),
            ("Last 24 hours", int((now - timedelta(days=1)).timestamp() * 1000)),
            ("Last week", int((now - timedelta(weeks=1)).timestamp() * 1000)),
            ("Last month", int((now - timedelta(days=30)).timestamp() * 1000))
        ]
        
        for range_name, after_timestamp in time_ranges:
            try:
                print(f"\n🔍 Testing: {range_name}")
                
                recent = self.sp.current_user_recently_played(limit=50, after=after_timestamp)
                
                if recent and recent.get('items'):
                    total_items = len(recent['items'])
                    podcast_count = 0
                    music_count = 0
                    
                    for item in recent['items']:
                        if item['track'].get('type') == 'episode':
                            podcast_count += 1
                        else:
                            music_count += 1
                    
                    print(f"   📊 Found {total_items} items: {podcast_count} podcasts, {music_count} music")
                    
                    if podcast_count > 0:
                        print(f"   🎉 FOUND PODCASTS IN {range_name.upper()}!")
                        for item in recent['items']:
                            if item['track'].get('type') == 'episode':
                                track = item['track']
                                played_at = item['played_at']
                                print(f"      🎙️  {played_at}: {track.get('name')}")
                else:
                    print(f"   📭 No data for {range_name}")
                    
            except Exception as e:
                print(f"   ❌ Error testing {range_name}: {e}")
    
    def check_api_documentation_hints(self):
        """Check for any undocumented or less obvious endpoints"""
        print("\n📚 CHECKING FOR ADDITIONAL PODCAST HISTORY ENDPOINTS")
        print("=" * 60)
        
        if not self.token_info:
            print("❌ No token available")
            return
        
        access_token = self.token_info['access_token']
        headers = {'Authorization': f'Bearer {access_token}'}
        
        # Try some less obvious endpoints
        experimental_endpoints = [
            ("User's episode listening history", "https://api.spotify.com/v1/me/episodes/history"),
            ("Podcast playback history", "https://api.spotify.com/v1/me/player/podcast-history"),
            ("Episode resume points", "https://api.spotify.com/v1/me/episodes/resume-points"),
            ("Listening activity", "https://api.spotify.com/v1/me/listening-activity"),
            ("User activity feed", "https://api.spotify.com/v1/me/activity"),
        ]
        
        for name, url in experimental_endpoints:
            try:
                print(f"\n🔍 Testing experimental: {name}")
                response = requests.get(url, headers=headers)
                
                if response.status_code == 200:
                    print(f"   🎉 SUCCESS! Found working endpoint: {name}")
                    data = response.json()
                    print(f"   📊 Data length: {len(str(data))} chars")
                elif response.status_code == 404:
                    print(f"   ❌ Endpoint doesn't exist")
                elif response.status_code == 403:
                    print(f"   🔒 Access forbidden (might need different scopes)")
                else:
                    print(f"   ❌ Status {response.status_code}")
                    
            except Exception as e:
                print(f"   ❌ Error: {e}")
    
    def comprehensive_listening_history_investigation(self):
        """Run comprehensive investigation for podcast listening history"""
        print("🔍 COMPREHENSIVE PODCAST LISTENING HISTORY INVESTIGATION")
        print("=" * 70)
        print("GOAL: Find actual podcast listening history (not just available episodes)")
        print("=" * 70)
        
        if not self.sp:
            return
        
        # 1. Deep dive into episodes endpoint
        episodes_data = self.investigate_episodes_endpoint_thoroughly()
        
        # 2. Test alternative history endpoints
        self.test_alternative_history_endpoints()
        
        # 3. Test recently played with time ranges
        self.test_recently_played_time_ranges()
        
        # 4. Check experimental endpoints
        self.check_api_documentation_hints()
        
        # 5. Summary and verdict
        print("\n" + "=" * 70)
        print("🎯 INVESTIGATION RESULTS & VERDICT")
        print("=" * 70)
        
        if episodes_data and episodes_data.get('items'):
            print(f"✅ FOUND PODCAST DATA in /me/episodes:")
            print(f"   📊 {len(episodes_data['items'])} episodes with 'added_at' timestamps")
            print(f"   💡 This might be your listening history, not just saved episodes!")
            print(f"   🔍 Each episode has an 'added_at' date - this could be when you listened")
        else:
            print(f"❌ NO PODCAST LISTENING HISTORY FOUND")
            print(f"   📱 Spotify may not expose podcast listening history via API")
            print(f"   🎯 The API seems to separate:")
            print(f"      • Music listening history → recently-played")
            print(f"      • Podcast data → show subscriptions + available episodes")
            print(f"      • NO direct podcast listening history endpoint found")
        
        print(f"\n💡 RECOMMENDATIONS:")
        print(f"   1. The /me/episodes might be your listening history - investigate further")
        print(f"   2. Try playing a podcast now, then check /me/episodes in 5 minutes")
        print(f"   3. Spotify might intentionally limit podcast history for privacy")
        print(f"   4. Alternative: Track engagement by monitoring which episodes you save/like")
        
        # Save investigation results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = os.path.join(DATA_DIR, f"listening_history_investigation_{timestamp}.json")
        
        investigation_results = {
            'timestamp': timestamp,
            'investigation_type': 'podcast_listening_history',
            'episodes_data_found': episodes_data is not None,
            'episodes_count': len(episodes_data.get('items', [])) if episodes_data else 0,
            'conclusion': 'Podcast listening history may not be available via Spotify API'
        }
        
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(investigation_results, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Investigation results saved: {results_file}")
    
    def run(self):
        """Run the investigation"""
        self.comprehensive_listening_history_investigation()

def main():
    """Main entry point"""
    try:
        investigator = PodcastListeningHistoryInvestigator()
        investigator.run()
    except KeyboardInterrupt:
        print("\n👋 Investigation cancelled!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 