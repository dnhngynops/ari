#!/usr/bin/env python3
"""
Simple Roster Scraper for SongsYouLike with SQLite Integration
==============================================================

This script scrapes artist roster information from SongsYouLike's info page
and stores it in a SQLite database.
"""

import sys
import os

# Add the phase_4 directory to the path so we can import the scraper
sys.path.append(os.path.join(os.path.dirname(__file__), 'phase_4'))

from roster_scraper import GenericRosterScraper, log_message
from database import RosterDatabase

def main():
    """Main function to run the roster scraper with database integration"""
    
    print("🎵 Simple Roster Scraper - SongsYouLike + SQLite")
    print("=" * 50)
    
    # Initialize scraper and database
    scraper = GenericRosterScraper(headless=False)  # Run without headless for testing
    db = RosterDatabase()
    
    try:
        # Scrape SongsYouLike roster data
        url = "https://www.songsyoulike.co/info"
        roster_data = scraper.scrape_roster(url)
        
        # Save to JSON
        if roster_data:
            scraper.save_roster_data(roster_data, "roster.json")
            
            # Save to SQLite database
            inserted_count = db.insert_roster_data([roster_data])
            print(f"💾 Database: Inserted {inserted_count} new records")
        
            # Show results
            print(f"\n📋 Roster Results:")
            print(f"Company: {roster_data.get('music_company', 'Unknown')}")
            print(f"Management roster: {len(roster_data.get('management_roster', []))} artists")
            print(f"Publishing roster: {len(roster_data.get('publishing_roster', []))} artists")
            print(f"Records roster: {len(roster_data.get('records_roster', []))} artists")
            
            # Show sample artists
            if roster_data.get('management_roster'):
                print(f"\nSample management artists:")
                for i, artist in enumerate(roster_data['management_roster'][:5], 1):
                    print(f"  {i}. {artist}")
            
            if roster_data.get('publishing_roster'):
                print(f"\nSample publishing artists:")
                for i, artist in enumerate(roster_data['publishing_roster'][:5], 1):
                    print(f"  {i}. {artist}")
                    
            if roster_data.get('records_roster'):
                print(f"\nSample records artists:")
                for i, artist in enumerate(roster_data['records_roster'][:5], 1):
                    print(f"  {i}. {artist}")
            
            # Show database stats
            stats = db.get_database_stats()
            print(f"\n📊 Database Statistics:")
            print(f"  Total Companies: {stats['total_companies']}")
            print(f"  Total Rosters: {stats['total_rosters']}")
            print(f"  Roster Type Counts: {stats['roster_type_counts']}")
            
        else:
            print("⚠️  No roster data found")
        
        print("\n✅ Done! Check data/roster.json and data/roster.db for the results.")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        log_message(f"Error: {str(e)}", 'ERROR')
        
    finally:
        scraper.close()

if __name__ == "__main__":
    main()
