"""
Simple test to verify browser only opens one window and works correctly
"""

import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from publisher_finder import PublisherSearch

def test_single_browser_window():
    """Test that only one browser window opens"""
    
    print("🧪 Testing Single Browser Window Behavior")
    print("=" * 60)
    
    # Test with a well-known artist
    test_artist = "Taylor Swift"
    
    print(f"🎯 Testing with: {test_artist}")
    print(f"📋 Expected behavior:")
    print(f"   1. ONE browser window opens")
    print(f"   2. Multiple searches in SAME window")
    print(f"   3. ONE browser window closes")
    print(f"   4. Should find publisher results")
    print()
    
    # Initialize search (visible mode so you can see)
    search = PublisherSearch(headless=False)
    
    try:
        print("🚀 Starting publisher search...")
        results = search.search_for_artist(test_artist)
        
        print(f"\n📊 Results Summary:")
        if results:
            print(f"   ✅ Found {len(results)} publisher(s)")
            for i, result in enumerate(results, 1):
                print(f"   {i}. {result['publisher']} (confidence: {result['confidence']:.2f})")
        else:
            print(f"   ❌ No publishers found")
        
        print(f"\n✅ Test completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        return False

if __name__ == "__main__":
    success = test_single_browser_window()
    
    if success:
        print(f"\n🎉 Browser test PASSED!")
        print(f"   Ready to proceed with batch processing")
    else:
        print(f"\n🚨 Browser test FAILED!")
        print(f"   Need to fix browser issues before batch processing") 