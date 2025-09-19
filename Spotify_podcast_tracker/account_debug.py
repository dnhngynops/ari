#!/usr/bin/env python3
"""
Account & Permissions Debug Tool
Comprehensive debugging to understand why we're not seeing podcast data
"""

import spotipy
from spotipy.oauth2 import SpotifyOAuth
import json
import os
from datetime import datetime
from config import (
    SPOTIFY_CLIENT_ID, 
    SPOTIFY_CLIENT_SECRET, 
    SPOTIFY_REDIRECT_URI,
    SPOTIFY_SCOPES,
    DATA_DIR,
    CACHE_DIR
)

class AccountDebugger:
    def __init__(self):
        """Initialize the Account Debugger"""
        self.sp = None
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
                cache_path=os.path.join(CACHE_DIR, '.cache'),
                show_dialog=True  # Force re-authentication to be sure
            )
            
            self.sp = spotipy.Spotify(auth_manager=auth_manager)
            self.auth_manager = auth_manager
            
            print(f"✅ Authentication successful!")
            return True
            
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
    
    def check_user_account(self):
        """Check detailed user account information"""
        try:
            print("\n" + "="*60)
            print("USER ACCOUNT ANALYSIS")
            print("="*60)
            
            user_info = self.sp.current_user()
            
            print(f"👤 Display Name: {user_info.get('display_name', 'NO NAME')}")
            print(f"📧 Email: {user_info.get('email', 'NO EMAIL')}")
            print(f"🆔 User ID: {user_info.get('id', 'NO ID')}")
            print(f"🌍 Country: {user_info.get('country', 'NO COUNTRY')}")
            print(f"💎 Product: {user_info.get('product', 'NO PRODUCT')}")
            print(f"👥 Followers: {user_info.get('followers', {}).get('total', 0)}")
            
            # Check if this matches what you expect
            print(f"\n❓ VERIFICATION:")
            print(f"   Is this the correct Spotify account you use for podcasts?")
            print(f"   Account: {user_info.get('display_name')} ({user_info.get('email', 'no email')})")
            
            return user_info
            
        except Exception as e:
            print(f"❌ Error getting user info: {e}")
            return None
    
    def check_permissions_and_scopes(self):
        """Check what permissions we actually have"""
        try:
            print(f"\n" + "="*60)
            print("PERMISSIONS & SCOPES ANALYSIS")
            print("="*60)
            
            # Check requested scopes
            print(f"🔐 Requested Scopes:")
            for scope in SPOTIFY_SCOPES:
                print(f"   • {scope}")
            
            # Try different API calls to test permissions
            permissions_test = {}
            
            # Test recently played
            try:
                recent = self.sp.current_user_recently_played(limit=1)
                permissions_test['recently_played'] = "✅ SUCCESS"
            except Exception as e:
                permissions_test['recently_played'] = f"❌ FAILED: {e}"
            
            # Test current playback
            try:
                current = self.sp.current_playback()
                permissions_test['current_playback'] = "✅ SUCCESS"
            except Exception as e:
                permissions_test['current_playback'] = f"❌ FAILED: {e}"
            
            # Test user's saved shows (podcasts)
            try:
                shows = self.sp.current_user_saved_shows(limit=1)
                permissions_test['saved_shows'] = f"✅ SUCCESS - {len(shows.get('items', []))} shows"
            except Exception as e:
                permissions_test['saved_shows'] = f"❌ FAILED: {e}"
            
            # Test user's playlists
            try:
                playlists = self.sp.current_user_playlists(limit=1)
                permissions_test['playlists'] = f"✅ SUCCESS - {len(playlists.get('items', []))} playlists"
            except Exception as e:
                permissions_test['playlists'] = f"❌ FAILED: {e}"
            
            print(f"\n🧪 API PERMISSIONS TEST:")
            for test, result in permissions_test.items():
                print(f"   {test}: {result}")
            
            return permissions_test
            
        except Exception as e:
            print(f"❌ Error checking permissions: {e}")
            return {}
    
    def check_saved_shows(self):
        """Check user's saved podcast shows"""
        try:
            print(f"\n" + "="*60)
            print("SAVED PODCAST SHOWS ANALYSIS")
            print("="*60)
            
            shows = self.sp.current_user_saved_shows(limit=20)
            
            if not shows or not shows.get('items'):
                print(f"❌ No saved podcast shows found!")
                print(f"   This might explain why we're not seeing podcasts in recent plays.")
                return []
            
            print(f"📺 Found {len(shows['items'])} saved shows:")
            
            saved_shows = []
            for i, item in enumerate(shows['items'], 1):
                show = item['show']
                saved_shows.append({
                    'name': show['name'],
                    'publisher': show['publisher'],
                    'total_episodes': show['total_episodes'],
                    'id': show['id']
                })
                
                print(f"\n{i}. 🎙️  {show['name']}")
                print(f"   👤 Publisher: {show['publisher']}")
                print(f"   📊 Episodes: {show['total_episodes']}")
                print(f"   📝 Description: {show['description'][:100]}...")
            
            return saved_shows
            
        except Exception as e:
            print(f"❌ Error getting saved shows: {e}")
            return []
    
    def check_recent_episodes_different_method(self):
        """Try alternative methods to get recent podcast episodes"""
        try:
            print(f"\n" + "="*60)
            print("ALTERNATIVE PODCAST DETECTION")
            print("="*60)
            
            # Method 1: Check if current playback is a podcast
            try:
                current = self.sp.current_playback()
                if current and current.get('item'):
                    item = current['item']
                    print(f"🎵 Currently Playing:")
                    print(f"   Name: {item.get('name', 'NO NAME')}")
                    print(f"   Type: {item.get('type', 'NO TYPE')}")
                    if item.get('type') == 'episode':
                        print(f"   🎙️  THIS IS A PODCAST EPISODE!")
                        print(f"   Show: {item.get('show', {}).get('name', 'NO SHOW')}")
                else:
                    print(f"ℹ️  Nothing currently playing")
            except Exception as e:
                print(f"❌ Current playback check failed: {e}")
            
            # Method 2: Try getting recent with different parameters
            try:
                print(f"\n🔍 Trying recent tracks with different parameters...")
                recent_alt = self.sp.current_user_recently_played(limit=50, after=None, before=None)
                
                podcast_count = 0
                music_count = 0
                
                for item in recent_alt['items']:
                    track = item['track']
                    if track.get('type') == 'episode':
                        podcast_count += 1
                    else:
                        music_count += 1
                
                print(f"   📊 Results: {podcast_count} podcasts, {music_count} music tracks")
                
                if podcast_count > 0:
                    print(f"   🎉 FOUND PODCASTS WITH ALTERNATIVE METHOD!")
                
            except Exception as e:
                print(f"❌ Alternative recent tracks failed: {e}")
            
        except Exception as e:
            print(f"❌ Error in alternative methods: {e}")
    
    def comprehensive_debug(self):
        """Run comprehensive debugging"""
        print("🔍 COMPREHENSIVE ACCOUNT & PODCAST DEBUG")
        print("=" * 70)
        
        # Step 1: Check user account
        user_info = self.check_user_account()
        
        # Step 2: Check permissions
        permissions = self.check_permissions_and_scopes()
        
        # Step 3: Check saved shows
        saved_shows = self.check_saved_shows()
        
        # Step 4: Try alternative methods
        self.check_recent_episodes_different_method()
        
        # Step 5: Summary and recommendations
        print(f"\n" + "="*70)
        print("DIAGNOSIS & RECOMMENDATIONS")
        print("="*70)
        
        if user_info:
            print(f"✅ Account authenticated: {user_info.get('display_name')}")
        else:
            print(f"❌ Account authentication issues")
        
        if not saved_shows:
            print(f"\n🎯 KEY FINDING: No saved podcast shows found!")
            print(f"   This could explain why we're not seeing podcasts.")
            print(f"   Possible reasons:")
            print(f"   • You're using a different Spotify account for podcasts")
            print(f"   • You don't 'follow' shows, just play them occasionally")
            print(f"   • Podcasts are played on a different device/app")
        else:
            print(f"\n✅ Found {len(saved_shows)} saved shows - account looks correct for podcasts")
        
        print(f"\n💡 NEXT STEPS:")
        print(f"   1. Verify this is the correct Spotify account")
        print(f"   2. Try playing a podcast episode right now")
        print(f"   3. Immediately run: python3 debug_raw_data.py")
        print(f"   4. Check if the episode appears in recent tracks")
        
        # Save debug data
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        debug_file = os.path.join(DATA_DIR, f"account_debug_{timestamp}.json")
        
        debug_data = {
            'timestamp': timestamp,
            'user_info': user_info,
            'permissions_test': permissions,
            'saved_shows': saved_shows,
            'analysis': 'Account debug complete'
        }
        
        with open(debug_file, 'w', encoding='utf-8') as f:
            json.dump(debug_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Debug data saved to: {debug_file}")
    
    def run(self):
        """Run the account debug"""
        if not self.sp:
            return
        
        self.comprehensive_debug()

def main():
    """Main entry point"""
    try:
        debugger = AccountDebugger()
        debugger.run()
    except KeyboardInterrupt:
        print("\n👋 Debug cancelled!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 