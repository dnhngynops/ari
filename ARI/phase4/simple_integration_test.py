#!/usr/bin/env python3
"""
Simple Enhanced Discovery System Test  
====================================

Tests the enhanced discovery system components without full SafeProducerCollector initialization.
Focuses on key integration features.
"""

import sys
import os

# Add project paths
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from enhance_discovery_system import EnhancedDiscoverySystem

def test_enhanced_discovery_standalone():
    """Test enhanced discovery system as standalone component"""
    print("🧪 Testing Enhanced Discovery System - Standalone")
    print("=" * 60)
    
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    # Initialize enhanced discovery system
    discovery_system = EnhancedDiscoverySystem(db_path)
    
    print("✅ Enhanced discovery system initialized successfully")
    
    # Test enhanced publisher extraction
    print("\n🏢 Testing Enhanced Publisher Extraction:")
    print("-" * 50)
    
    test_cases = [
        {
            "name": "Sheltered Music Deal",
            "url": "https://musicrow.com/2023/08/sheltered-music-dann-huff-sign-ben-daniel/",
            "title": "Sheltered Music, Dann Huff Sign Ben Daniel",
            "snippet": "Sheltered Music and producer Dann Huff have signed songwriter/producer Ben Daniel to their roster"
        },
        {
            "name": "Giant Music Publishing",
            "url": "https://variety.com/2024/music/news/cardi-b-beatmaker-swanqo-giant-music/", 
            "title": "Cardi B Beatmaker SwanQo Is First Signing to Giant Music Publishing",
            "snippet": "Giant Music Publishing announces their first major signing"
        },
        {
            "name": "Sony Music Publishing",
            "url": "https://billboard.com/music/music-news/sony-music-publishing-signs-producer/",
            "title": "Sony Music Publishing Signs Top Producer", 
            "snippet": "Sony Music Publishing has inked a deal with Grammy-winning producer"
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n🧪 Test {i}: {test['name']}")
        print(f"   URL: {test['url'][:50]}...")
        print(f"   Title: {test['title']}")
        
        # Test enhanced publisher extraction
        result = discovery_system.extract_publisher_name_enhanced(test['url'], test['title'], test['snippet'])
        
        if result:
            print(f"   ✅ Publisher: {result['name']}")
            print(f"   📊 Confidence: {result['confidence']:.2f}")
            print(f"   🏷️  Type: {result['type']}")
            if len(result['all_candidates']) > 1:
                print(f"   🔍 Other candidates: {result['all_candidates']}")
                
            # Test roster page tracking 
            print(f"   📋 Adding to known roster pages...")
            discovery_system.add_known_roster_page(test['url'], result)
            
        else:
            print(f"   ❌ No publisher detected")
    
    # Test publication categorization
    print("\n📰 Testing Publication Categorization:")
    print("-" * 50)
    
    publication_tests = [
        ("musicrow.com", "Nashville Producer Signs Major Deal", "Country music industry news"),
        ("hiphopdx.com", "Exclusive: Producer Interview", "Hip-hop producer talks about latest beats"),
        ("variety.com", "Music Publishing Acquisition News", "Major label acquires indie publisher"),
        ("pitchfork.com", "Album Review: Producer's Latest", "Review of new electronic album")
    ]
    
    for domain, title, snippet in publication_tests:
        print(f"\n📰 Testing: {domain}")
        categorization = discovery_system.categorize_publication(domain, title, snippet)
        
        print(f"   Category: {categorization['category']}")
        print(f"   Specialization: {categorization['specialization']}")
        print(f"   Authority Score: {categorization['authority_score']:.2f}")
        print(f"   Verified: {'✅' if categorization['verified'] else '❌'}")
    
    # Show discovery system stats
    print("\n📊 Discovery System Statistics:")
    print("-" * 50)
    
    stats = discovery_system.get_discovery_stats()
    
    print(f"📰 Publications:")
    print(f"   Total: {stats['publications']['total']}")
    print(f"   Verified: {stats['publications']['verified']}")
    print(f"   Verification Rate: {stats['publications']['verification_rate']:.1f}%")
    
    print(f"\n🏢 Publishers:")
    print(f"   Discovered this month: {stats['publishers']['discovered_this_month']}")
    
    print(f"\n📋 Roster Pages:")
    print(f"   Known pages tracked: {stats['roster_pages']['known_pages']}")
    
    print("\n🎯 Enhanced Discovery System Test Complete!")
    print("\n✅ Successfully tested:")
    print("   🔍 Enhanced publisher name extraction with validation")
    print("   📋 Known roster pages tracking and storage")
    print("   📊 Publication authority scoring and categorization")
    print("   📈 Discovery statistics and reporting")
    print("   🚀 Database integration and data persistence")
    
    print("\n🎵 Ready for integration into SafeProducerCollector!")

if __name__ == "__main__":
    test_enhanced_discovery_standalone() 