#!/usr/bin/env python3
"""
Integration Script: Enhanced Discovery System
============================================

Integrates enhanced discovery capabilities into SafeProducerCollector:
1. Better publisher name extraction
2. Known roster pages tracking
3. Publication categorization
4. Organized knowledge base growth
"""

import sqlite3
import sys
import os
from datetime import datetime

# Add project paths
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)
sys.path.insert(0, current_dir)

from enhance_discovery_system import EnhancedDiscoverySystem

def integrate_enhanced_discovery():
    """Integrate enhanced discovery system into existing collector"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("🔄 Integrating Enhanced Discovery System")
    print("=" * 50)
    
    # Create enhanced discovery system
    discovery_system = EnhancedDiscoverySystem(db_path)
    
    print("\n✅ Enhanced discovery tables created")
    print("✅ Improved publisher extraction patterns ready")
    print("✅ Publication categorization system ready")
    print("✅ Known roster pages tracking ready")
    
    # Show integration points needed
    print("\n🔗 Integration Points for SafeProducerCollector:")
    print("   1. Replace _detect_publisher_from_roster() with enhanced extraction")
    print("   2. Add roster page tracking in _is_roster_page()")
    print("   3. Add publication categorization in _add_discovered_publication()")
    print("   4. Update database schema with new tables")
    
    # Show stats
    stats = discovery_system.get_discovery_stats()
    print(f"\n📊 Current Discovery Database Stats:")
    print(f"   📰 Publications: {stats['publications']['total']} total")
    print(f"   📰 Verification Rate: {stats['publications']['verification_rate']:.1f}%")
    print(f"   🏢 Publishers: {stats['publishers']['discovered_this_month']} this month")
    print(f"   📋 Roster Pages: {stats['roster_pages']['known_pages']} tracked")
    
    return discovery_system

def demo_enhanced_extraction():
    """Demonstrate enhanced publisher extraction"""
    discovery_system = integrate_enhanced_discovery()
    
    print("\n🧪 Testing Enhanced Publisher Extraction:")
    print("-" * 50)
    
    # Test cases from our actual data
    test_cases = [
        {
            "url": "https://musicrow.com/2023/08/sheltered-music-dann-huff-sign-ben-daniel/",
            "title": "Sheltered Music, Dann Huff Sign Ben Daniel", 
            "snippet": "Sheltered Music and Dann Huff have signed songwriter/producer Ben Daniel"
        },
        {
            "url": "https://variety.com/2024/music/news/cardi-b-beatmaker-swanqo-giant-music/",
            "title": "Cardi B Beatmaker SwanQo Is First Signing to Giant Music Publishing",
            "snippet": "Giant Music Publishing announces their first signing"
        },
        {
            "url": "https://concord.com/publishing-roster/joey-moi/",
            "title": "Joey Moi - Music Publishing",
            "snippet": "Joey Moi profile at Concord Music Publishing"
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n🧪 Test Case {i}:")
        print(f"   URL: {test['url'][:60]}...")
        print(f"   Title: {test['title']}")
        
        result = discovery_system.extract_publisher_name_enhanced(
            test['url'], test['title'], test['snippet']
        )
        
        if result:
            print(f"   ✅ Publisher: {result['name']}")
            print(f"   📊 Confidence: {result['confidence']:.2f}")
            print(f"   🏷️  Type: {result['type']}")
            if len(result['all_candidates']) > 1:
                print(f"   🔍 Other candidates: {result['all_candidates']}")
        else:
            print(f"   ❌ No publisher detected")

if __name__ == "__main__":
    demo_enhanced_extraction() 