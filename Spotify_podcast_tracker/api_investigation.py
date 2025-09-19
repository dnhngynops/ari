#!/usr/bin/env python3
"""
Comprehensive Spotify API Investigation Tool
Test all possible endpoints, scopes, and parameters for podcast data
"""

import spotipy
from spotipy.oauth2 import SpotifyOAuth
import json
import os
import requests
from datetime import datetime
from config import (
    SPOTIFY_CLIENT_ID, 
    SPOTIFY_CLIENT_SECRET, 
    SPOTIFY_REDIRECT_URI,
    DATA_DIR,
    CACHE_DIR
)

class SpotifyAPIInvestigator:
    def __init__(self):
        """Initialize the API Investigator"""
        self.sp = None
        self.token_info = None
        
    def test_different_scopes(self):
        """Test with expanded scopes including all possible podcast-related ones"""
        
        # All possible scopes that might affect podcast data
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
        
        print("🔐 TESTING EXPANDED SCOPES FOR PODCAST ACCESS")
        print("=" * 60)
        
        try:
            auth_manager = SpotifyOAuth(
                client_id=SPOTIFY_CLIENT_ID,
                client_secret=SPOTIFY_CLIENT_SECRET,
                redirect_uri=SPOTIFY_REDIRECT_URI,
                scope=' '.join(all_scopes),
                cache_path=os.path.join(CACHE_DIR, '.cache_expanded'),
                show_dialog=True  # Force re-auth with new scopes
            )
            
            self.sp = spotipy.Spotify(auth_manager=auth_manager)
            self.token_info = auth_manager.get_access_token()
            
            print("✅ Successfully authenticated with expanded scopes")
            return True
            
        except Exception as e:
            print(f"❌ Failed to authenticate with expanded scopes: {e}")
            return False
    
    def test_recently_played_variations(self):
        """Test recently played with different parameters"""
        print("\n📊 TESTING RECENTLY PLAYED VARIATIONS")
        print("=" * 60)
        
        test_cases = [
            {"limit": 50, "after": None, "before": None},
            {"limit": 50},
            {"limit": 20},
            {"limit": 10}
        ]
        
        for i, params in enumerate(test_cases, 1):
            try:
                print(f"\nTest {i}: {params}")
                
                if 'after' in params and 'before' in params:
                    recent = self.sp.current_user_recently_played(**params)
                else:
                    recent = self.sp.current_user_recently_played(limit=params['limit'])
                
                total_items = len(recent['items'])
                podcast_count = sum(1 for item in recent['items'] if item['track'].get('type') == 'episode')
                music_count = total_items - podcast_count
                
                print(f"   📊 Results: {total_items} items ({podcast_count} podcasts, {music_count} music)")
                
                if podcast_count > 0:
                    print(f"   🎉 FOUND PODCASTS!")
                    for item in recent['items']:
                        if item['track'].get('type') == 'episode':
                            track = item['track']
                            print(f"      🎙️ {track.get('name')} - {track.get('show', {}).get('name', 'NO SHOW')}")
                
            except Exception as e:
                print(f"   ❌ Failed: {e}")
    
    def test_direct_api_calls(self):
        """Test direct API calls with raw requests"""
        print("\n🔧 TESTING DIRECT API CALLS")
        print("=" * 60)
        
        if not self.token_info:
            print("❌ No token available for direct calls")
            return
        
        access_token = self.token_info['access_token']
        headers = {'Authorization': f'Bearer {access_token}'}
        
        # Test different endpoints
        endpoints_to_test = [
            ("Recently Played", "https://api.spotify.com/v1/me/player/recently-played?limit=50"),
            ("Currently Playing", "https://api.spotify.com/v1/me/player/currently-playing"), 
            ("Playback State", "https://api.spotify.com/v1/me/player"),
            ("Saved Shows", "https://api.spotify.com/v1/me/shows?limit=20"),
            ("Episodes", "https://api.spotify.com/v1/me/episodes?limit=20")
        ]
        
        for name, url in endpoints_to_test:
            try:
                print(f"\n🔍 Testing {name}: {url}")
                response = requests.get(url, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"   ✅ Success - {len(str(data))} chars of data")
                    
                    # Look for podcast indicators
                    data_str = json.dumps(data).lower()
                    podcast_indicators = ['episode', 'show', 'podcast']
                    found_indicators = [ind for ind in podcast_indicators if ind in data_str]
                    
                    if found_indicators:
                        print(f"   🎙️ Podcast indicators found: {found_indicators}")
                    
                    if 'items' in data:
                        items = data['items']
                        episode_count = 0
                        for item in items:
                            if isinstance(item, dict):
                                # Check different possible structures
                                if item.get('type') == 'episode':
                                    episode_count += 1
                                elif 'track' in item and item['track'].get('type') == 'episode':
                                    episode_count += 1
                                elif 'episode' in item:
                                    episode_count += 1
                        
                        if episode_count > 0:
                            print(f"   🎉 FOUND {episode_count} EPISODES IN {name}!")
                        
                else:
                    print(f"   ❌ Failed - Status {response.status_code}: {response.text[:200]}")
                    
            except Exception as e:
                print(f"   ❌ Error: {e}")
    
    def test_show_specific_endpoints(self):
        """Test show-specific endpoints for the user's saved shows"""
        print("\n📺 TESTING SHOW-SPECIFIC ENDPOINTS")
        print("=" * 60)
        
        try:
            # Get saved shows first
            shows = self.sp.current_user_saved_shows(limit=5)
            
            if not shows or not shows.get('items'):
                print("❌ No saved shows found")
                return
            
            print(f"✅ Found {len(shows['items'])} saved shows")
            
            for i, show_item in enumerate(shows['items'][:3], 1):  # Test first 3 shows
                show = show_item['show']
                show_id = show['id']
                show_name = show['name']
                
                print(f"\n🎙️ Testing Show {i}: {show_name}")
                
                try:
                    # Get episodes for this show
                    episodes = self.sp.show_episodes(show_id, limit=10)
                    
                    if episodes and episodes.get('items'):
                        print(f"   ✅ Found {len(episodes['items'])} episodes")
                        
                        # Check recent episodes
                        for ep in episodes['items'][:3]:
                            ep_name = ep.get('name', 'NO NAME')
                            ep_date = ep.get('release_date', 'NO DATE')
                            print(f"      📅 {ep_date}: {ep_name}")
                    else:
                        print(f"   ❌ No episodes found")
                        
                except Exception as e:
                    print(f"   ❌ Error getting episodes: {e}")
                    
        except Exception as e:
            print(f"❌ Error testing show endpoints: {e}")
    
    def test_market_and_region(self):
        """Test if market/region affects podcast availability"""
        print("\n🌍 TESTING MARKET/REGION SETTINGS")
        print("=" * 60)
        
        try:
            user_info = self.sp.current_user()
            print(f"👤 User Country: {user_info.get('country', 'NOT SET')}")
            
            # Test with different market parameters
            markets_to_test = [None, 'US', 'from_token']
            
            for market in markets_to_test:
                try:
                    print(f"\n🔍 Testing market: {market}")
                    
                    if market:
                        recent = self.sp.current_user_recently_played(limit=20, market=market)
                    else:
                        recent = self.sp.current_user_recently_played(limit=20)
                    
                    podcast_count = sum(1 for item in recent['items'] if item['track'].get('type') == 'episode')
                    print(f"   📊 Found {podcast_count} podcasts with market={market}")
                    
                except Exception as e:
                    print(f"   ❌ Market {market} failed: {e}")
                    
        except Exception as e:
            print(f"❌ Error testing markets: {e}")
    
    def comprehensive_investigation(self):
        """Run comprehensive API investigation"""
        print("🔍 COMPREHENSIVE SPOTIFY API INVESTIGATION")
        print("=" * 70)
        print("Investigating why podcast episodes aren't appearing in API responses")
        print("=" * 70)
        
        # Step 1: Test with expanded scopes
        if not self.test_different_scopes():
            print("\n❌ Cannot proceed without authentication")
            return
        
        # Step 2: Test recently played variations
        self.test_recently_played_variations()
        
        # Step 3: Test direct API calls
        self.test_direct_api_calls()
        
        # Step 4: Test show-specific endpoints
        self.test_show_specific_endpoints()
        
        # Step 5: Test market/region
        self.test_market_and_region()
        
        # Step 6: Summary and recommendations
        print("\n" + "=" * 70)
        print("INVESTIGATION SUMMARY & RECOMMENDATIONS")
        print("=" * 70)
        
        print(f"\n💡 POSSIBLE CAUSES & SOLUTIONS:")
        print(f"   1. 📱 Mobile vs Desktop: Podcasts played on mobile might not sync to API")
        print(f"   2. ⏰ Timing: API might have delay for podcast episodes vs music")
        print(f"   3. 🔐 Scopes: Might need additional permissions for podcast data")
        print(f"   4. 🌍 Region: Podcast availability might be region-specific")
        print(f"   5. 📊 Endpoints: Different API endpoints might be needed for podcasts")
        
        print(f"\n🧪 NEXT TESTS TO TRY:")
        print(f"   • Play podcast on DESKTOP Spotify instead of mobile")
        print(f"   • Wait 5-10 minutes after playing, then check API")
        print(f"   • Try different podcast shows")
        print(f"   • Check if Spotify changed their podcast API recently")
        
        # Save investigation data
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        debug_file = os.path.join(DATA_DIR, f"api_investigation_{timestamp}.json")
        
        investigation_data = {
            'timestamp': timestamp,
            'investigation': 'Comprehensive API testing for podcast data',
            'user_note': 'User confirms podcasts played on mobile but not appearing in API'
        }
        
        with open(debug_file, 'w', encoding='utf-8') as f:
            json.dump(investigation_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Investigation data saved to: {debug_file}")
    
    def run(self):
        """Run the investigation"""
        self.comprehensive_investigation()

def main():
    """Main entry point"""
    try:
        investigator = SpotifyAPIInvestigator()
        investigator.run()
    except KeyboardInterrupt:
        print("\n👋 Investigation cancelled!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 