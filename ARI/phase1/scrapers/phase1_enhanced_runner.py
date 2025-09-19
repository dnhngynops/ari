#!/usr/bin/env python3
"""
Phase 1 Enhanced Runner
Comprehensive playlist scraping with the new time-series framework
"""

import os
import sys
from datetime import datetime
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

from phase1.scrapers.enhanced_playlist_framework import EnhancedTimeSeriesManager, PlaylistCategorizer
from phase1.scrapers.normalize_artist_data import ArtistDataNormalizer

def load_curated_playlists(file_path: str = "data/curated_playlists.txt") -> list:
    """Load playlist URLs from your curated file"""
    playlist_urls = []
    
    if not os.path.exists(file_path):
        print(f"❌ Curated playlists file not found: {file_path}")
        return []
    
    print(f"📄 Loading playlists from: {file_path}")
    
    with open(file_path, 'r') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue
            
            # Extract URL (before any # comment)
            url = line.split('#')[0].strip()
            
            # Validate URL
            if url.startswith('https://open.spotify.com/playlist/'):
                playlist_urls.append(url)
                print(f"   ✓ Line {line_num}: {url}")
            else:
                print(f"   ❌ Line {line_num}: Invalid URL format")
    
    print(f"📊 Found {len(playlist_urls)} valid playlist URLs")
    return playlist_urls

def run_phase1_enhanced(session_name: str = None, playlist_file: str = None):
    """Run Phase 1 with enhanced time-series framework"""
    
    print("🚀 PHASE 1 - ENHANCED PLAYLIST SCRAPING")
    print("=" * 60)
    
    # Generate session name if not provided
    if not session_name:
        session_name = f"Phase1_Enhanced_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    print(f"📅 Session: {session_name}")
    print(f"🕒 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Initialize enhanced manager
    print("\n🔧 Initializing enhanced framework...")
    manager = EnhancedTimeSeriesManager()
    
    # Set up enhanced tables (safe to run multiple times)
    success = manager.add_playlist_metadata_table()
    if not success:
        print("❌ Failed to set up enhanced database tables")
        return False
    
    # Load playlist URLs
    if playlist_file:
        playlist_urls = load_curated_playlists(playlist_file)
    else:
        # Try default locations
        default_files = [
            "data/curated_playlists.txt",
            "curated_playlists.txt",
            "ARI/data/curated_playlists.txt"
        ]
        
        playlist_urls = []
        for file_path in default_files:
            if os.path.exists(file_path):
                playlist_urls = load_curated_playlists(file_path)
                break
        
        if not playlist_urls:
            print("❌ No playlist file found. Tried:")
            for file_path in default_files:
                print(f"   • {file_path}")
            return False
    
    if not playlist_urls:
        print("❌ No valid playlist URLs found")
        return False
    
    # Register playlists (auto-categorization)
    print(f"\n🏷️ Registering {len(playlist_urls)} playlists...")
    registered_count = 0
    
    for i, url in enumerate(playlist_urls, 1):
        print(f"   {i:2d}. Processing: {url}")
        
        try:
            success = manager.register_playlist(url)
            if success:
                registered_count += 1
                print(f"       ✅ Registered successfully")
            else:
                print(f"       ❌ Registration failed")
        except Exception as e:
            print(f"       ❌ Error: {e}")
    
    print(f"\n📊 Registration Summary:")
    print(f"   • Total URLs: {len(playlist_urls)}")
    print(f"   • Registered: {registered_count}")
    print(f"   • Failed: {len(playlist_urls) - registered_count}")
    
    if registered_count == 0:
        print("❌ No playlists registered successfully")
        return False
    
    # Run enhanced scrape with change detection
    print(f"\n🚀 Starting enhanced scrape...")
    print("   This will:")
    print("   ✓ Collect playlist metadata and song data")
    print("   ✓ Create time-series snapshots")
    print("   ✓ Detect changes from previous scrapes")
    print("   ✓ Categorize playlists automatically")
    print("   ✓ Log anomalies and patterns")
    
    try:
        results = manager.scrape_with_analysis(playlist_urls, session_name)
        
        # Automatically normalize artist data after scraping
        if results.get('songs_added', 0) > 0:
            print(f"\n🔄 Normalizing artist data...")
            try:
                normalizer = ArtistDataNormalizer()
                normalizer.run_complete_normalization()
                print("✅ Artist normalization completed")
                results['artist_normalization'] = 'completed'
            except Exception as e:
                print(f"⚠️ Artist normalization failed: {e}")
                results['artist_normalization'] = f'failed: {e}'
        else:
            results['artist_normalization'] = 'skipped (no new songs)'
        
        # Display comprehensive results
        print(f"\n📊 SCRAPE RESULTS")
        print("=" * 40)
        print(f"Session Name: {results.get('session_name', 'Unknown')}")
        print(f"Session ID: {results.get('session_id', 'Unknown')}")
        print(f"Playlists Processed: {results.get('playlists_processed', 0)}")
        print(f"New Songs Added: {results.get('songs_added', 0)}")
        print(f"Existing Songs: {results.get('songs_existing', 0)}")
        print(f"Snapshots Created: {results.get('snapshots_created', 0)}")
        
        if results.get('errors'):
            print(f"\n⚠️ Errors ({len(results['errors'])}):")
            for error in results['errors']:
                print(f"   • {error}")
        
        # Show change analysis
        if 'change_analysis' in results and results['change_analysis']:
            print(f"\n🔍 CHANGE ANALYSIS")
            print("=" * 40)
            
            total_changes = len(results['change_analysis'])
            anomalies = sum(1 for analysis in results['change_analysis'] if analysis['is_anomaly'])
            
            print(f"Playlists Analyzed: {total_changes}")
            print(f"Anomalies Detected: {anomalies}")
            
            if anomalies > 0:
                print(f"\n⚠️ ANOMALIES:")
                for analysis in results['change_analysis']:
                    if analysis['is_anomaly']:
                        print(f"   • Playlist {analysis['playlist_id']}: {analysis['summary']} ({analysis['change_percentage']:.1%})")
            
            print(f"\n✅ NORMAL CHANGES:")
            for analysis in results['change_analysis']:
                if not analysis['is_anomaly']:
                    print(f"   • Playlist {analysis['playlist_id']}: {analysis['summary']} ({analysis['change_percentage']:.1%})")
        
        else:
            print(f"\n🔍 CHANGE ANALYSIS")
            print("=" * 40)
            print("No change analysis available")
            print("(This is normal for the first scrape of new playlists)")
        
        # Show analytics
        print(f"\n📈 PLAYLIST ANALYTICS")
        print("=" * 40)
        analytics = manager.get_playlist_analytics(30)
        
        if analytics.get('playlist_analytics'):
            print(f"Analytics Period: {analytics['period_days']} days")
            print(f"Total Playlists: {analytics['summary']['total_playlists']}")
            print(f"Total Anomalies: {analytics['summary']['total_anomalies']}")
            print(f"Avg Change Rate: {analytics['summary']['avg_change_rate']:.1%}")
            
            print(f"\nPlaylist Details:")
            for playlist in analytics['playlist_analytics']:
                print(f"   📋 {playlist['name']}")
                print(f"       Type: {playlist['type']}")
                print(f"       Changes: {playlist['total_changes']}")
                print(f"       Avg Rate: {playlist['avg_change_rate']:.1%}")
                print(f"       Anomalies: {playlist['anomalies']}")
        else:
            print("No analytics data available yet")
        
        print(f"\n✅ Phase 1 Enhanced Scrape Completed!")
        print(f"🕒 Finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Enhanced scrape failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def show_database_status():
    """Show current database status"""
    manager = EnhancedTimeSeriesManager()
    conn = manager.create_connection()
    
    if not conn:
        print("❌ Could not connect to database")
        return
    
    try:
        cursor = conn.cursor()
        
        print("📊 DATABASE STATUS")
        print("=" * 30)
        
        # Basic counts
        cursor.execute("SELECT COUNT(*) FROM songs")
        songs = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM playlists")
        playlists = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM scrape_sessions")
        sessions = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM playlist_snapshots")
        snapshots = cursor.fetchone()[0]
        
        print(f"Songs: {songs:,}")
        print(f"Playlists: {playlists}")
        print(f"Scrape Sessions: {sessions}")
        print(f"Snapshots: {snapshots}")
        
        # Recent sessions
        if sessions > 0:
            print(f"\n📅 Recent Sessions:")
            cursor.execute("""
                SELECT session_name, scrape_date, total_playlists, total_songs
                FROM scrape_sessions 
                ORDER BY scrape_timestamp DESC 
                LIMIT 5
            """)
            for session in cursor.fetchall():
                print(f"   • {session[0]} ({session[1]}) - {session[2]} playlists, {session[3]} songs")
        
        # Registered playlists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='playlist_metadata'")
        if cursor.fetchone():
            cursor.execute("""
                SELECT p.name, pm.playlist_type, pm.total_scrapes
                FROM playlists p
                JOIN playlist_metadata pm ON p.id = pm.playlist_id
                ORDER BY pm.total_scrapes DESC
            """)
            registered = cursor.fetchall()
            
            if registered:
                print(f"\n📋 Registered Playlists ({len(registered)}):")
                for playlist in registered:
                    print(f"   • {playlist[0]} ({playlist[1]}) - {playlist[2]} scrapes")
            else:
                print(f"\n📋 No registered playlists")
        
    except Exception as e:
        print(f"❌ Error checking status: {e}")
    
    finally:
        conn.close()

def main():
    """Main function with command line interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Phase 1 Enhanced Runner')
    parser.add_argument('--session-name', help='Custom session name')
    parser.add_argument('--playlist-file', help='Path to playlist file')
    parser.add_argument('--status', action='store_true', help='Show database status')
    
    args = parser.parse_args()
    
    if args.status:
        show_database_status()
    else:
        success = run_phase1_enhanced(args.session_name, args.playlist_file)
        if success:
            print(f"\n🎯 NEXT STEPS:")
            print("1. ✅ Baseline data collected!")
            print("2. 📝 Update your playlist URLs to current week")
            print("3. 🔄 Run Phase 1 again to see change detection")
            print("4. 📊 Analyze the changes between weeks")
        else:
            print(f"\n❌ Phase 1 failed. Check the errors above.")

if __name__ == "__main__":
    main()