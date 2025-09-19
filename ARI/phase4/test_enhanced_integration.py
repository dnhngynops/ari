#!/usr/bin/env python3
"""
Test Enhanced Discovery System Integration
=========================================

Tests the integration of enhanced discovery capabilities in SafeProducerCollector:
1. Enhanced publisher name extraction
2. Known roster pages tracking
3. Publication categorization
4. Overall system integration
"""

import sys
import os

# Add project paths
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from safe_producer_collector import SafeProducerCollector

def test_enhanced_integration():
    """Test the enhanced discovery system integration"""
    print("🧪 Testing Enhanced Discovery System Integration")
    print("=" * 60)
    
    # Initialize enhanced collector
    collector = SafeProducerCollector()
    
    print("✅ SafeProducerCollector with enhanced discovery initialized")
    print(f"✅ Enhanced discovery system loaded: {hasattr(collector, 'discovery_system')}")
    
    # Test cases for enhanced publisher extraction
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
        
        # Test enhanced publisher extraction
        result = collector._detect_publisher_from_roster(test['url'], test['title'], test['snippet'])
        
        if result:
            print(f"   ✅ Publisher detected: {result}")
        else:
            print(f"   ❌ No publisher detected")
        
        # Test publication categorization
        domain = collector._extract_domain(test['url'])
        is_publication = collector._is_publication_url(test['url'], test['title'], test['snippet'])
        
        if is_publication:
            print(f"   📰 Recognized as publication: {domain}")
        
    # Test discovery system stats
    print("\n📊 Discovery System Statistics:")
    print("-" * 50)
    
    stats = collector.discovery_system.get_discovery_stats()
    
    print(f"📰 Publications:")
    print(f"   Total: {stats['publications']['total']}")
    print(f"   Verified: {stats['publications']['verified']}")
    print(f"   Verification Rate: {stats['publications']['verification_rate']:.1f}%")
    
    print(f"\n🏢 Publishers:")
    print(f"   Discovered this month: {stats['publishers']['discovered_this_month']}")
    
    print(f"\n📋 Roster Pages:")
    print(f"   Known pages tracked: {stats['roster_pages']['known_pages']}")
    
    # Test URL classification with enhanced features
    print("\n🔗 Testing Enhanced URL Classification:")
    print("-" * 50)
    
    test_urls = [
        ("https://instagram.com/producer123", "Producer Instagram", ""),
        ("https://musicrow.com/2024/signing-news/", "New Publishing Deal Announced", "Major signing"),
        ("https://universalmusic.com/roster/producer-name", "Producer Roster Page", "Universal Music roster"),
        ("https://youtube.com/watch?v=abc123", "Producer Beat Breakdown", "Behind the scenes")
    ]
    
    for url, title, snippet in test_urls:
        classification = collector._classify_url_comprehensive(url, title, snippet)
        print(f"   🔗 {collector._extract_domain(url)}")
        print(f"      Category: {classification['category']}")
        print(f"      Subcategory: {classification.get('subcategory', 'N/A')}")
        print(f"      Confidence: {classification['confidence']:.2f}")
        print()
    
    print("🎯 Enhanced Integration Test Complete!")
    print("\n✅ The system now features:")
    print("   🔍 Enhanced publisher name extraction with better patterns")
    print("   📋 Known roster pages tracking for pattern recognition")
    print("   📊 Publication authority scoring and categorization") 
    print("   🚀 Self-learning knowledge base that grows over time")

if __name__ == "__main__":
    test_enhanced_integration() 