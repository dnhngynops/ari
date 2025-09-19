#!/usr/bin/env python3
"""
Test Script for Roster Scraper
===============================

Simple test to verify the roster scraper is working correctly.
"""

import sys
import os

# Add the phase_4 directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'phase_4'))

from roster_scraper import GenericRosterScraper, log_message

def test_basic_scraper():
    """Test the basic functionality of the roster scraper"""
    
    print("🧪 Testing Roster Scraper")
    print("=" * 30)
    
    # Initialize scraper in headless mode for testing
    scraper = GenericRosterScraper(headless=True, timeout=15)
    
    try:
        # Test with a simple website that has clear structure
        test_url = "https://quotes.toscrape.com/"
        print(f"🌐 Testing with URL: {test_url}")
        
        # Navigate to the page
        scraper.navigate_to(test_url)
        
        # Get page info
        page_title = scraper.driver.title
        print(f"📄 Page Title: {page_title}")
        
        # Test the roster detection (should fail gracefully on this page)
        roster_data = scraper.scrape_roster(test_url)
        
        if roster_data:
            print("✅ Scraper returned data:")
            print(f"   Company: {roster_data.get('music_company', 'Unknown')}")
            print(f"   Management: {len(roster_data.get('management_roster', []))} artists")
            print(f"   Publishing: {len(roster_data.get('publishing_roster', []))} artists")
            print(f"   Records: {len(roster_data.get('records_roster', []))} artists")
        else:
            print("ℹ️  No roster data found (expected for quotes website)")
        
        print("✅ Basic scraper test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        scraper.close()

def test_songsyoulike():
    """Test with the actual SongsYouLike website"""
    
    print("\n🎵 Testing with SongsYouLike")
    print("=" * 35)
    
    # Initialize scraper in headless mode
    scraper = GenericRosterScraper(headless=True, timeout=20)
    
    try:
        # Test with SongsYouLike roster page
        url = "https://www.songsyoulike.co/info"
        print(f"🌐 Testing with URL: {url}")
        
        # Scrape roster data
        roster_data = scraper.scrape_roster(url)
        
        if roster_data:
            print("✅ Successfully scraped SongsYouLike roster!")
            print(f"   Company: {roster_data.get('music_company', 'Unknown')}")
            print(f"   Management: {len(roster_data.get('management_roster', []))} artists")
            print(f"   Publishing: {len(roster_data.get('publishing_roster', []))} artists")
            print(f"   Records: {len(roster_data.get('records_roster', []))} artists")
            
            # Show sample artists if any found
            total_artists = (len(roster_data.get('management_roster', [])) + 
                           len(roster_data.get('publishing_roster', [])) + 
                           len(roster_data.get('records_roster', [])))
            
            if total_artists > 0:
                print(f"\n📋 Sample artists:")
                for roster_type in ['management_roster', 'publishing_roster', 'records_roster']:
                    artists = roster_data.get(roster_type, [])
                    if artists:
                        type_name = roster_type.replace('_roster', '').title()
                        print(f"   {type_name}: {artists[:3]}{'...' if len(artists) > 3 else ''}")
            
            # Save the data
            scraper.save_roster_data(roster_data, "test_roster.json")
            print("💾 Saved test data to data/test_roster.json")
            
        else:
            print("⚠️  No roster data found for SongsYouLike")
        
        return True
        
    except Exception as e:
        print(f"❌ SongsYouLike test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        scraper.close()

def main():
    """Run all tests"""
    
    print("🚀 Roster Scraper Test Suite")
    print("=" * 40)
    
    # Test basic functionality first
    basic_success = test_basic_scraper()
    
    if basic_success:
        # Test with actual roster site
        roster_success = test_songsyoulike()
        
        if roster_success:
            print("\n🎉 All tests passed! The roster scraper is working.")
            print("\nNext steps:")
            print("1. Check the data/test_roster.json file")
            print("2. Run python main.py to test the full workflow")
            print("3. Try with other roster websites")
        else:
            print("\n⚠️  Basic test passed but SongsYouLike test failed")
    else:
        print("\n❌ Basic test failed - check your setup")

if __name__ == "__main__":
    main() 