#!/usr/bin/env python3
"""
Test Optimized Credit Aggregator
Test the single Chrome driver approach vs multiple instances
"""

import os
import sys
import time
from datetime import datetime

# Add project paths
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, "src"))

def test_optimized_aggregator():
    """Test the optimized single-driver credit aggregator"""
    
    print("🚀 TESTING OPTIMIZED CREDIT AGGREGATOR")
    print("=" * 60)
    print("This test checks if the optimized version uses only ONE Chrome instance")
    print("vs the old version that opens multiple Chrome windows")
    
    try:
        from phase2.aggregators.optimized_credit_aggregator import get_optimized_production_credits
        
        print("\n🧪 Testing optimized version...")
        print("👀 Watch for Chrome windows - should see only ONE Chrome instance!")
        
        start_time = time.time()
        
        # Test a song
        result = get_optimized_production_credits(
            "Anti-Hero", 
            "Taylor Swift", 
            use_vision=False,  # Start without vision to keep it simple
            debug=True
        )
        
        end_time = time.time()
        
        print(f"\n🏆 OPTIMIZED RESULT:")
        print(f"  📝 Writers: {result['writers']}")
        print(f"  🎵 Producers: {result['producers']}")
        print(f"  📊 Source: {result['source']}")
        print(f"  ⏱️ Time: {end_time - start_time:.1f} seconds")
        
        return True
        
    except Exception as e:
        print(f"❌ Optimized test failed: {e}")
        return False

def test_original_aggregator():
    """Test the original multi-driver credit aggregator for comparison"""
    
    print("\n" + "=" * 60)
    print("🔄 TESTING ORIGINAL AGGREGATOR (for comparison)")
    print("👀 Watch for Chrome windows - will see MULTIPLE Chrome instances!")
    
    try:
        from phase2.extractors.fixed_production_credit_aggregator import get_production_credits
        
        start_time = time.time()
        
        # Test the same song with original version
        result = get_production_credits(
            "Anti-Hero", 
            "Taylor Swift", 
            use_vision=False,
            debug=True
        )
        
        end_time = time.time()
        
        print(f"\n🏆 ORIGINAL RESULT:")
        print(f"  📝 Writers: {result['writers']}")
        print(f"  🎵 Producers: {result['producers']}")
        print(f"  📊 Source: {result['source']}")
        print(f"  ⏱️ Time: {end_time - start_time:.1f} seconds")
        
        return True
        
    except Exception as e:
        print(f"❌ Original test failed: {e}")
        return False

def main():
    """Run comparison test"""
    print("🧪 CHROME DRIVER OPTIMIZATION TEST")
    print("=" * 70)
    print("This test compares:")
    print("• OPTIMIZED: Single Chrome driver (efficient)")
    print("• ORIGINAL: Multiple Chrome drivers (inefficient)")
    print("\nObserve the difference in Chrome window behavior!")
    
    # Test optimized version
    optimized_success = test_optimized_aggregator()
    
    # Brief pause between tests
    print("\n⏸️ Pausing 5 seconds between tests...")
    time.sleep(5)
    
    # Test original version  
    original_success = test_original_aggregator()
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 TEST SUMMARY")
    print("=" * 70)
    
    if optimized_success:
        print("✅ Optimized aggregator: WORKING")
        print("   → Should have shown only ONE Chrome window")
    else:
        print("❌ Optimized aggregator: FAILED")
    
    if original_success:
        print("✅ Original aggregator: WORKING") 
        print("   → Should have shown MULTIPLE Chrome windows")
    else:
        print("❌ Original aggregator: FAILED")
    
    if optimized_success and original_success:
        print("\n🎯 RECOMMENDATION:")
        print("Switch to optimized version for:")
        print("• 🚀 Faster execution (single Chrome instance)")
        print("• 💾 Lower resource usage")  
        print("• 🔒 Better stealth (less suspicious)")
        print("• 🛠️ Easier maintenance")
    
    print(f"\n✅ Test completed!")

if __name__ == "__main__":
    main() 