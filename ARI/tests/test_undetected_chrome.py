xs#!/usr/bin/env python3
"""
Test undetected Chrome with Spotify login
"""

import time
import logging
from production_credit_aggregator import ProductionCreditAggregator

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')

def test_undetected_chrome():
    """Test undetected Chrome with Spotify login"""
    print("🧪 Testing Undetected Chrome with Spotify Login")
    print("=" * 60)
    
    aggregator = ProductionCreditAggregator(use_vision=False, debug=True)
    
    try:
        # Test one song
        print("\n🎵 Testing: Anti-Hero by Taylor Swift")
        result = aggregator.get_credits_with_detailed_results('Anti-Hero', 'Taylor Swift')
        
        print(f"\n📊 RESULTS:")
        print(f"=" * 40)
        
        for method, data in result['methods'].items():
            print(f"\n{method.upper()}:")
            if data['success']:
                print(f"  ✅ SUCCESS")
                print(f"  Writers: {data['writers']}")
                print(f"  Producers: {data['producers']}")
            else:
                print(f"  ❌ FAILED")
                if data['error']:
                    print(f"  Error: {data['error']}")
        
        final = result['final_result']
        print(f"\n🏆 FINAL RESULT:")
        print(f"  Writers: {final['writers']}")
        print(f"  Producers: {final['producers']}")
        print(f"  Source: {final['source']}")
        print(f"  Confidence: {final['confidence']:.2f}")
        
        # Check if we got good results
        if final['confidence'] >= 0.7:
            print(f"\n✅ SUCCESS! High confidence result!")
        else:
            print(f"\n⚠️ Low confidence result - may need manual Spotify login")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        
    finally:
        try:
            aggregator.close()
            print(f"\n🔧 Closed browser")
        except:
            pass

if __name__ == "__main__":
    test_undetected_chrome() 