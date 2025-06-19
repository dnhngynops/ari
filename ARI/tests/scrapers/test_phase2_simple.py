#!/usr/bin/env python3
"""
Simple Phase 2 Test - Tests the credit extraction with correct parameters
"""

import os
import sys
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

from src.credit_extraction.fixed_production_credit_aggregator import get_production_credits
from dotenv import load_dotenv

# Load environment variables
load_dotenv(project_root / "config" / ".env")

def test_genius_extraction():
    """Test Genius API extraction."""
    print("🎵 Testing Genius API extraction...")
    
    try:
        # Test with a popular song that should have credits
        result = get_production_credits("Anti-Hero", "Taylor Swift", use_vision=False, debug=True)
        
        if result:
            print(f"   📊 Result: {result}")
            writers = result.get('writers', 'N/A')
            producers = result.get('producers', 'N/A')
            source = result.get('source', 'N/A')
            
            print(f"   📝 Writers: {writers}")
            print(f"   🎛️ Producers: {producers}")
            print(f"   🔗 Source: {source}")
            
            if source == 'genius' and (writers != 'Information not available' or producers != 'Information not available'):
                print("   ✅ Genius extraction working!")
                return True
            elif source in ['spotify_authenticated', 'spotify_fallback', 'spotify_vision']:
                print("   ✅ Fallback to Spotify worked!")
                return True
            else:
                print("   ⚠️ No credits found")
                return False
        else:
            print("   ❌ No result returned")
            return False
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_with_vision():
    """Test the complete pipeline with vision fallback."""
    print("🚀 Testing complete pipeline with vision...")
    
    try:
        result = get_production_credits("Anti-Hero", "Taylor Swift", use_vision=True, debug=True)
        
        if result:
            print(f"   📊 Result: {result}")
            writers = result.get('writers', 'N/A')
            producers = result.get('producers', 'N/A')
            source = result.get('source', 'N/A')
            
            print(f"   📝 Writers: {writers}")
            print(f"   🎛️ Producers: {producers}")
            print(f"   🔗 Source: {source}")
            
            if writers != 'Information not available' or producers != 'Information not available':
                print("   ✅ Pipeline working!")
                return True
            else:
                print("   ⚠️ Pipeline ran but found no credits")
                return False
        else:
            print("   ❌ No result returned")
            return False
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_multiple_songs():
    """Test with multiple songs to check reliability."""
    print("🎼 Testing multiple songs...")
    
    test_songs = [
        ("Anti-Hero", "Taylor Swift"),
        ("Flowers", "Miley Cyrus"),
        ("As It Was", "Harry Styles")
    ]
    
    results = []
    
    for song, artist in test_songs:
        print(f"\n   🎵 Testing: {song} by {artist}")
        
        try:
            result = get_production_credits(song, artist, use_vision=False, debug=False)
            
            if result:
                writers = result.get('writers', 'N/A')
                producers = result.get('producers', 'N/A')
                source = result.get('source', 'N/A')
                
                success = (writers != 'Information not available' or 
                          producers != 'Information not available')
                
                results.append({
                    'song': f"{song} by {artist}",
                    'success': success,
                    'source': source
                })
                
                print(f"      📝 Writers: {writers[:50]}...")
                print(f"      🎛️ Producers: {producers[:50]}...")
                print(f"      🔗 Source: {source}")
                print(f"      {'✅' if success else '❌'} {'Success' if success else 'No credits found'}")
            else:
                results.append({
                    'song': f"{song} by {artist}",
                    'success': False,
                    'source': 'failed'
                })
                print("      ❌ No result")
                
        except Exception as e:
            results.append({
                'song': f"{song} by {artist}",
                'success': False,
                'source': 'error'
            })
            print(f"      ❌ Error: {e}")
    
    # Summary
    successful = [r for r in results if r['success']]
    success_rate = len(successful) / len(results) * 100
    
    print(f"\n   📊 Success Rate: {success_rate:.1f}% ({len(successful)}/{len(results)})")
    
    # Source breakdown
    sources = {}
    for result in successful:
        source = result['source']
        sources[source] = sources.get(source, 0) + 1
    
    if sources:
        print(f"   🔗 Sources used: {sources}")
    
    return success_rate >= 50  # At least 50% success rate

def main():
    """Run Phase 2 simple tests."""
    print("🧪 Phase 2 Simple Pipeline Test")
    print("=" * 40)
    
    tests = [
        ("Genius Extraction", test_genius_extraction),
        ("Complete Pipeline with Vision", test_with_vision),
        ("Multiple Songs", test_multiple_songs)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running: {test_name}")
        print("-" * 25)
        
        try:
            if test_func():
                print(f"✅ {test_name} PASSED")
                passed += 1
            else:
                print(f"❌ {test_name} FAILED")
                failed += 1
        except Exception as e:
            print(f"❌ {test_name} ERROR: {e}")
            failed += 1
    
    print("\n" + "=" * 40)
    print(f"📊 Results: {passed} passed, {failed} failed")
    
    if passed >= 2:
        print("🎉 Phase 2 is working!")
        return 0
    else:
        print("⚠️ Phase 2 needs attention")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 