#!/usr/bin/env python3
"""
Quick test script to process just 5 songs from a playlist
"""

from spotify_playlist_scraper_enhanced import PlaylistScraper

def main():
    print("🧪 Quick Playlist Test (5 songs only)")
    print("=" * 50)
    
    try:
        scraper = PlaylistScraper()
        
        # Use the same playlist URL
        playlist_url = "https://open.spotify.com/playlist/5qq8EzDcTjomKYvcxyY2bI"
        
        print(f"Testing with playlist: {playlist_url}")
        
        # Scrape only 5 songs
        results = scraper.scrape_playlist(playlist_url, track_limit=5)
        
        # Final summary
        print(f"\n✅ Test complete!")
        print(f"📊 Total tracks: {results['total_tracks']}")
        print(f"✅ Successfully processed: {results['successful_inserts']}")
        print(f"❌ Failed: {results['failed_inserts']}")
        
        if results['errors']:
            print(f"\n❌ Errors encountered:")
            for title, error in results['errors'].items():
                print(f"   • {title}: {error}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main() 