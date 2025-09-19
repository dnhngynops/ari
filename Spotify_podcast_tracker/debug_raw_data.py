#!/usr/bin/env python3
"""
Raw Data Debug Tool - Investigate Podcast Detection Issues
Shows complete raw data from Spotify API to understand why podcasts aren't being detected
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

class RawDataDebugger:
    def __init__(self):
        """Initialize the Raw Data Debugger"""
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
                cache_path=os.path.join(CACHE_DIR, '.cache')
            )
            
            self.sp = spotipy.Spotify(auth_manager=auth_manager)
            user_info = self.sp.current_user()
            
            print(f"✅ Successfully authenticated as: {user_info['display_name']}")
            return True
            
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
    
    def analyze_track_structure(self, track, item_number):
        """Analyze the structure of a single track item"""
        print(f"\n{'='*60}")
        print(f"ITEM #{item_number}")
        print(f"{'='*60}")
        
        # Basic info
        print(f"🎵 Name: {track.get('name', 'NO NAME')}")
        print(f"🔍 Type: {track.get('type', 'NO TYPE')}")
        print(f"📊 Duration: {track.get('duration_ms', 0)} ms")
        
        # Check all possible type indicators
        possible_types = ['type', 'track_type', 'content_type', 'item_type']
        print(f"\n🔍 TYPE ANALYSIS:")
        for type_field in possible_types:
            value = track.get(type_field, 'NOT FOUND')
            print(f"   {type_field}: {value}")
        
        # Check for show/episode indicators
        show_indicators = ['show', 'podcast', 'episode', 'series']
        print(f"\n📺 SHOW/PODCAST INDICATORS:")
        for indicator in show_indicators:
            if indicator in track:
                print(f"   ✅ Has '{indicator}' field")
                if isinstance(track[indicator], dict):
                    show_data = track[indicator]
                    print(f"      Name: {show_data.get('name', 'NO NAME')}")
                    print(f"      Type: {show_data.get('type', 'NO TYPE')}")
                    print(f"      Publisher: {show_data.get('publisher', 'NO PUBLISHER')}")
                else:
                    print(f"      Value: {track[indicator]}")
            else:
                print(f"   ❌ No '{indicator}' field")
        
        # Check for artist vs show
        print(f"\n👤 ARTIST/CREATOR INFO:")
        if 'artists' in track:
            print(f"   ✅ Has 'artists' field:")
            for i, artist in enumerate(track['artists']):
                print(f"      Artist {i+1}: {artist.get('name', 'NO NAME')}")
        else:
            print(f"   ❌ No 'artists' field")
        
        # Check album vs show
        print(f"\n💿 ALBUM/SHOW INFO:")
        if 'album' in track:
            album = track['album']
            print(f"   ✅ Has 'album' field:")
            print(f"      Name: {album.get('name', 'NO NAME')}")
            print(f"      Type: {album.get('album_type', 'NO TYPE')}")
        else:
            print(f"   ❌ No 'album' field")
        
        # Look for description (common in podcasts)
        print(f"\n📝 DESCRIPTION/CONTENT:")
        description_fields = ['description', 'html_description', 'content']
        for desc_field in description_fields:
            if desc_field in track:
                desc = track[desc_field]
                preview = desc[:100] + "..." if len(desc) > 100 else desc
                print(f"   ✅ {desc_field}: {preview}")
            else:
                print(f"   ❌ No '{desc_field}' field")
        
        # Check external URLs for clues
        print(f"\n🔗 EXTERNAL INFO:")
        if 'external_urls' in track:
            urls = track['external_urls']
            for platform, url in urls.items():
                print(f"   {platform}: {url}")
                # Check if URL contains podcast indicators
                podcast_indicators = ['episode', 'show', 'podcast']
                for indicator in podcast_indicators:
                    if indicator in url.lower():
                        print(f"      🎙️  URL contains '{indicator}' - likely podcast!")
        
        # Print full raw data for manual inspection
        print(f"\n📄 FULL RAW DATA:")
        print("-" * 40)
        print(json.dumps(track, indent=2, ensure_ascii=False))
    
    def comprehensive_debug(self, limit=10):
        """Run comprehensive debug analysis"""
        try:
            print("🔍 COMPREHENSIVE PODCAST DETECTION DEBUG")
            print("=" * 70)
            
            print(f"\n📊 Fetching last {limit} played items for detailed analysis...")
            results = self.sp.current_user_recently_played(limit=limit)
            
            print(f"✅ Retrieved {len(results['items'])} items")
            
            # Counters for analysis
            type_counts = {}
            potential_podcasts = []
            
            for i, item in enumerate(results['items'], 1):
                track = item['track']
                played_at = item['played_at']
                
                # Count types
                track_type = track.get('type', 'unknown')
                type_counts[track_type] = type_counts.get(track_type, 0) + 1
                
                # Look for podcast indicators
                is_potential_podcast = False
                
                # Check various podcast indicators
                if track.get('type') == 'episode':
                    is_potential_podcast = True
                elif 'show' in track:
                    is_potential_podcast = True
                elif 'description' in track and len(track.get('description', '')) > 100:
                    is_potential_podcast = True
                elif 'external_urls' in track:
                    urls = str(track['external_urls']).lower()
                    if any(indicator in urls for indicator in ['episode', 'show', 'podcast']):
                        is_potential_podcast = True
                
                if is_potential_podcast:
                    potential_podcasts.append({
                        'item_number': i,
                        'name': track.get('name'),
                        'played_at': played_at,
                        'track': track
                    })
                
                # Detailed analysis for first few items
                if i <= 5:
                    self.analyze_track_structure(track, i)
            
            # Summary
            print(f"\n" + "="*70)
            print(f"ANALYSIS SUMMARY")
            print(f"="*70)
            
            print(f"\n📊 Type Distribution:")
            for track_type, count in type_counts.items():
                print(f"   {track_type}: {count} items")
            
            print(f"\n🎙️  Potential Podcasts Found: {len(potential_podcasts)}")
            if potential_podcasts:
                print(f"   These items might be podcasts:")
                for podcast in potential_podcasts:
                    print(f"   #{podcast['item_number']}: {podcast['name']}")
            else:
                print(f"   No obvious podcast indicators found in recent tracks")
            
            # Save raw data for manual inspection
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            debug_file = os.path.join(DATA_DIR, f"debug_raw_data_{timestamp}.json")
            
            with open(debug_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'debug_timestamp': timestamp,
                    'total_items': len(results['items']),
                    'type_counts': type_counts,
                    'potential_podcasts': len(potential_podcasts),
                    'raw_data': results
                }, f, indent=2, ensure_ascii=False)
            
            print(f"\n💾 Raw data saved to: {debug_file}")
            print(f"   You can manually inspect this file for more details")
            
            return results
            
        except Exception as e:
            print(f"❌ Error during debug: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def run(self):
        """Run the debug analysis"""
        if not self.sp:
            return
        
        print(f"🐛 Starting raw data debug for podcast detection...")
        results = self.comprehensive_debug(limit=15)  # Check more items
        
        print(f"\n💡 Next Steps:")
        print(f"   1. Check the raw data file for manual inspection")
        print(f"   2. Look for patterns in items that should be podcasts")
        print(f"   3. We may need to adjust our detection logic")
        print(f"   4. If you see items that should be podcasts, let me know!")

def main():
    """Main entry point"""
    try:
        debugger = RawDataDebugger()
        debugger.run()
    except KeyboardInterrupt:
        print("\n👋 Debug cancelled!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 