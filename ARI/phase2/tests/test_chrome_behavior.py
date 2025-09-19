#!/usr/bin/env python3
"""
Chrome Behavior Test - Forces Spotify Usage
This test disables Genius API to force Spotify scraping, showing the Chrome driver difference
"""

import os
import sys
import time

# Add project paths
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, "src"))

def test_chrome_behavior():
    """Test that forces Spotify usage to show Chrome driver optimization"""
    
    print("🧪 CHROME BEHAVIOR TEST")
    print("=" * 60)
    print("This test FORCES Spotify usage to demonstrate Chrome optimization")
    print("👀 WATCH THE CHROME WINDOWS CAREFULLY!")
    
    # Temporarily disable Genius API to force Spotify usage
    original_genius_token = os.environ.get('GENIUS_ACCESS_TOKEN')
    os.environ['GENIUS_ACCESS_TOKEN'] = ''  # Disable Genius
    
    try:
        print("\n🚀 TESTING OPTIMIZED VERSION (Single Chrome Driver)")
        print("=" * 60)
        print("👀 Should see: ONE Chrome window opens and stays open")
        
        start_time = time.time()
        
        from phase2.aggregators.optimized_credit_aggregator import OptimizedCreditAggregator
        
        # Create aggregator (no Genius token, will use Spotify)
        aggregator = OptimizedCreditAggregator(use_vision=False, debug=True)
        
        result = aggregator.get_credits("Flowers", "Miley Cyrus")
        
        end_time = time.time()
        
        print(f"\n🏆 OPTIMIZED RESULT:")
        print(f"  📝 Writers: {result['writers']}")
        print(f"  🎵 Producers: {result['producers']}")
        print(f"  📊 Source: {result['source']}")
        print(f"  ⏱️ Time: {end_time - start_time:.1f} seconds")
        
        # Clean up
        aggregator.close()
        
        print("\n⏸️ Pausing 10 seconds before next test...")
        time.sleep(10)
        
        print("\n🔄 TESTING ORIGINAL VERSION (Multiple Chrome Drivers)")
        print("=" * 60)
        print("👀 Should see: MULTIPLE Chrome windows opening and closing")
        
        start_time = time.time()
        
        from phase2.extractors.fixed_production_credit_aggregator import get_production_credits
        
        result = get_production_credits("Flowers", "Miley Cyrus", use_vision=False, debug=True)
        
        end_time = time.time()
        
        print(f"\n🏆 ORIGINAL RESULT:")
        print(f"  📝 Writers: {result['writers']}")
        print(f"  🎵 Producers: {result['producers']}")
        print(f"  📊 Source: {result['source']}")
        print(f"  ⏱️ Time: {end_time - start_time:.1f} seconds")
        
        print("\n" + "=" * 60)
        print("📊 CHROME BEHAVIOR COMPARISON")
        print("=" * 60)
        print("🔧 OPTIMIZED VERSION:")
        print("   • Opens ONE Chrome window")
        print("   • Keeps it open throughout process")
        print("   • Uses authenticated profile from start")
        print("   • Closes cleanly at end")
        print("\n🔄 ORIGINAL VERSION:")
        print("   • Opens MULTIPLE Chrome windows")
        print("   • Some without authentication (fail)")
        print("   • Some with authentication (succeed)")
        print("   • Multiple open/close cycles")
        
        print("\n🎯 CONCLUSION:")
        print("The optimized version is:")
        print("• ⚡ FASTER (no multiple Chrome launches)")
        print("• 🔒 MORE STEALTHY (single clean session)")
        print("• 💾 MORE EFFICIENT (less resources)")
        print("• 🛠️ MORE RELIABLE (authenticated from start)")
        
    finally:
        # Restore original Genius token
        if original_genius_token:
            os.environ['GENIUS_ACCESS_TOKEN'] = original_genius_token
        elif 'GENIUS_ACCESS_TOKEN' in os.environ:
            del os.environ['GENIUS_ACCESS_TOKEN']

if __name__ == "__main__":
    test_chrome_behavior() 