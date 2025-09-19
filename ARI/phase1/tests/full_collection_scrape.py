#!/usr/bin/env python3
"""
Full Collection Enhanced Scrape
Run enhanced time-series scrape with complete playlist collection
"""

import os
import sys
from datetime import datetime

# Add project paths
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, "src"))

from phase1.scrapers.enhanced_playlist_framework import EnhancedTimeSeriesManager

def extract_playlist_urls():
    """Extract all active URLs from curated_playlists.txt"""
    urls = []
    
    with open('data/curated_playlists.txt', 'r') as f:
        lines = f.readlines()
    
    for line in lines:
        line = line.strip()
        if line.startswith('https://open.spotify.com/playlist/'):
            # Extract URL before any comment
            url = line.split('#')[0].strip()
            if url not in urls:  # Avoid duplicates
                urls.append(url)
    
    return urls

def run_full_collection_scrape():
    """Run enhanced scrape with full playlist collection"""
    
    print("🎵 FULL COLLECTION ENHANCED SCRAPE")
    print("=" * 60)
    
    # Extract all playlist URLs
    playlist_urls = extract_playlist_urls()
    print(f"📊 Found {len(playlist_urls)} unique playlists")
    
    # Initialize enhanced manager
    manager = EnhancedTimeSeriesManager()
    
    # Set up enhanced tables
    print("🔧 Setting up enhanced database tables...")
    success = manager.add_playlist_metadata_table()
    if not success:
        print("❌ Failed to set up enhanced tables")
        return
    
    # Register all playlists
    print(f"\n🏷️ Registering {len(playlist_urls)} playlists...")
    registered_urls = []
    
    for i, url in enumerate(playlist_urls, 1):
        print(f"   {i:2d}/{len(playlist_urls)}: Registering playlist...")
        success = manager.register_playlist(url)
        if success:
            registered_urls.append(url)
            print(f"      ✅ Registered")
        else:
            print(f"      ❌ Failed")
    
    if not registered_urls:
        print("❌ No playlists registered successfully")
        return
    
    print(f"\n✅ Successfully registered {len(registered_urls)}/{len(playlist_urls)} playlists")
    
    # Run enhanced scrape
    session_name = f"Full_Collection_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    print(f"\n🚀 Running full collection scrape: {session_name}")
    print("   This will:")
    print("   ✓ Scrape all registered playlists (time-series)")
    print("   ✓ Detect changes from previous scrapes")
    print("   ✓ Categorize playlists automatically")
    print("   ✓ Generate comprehensive analytics")
    
    results = manager.scrape_with_analysis(registered_urls, session_name)
    
    # Display comprehensive results
    print(f"\n📊 FULL COLLECTION RESULTS")
    print("=" * 40)
    print(f"Session: {results.get('session_name', 'Unknown')}")
    print(f"Playlists processed: {results.get('playlists_processed', 0)}")
    print(f"Songs added: {results.get('songs_added', 0)}")
    print(f"Songs existing: {results.get('songs_existing', 0)}")
    print(f"Snapshots created: {results.get('snapshots_created', 0)}")
    
    # Display change analysis
    if 'change_analysis' in results and results['change_analysis']:
        print(f"\n🔍 CHANGE ANALYSIS")
        print("=" * 40)
        
        normal_changes = 0
        anomalies = 0
        
        for analysis in results['change_analysis']:
            status = "⚠️ ANOMALY" if analysis['is_anomaly'] else "✅ NORMAL"
            print(f"{status} Playlist {analysis['playlist_id']}: {analysis['summary']} ({analysis['change_percentage']:.1%})")
            
            if analysis['is_anomaly']:
                anomalies += 1
            else:
                normal_changes += 1
        
        print(f"\nSummary: {normal_changes} normal, {anomalies} anomalies")
    else:
        print(f"\n🔍 CHANGE ANALYSIS")
        print("=" * 40)
        print("No change analysis available (likely first scrape for most playlists)")
    
    # Show analytics
    print(f"\n📈 COLLECTION ANALYTICS")
    print("=" * 40)
    analytics = manager.get_playlist_analytics(30)
    
    if analytics.get('playlist_analytics'):
        print(f"Total playlists tracked: {analytics['summary']['total_playlists']}")
        print(f"Total anomalies detected: {analytics['summary']['total_anomalies']}")
        print(f"Average change rate: {analytics['summary']['avg_change_rate']:.1%}")
        
        print(f"\nTop changing playlists:")
        sorted_playlists = sorted(analytics['playlist_analytics'], 
                                key=lambda x: x['avg_change_rate'], reverse=True)
        
        for playlist in sorted_playlists[:5]:
            print(f"   📋 {playlist['name']}: {playlist['avg_change_rate']:.1%} avg change ({playlist['type']})")
    else:
        print("No analytics data available yet")
    
    print(f"\n✅ Full collection scrape completed!")
    print(f"💡 Update your playlists in Spotify, then run this script again to see changes!")

if __name__ == "__main__":
    run_full_collection_scrape() 