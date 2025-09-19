#!/usr/bin/env python3
"""
Test Enhanced Time-Series Scrape
Run a test scrape with the new framework
"""

import os
import sys
from datetime import datetime

# Add project paths
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, "src"))

from phase1.scrapers.enhanced_playlist_framework import EnhancedTimeSeriesManager, PlaylistConfig, PlaylistType

def run_test_scrape():
    """Run a test scrape with change detection"""
    
    print("🧪 TESTING ENHANCED TIME-SERIES FRAMEWORK")
    print("=" * 60)
    
    # Initialize the enhanced manager
    manager = EnhancedTimeSeriesManager()
    
    # Set up enhanced tables
    print("📊 Setting up enhanced database tables...")
    success = manager.add_playlist_metadata_table()
    if not success:
        print("❌ Failed to set up tables")
        return
    
    # Define test playlists with different characteristics (using real URLs from curated list)
    test_playlists = [
        {
            'url': 'https://open.spotify.com/playlist/6jbQmcdJpor6H1VnuDPsvN',
            'expected_type': 'Chart-based (Today\'s Top Hits)',
        },
        {
            'url': 'https://open.spotify.com/playlist/5qq8EzDcTjomKYvcxyY2bI', 
            'expected_type': 'Editorial (New Music Friday)',
        },
        {
            'url': 'https://open.spotify.com/playlist/1vKyneFOmvbWiB229jiPd0',
            'expected_type': 'Genre-focused (Rap Caviar)',
        }
    ]
    
    # Register playlists
    print(f"\n🏷️ Registering {len(test_playlists)} playlists...")
    playlist_urls = []
    
    for i, playlist in enumerate(test_playlists, 1):
        print(f"   {i}. {playlist['expected_type']}")
        success = manager.register_playlist(playlist['url'])
        if success:
            playlist_urls.append(playlist['url'])
        else:
            print(f"      ❌ Failed to register")
    
    if not playlist_urls:
        print("❌ No playlists registered successfully")
        return
    
    # Run enhanced scrape
    session_name = f"Enhanced_Test_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    print(f"\n🚀 Running enhanced scrape: {session_name}")
    print("   This will:")
    print("   ✓ Scrape playlist data (time-series)")
    print("   ✓ Detect changes from previous scrapes")
    print("   ✓ Categorize playlists automatically")
    print("   ✓ Flag anomalies")
    
    results = manager.scrape_with_analysis(playlist_urls, session_name)
    
    # Display results
    print(f"\n📊 SCRAPE RESULTS")
    print("=" * 30)
    print(f"Session: {results.get('session_name', 'Unknown')}")
    print(f"Playlists processed: {results.get('playlists_processed', 0)}")
    print(f"Songs added: {results.get('songs_added', 0)}")
    print(f"Songs existing: {results.get('songs_existing', 0)}")
    print(f"Snapshots created: {results.get('snapshots_created', 0)}")
    
    # Display change analysis if available
    if 'change_analysis' in results:
        print(f"\n🔍 CHANGE ANALYSIS")
        print("=" * 30)
        if results['change_analysis']:
            for analysis in results['change_analysis']:
                status = "⚠️ ANOMALY" if analysis['is_anomaly'] else "✅ NORMAL"
                print(f"{status} Playlist {analysis['playlist_id']}: {analysis['summary']} ({analysis['change_percentage']:.1%})")
        else:
            print("No change analysis available (possibly first scrape for these playlists)")
    
    # Show analytics
    print(f"\n📈 ANALYTICS (Last 30 days)")
    print("=" * 30)
    analytics = manager.get_playlist_analytics(30)
    
    if analytics.get('playlist_analytics'):
        for playlist in analytics['playlist_analytics']:
            print(f"📋 {playlist['name']}")
            print(f"   Type: {playlist['type']}")
            print(f"   Changes: {playlist['total_changes']}")
            print(f"   Avg change rate: {playlist['avg_change_rate']:.1%}")
            print(f"   Anomalies: {playlist['anomalies']}")
            print()
    else:
        print("No analytics data available yet")
    
    print(f"\n✅ Enhanced scrape completed!")
    print(f"💡 Run another scrape later to see change detection in action")

def show_current_status():
    """Show current database status"""
    
    manager = EnhancedTimeSeriesManager()
    conn = manager.create_connection()
    
    if not conn:
        print("❌ Could not connect to database")
        return
    
    try:
        cursor = conn.cursor()
        
        print("🔍 CURRENT DATABASE STATUS")
        print("=" * 40)
        
        # Check if enhanced tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name IN ('playlist_metadata', 'change_detection_log')")
        enhanced_tables = [row[0] for row in cursor.fetchall()]
        
        if len(enhanced_tables) == 2:
            print("✅ Enhanced tables present")
            
            # Show registered playlists
            cursor.execute("""
                SELECT p.name, pm.playlist_type, pm.total_scrapes, pm.last_analyzed
                FROM playlists p
                JOIN playlist_metadata pm ON p.id = pm.playlist_id
                ORDER BY pm.total_scrapes DESC
            """)
            
            registered = cursor.fetchall()
            if registered:
                print(f"\n📋 Registered playlists ({len(registered)}):")
                for playlist in registered:
                    print(f"   • {playlist[0]} ({playlist[1]}) - {playlist[2]} scrapes")
            else:
                print("\n📋 No registered playlists yet")
                
            # Show recent changes
            cursor.execute("""
                SELECT p.name, cdl.change_summary, cdl.change_percentage, cdl.is_anomaly, cdl.detected_at
                FROM change_detection_log cdl
                JOIN playlists p ON cdl.playlist_id = p.id
                ORDER BY cdl.detected_at DESC
                LIMIT 5
            """)
            
            recent_changes = cursor.fetchall()
            if recent_changes:
                print(f"\n🔄 Recent changes:")
                for change in recent_changes:
                    status = "⚠️" if change[3] else "✅"
                    print(f"   {status} {change[0]}: {change[1]} ({change[2]:.1%}) - {change[4]}")
            else:
                print("\n🔄 No change history yet")
                
        else:
            print("❌ Enhanced tables not found")
            print("💡 Run the test script to set up enhanced framework")
    
    except Exception as e:
        print(f"❌ Error checking status: {e}")
    
    finally:
        conn.close()

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Enhanced Time-Series Framework Test')
    parser.add_argument('--test', action='store_true', help='Run test scrape')
    parser.add_argument('--status', action='store_true', help='Show current status')
    
    args = parser.parse_args()
    
    if args.test:
        run_test_scrape()
    elif args.status:
        show_current_status()
    else:
        print("🎵 Enhanced Time-Series Framework")
        print("Use --test to run a test scrape")
        print("Use --status to check current status")

if __name__ == "__main__":
    main()
    