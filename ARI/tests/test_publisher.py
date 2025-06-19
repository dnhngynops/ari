#!/usr/bin/env python3
"""
Simple test script for the publisher finder.
Usage: python3 test_publisher.py
"""

from publisher_finder_updated import PublisherSearch, setup_logging

def test_publisher_search():
    """Test the publisher search with some known artists"""
    
    # Set up logging
    log_file = setup_logging()
    print(f"Logging to file: {log_file}")
    
    # Create the searcher
    searcher = PublisherSearch()
    
    # Test artists (you can modify this list)
    test_artists = [
        "Taylor Swift",
        "Ed Sheeran", 
        "Billie Eilish",
        "The Weeknd"
    ]
    
    print("Testing publisher search with multiple artists...")
    print("=" * 60)
    
    for artist in test_artists:
        print(f"\nSearching for: {artist}")
        print("-" * 40)
        
        try:
            result = searcher.search_for_artist(artist)
            
            if result:
                publisher, data = result[0]
                print(f"✅ Found: {publisher}")
                print(f"   Confidence: {data['score']:.2f}")
                if 'reasoning' in data:
                    print(f"   Reasoning: {data['reasoning']}")
                print(f"   URL: {data.get('url', 'N/A')}")
                
                # Show alternatives if available
                if len(result) > 1:
                    print(f"   Alternatives:")
                    for i, (alt_pub, alt_data) in enumerate(result[1:3], 2):
                        print(f"     {i}. {alt_pub} (confidence: {alt_data['score']:.2f})")
            else:
                print(f"❌ No publisher found for {artist}")
                
        except Exception as e:
            print(f"❌ Error searching for {artist}: {str(e)}")
    
    print("\n" + "=" * 60)
    print("Test complete! Check the log file for detailed information.")

if __name__ == "__main__":
    test_publisher_search() 