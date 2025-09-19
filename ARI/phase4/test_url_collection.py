"""
Test URL Collection - Test our expanded search queries with popular producers
"""

import sys
import os
from datetime import datetime
import json

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from publisher_finder import PublisherSearch

# Popular producers to test with
TEST_PRODUCERS = [
    "Metro Boomin",
    "Hit-Boy", 
    "Mike Will Made-It",
    "Mustard",
    "Timbaland"
]

def test_producer_search(producer_name, max_producers=2):
    """Test our expanded search queries with a specific producer"""
    
    print(f"\n{'='*80}")
    print(f"🎯 TESTING: {producer_name}")
    print(f"{'='*80}")
    
    # Initialize search
    search = PublisherSearch(headless=False)  # Visible for monitoring
    
    try:
        # Run the search
        results = search.search_for_artist(producer_name)
        
        print(f"\n📊 RESULTS FOR {producer_name}:")
        print(f"   Publishers found: {len(results.get('publishers', []))}")
        print(f"   URLs captured: {results.get('url_summary', {}).get('total_captured', 0)}")
        
        # Show URL breakdown
        url_summary = results.get('url_summary', {})
        if url_summary:
            print(f"\n🔗 URL BREAKDOWN:")
            for url_type, count in url_summary.items():
                if count > 0 and url_type != 'total_captured':
                    print(f"   {url_type}: {count}")
        
        # Show captured URLs
        captured_urls = results.get('captured_urls', {})
        if captured_urls:
            print(f"\n📋 CAPTURED URLs:")
            for url_type, urls in captured_urls.items():
                if urls:
                    print(f"   {url_type.upper()}:")
                    for url in urls[:3]:  # Show first 3 of each type
                        print(f"     • {url}")
                    if len(urls) > 3:
                        print(f"     ... and {len(urls) - 3} more")
        
        # Show publishers found
        publishers = results.get('publishers', [])
        if publishers:
            print(f"\n🏢 PUBLISHERS FOUND:")
            for pub in publishers:
                print(f"   • {pub['publisher']} (confidence: {pub['confidence']:.2f})")
        
        return results
        
    except Exception as e:
        print(f"❌ Error testing {producer_name}: {e}")
        return None

def main():
    """Run URL collection test with popular producers"""
    
    print("🎯 URL COLLECTION TEST")
    print("=" * 80)
    print("Testing expanded search queries with popular producers")
    print("Queries: producer, producer publisher, music producer publisher, producer publishing deal, producer manager")
    print("=" * 80)
    
    # Test with first few producers
    all_results = {}
    
    for producer in TEST_PRODUCERS[:2]:  # Start with just 2 producers
        print(f"\n🔍 Testing {producer}...")
        
        results = test_producer_search(producer)
        if results:
            all_results[producer] = results
        
        print(f"\n⏱️ Waiting before next test...")
        import time
        time.sleep(3)  # Brief pause between tests
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_file = f"data/url_collection_test_{timestamp}.json"
    
    os.makedirs("data", exist_ok=True)
    with open(results_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print(f"\n✅ Test complete! Results saved to: {results_file}")
    print(f"📊 Tested {len(all_results)} producers")

if __name__ == "__main__":
    main() 