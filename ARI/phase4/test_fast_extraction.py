#!/usr/bin/env python3

import sqlite3
import logging
import time
import json
from datetime import datetime
import sys
import os

# Setup paths
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from fast_producer_extractor import FastProducerExtractor

def setup_logging():
    """Setup logging for the test"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    return logging.getLogger(__name__)

def load_producer_urls_from_db(db_path, producer_names=None, limit_per_producer=None):
    """Load URLs for producers from database with smart prioritization"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Base query
    query = """
    SELECT producer_name, url, url_category, title, snippet, capture_date
    FROM producer_urls 
    WHERE active = 1
    """
    
    params = []
    if producer_names:
        placeholders = ','.join('?' * len(producer_names))
        query += f" AND producer_name IN ({placeholders})"
        params.extend(producer_names)
    
    query += " ORDER BY producer_name, capture_date DESC"
    
    cursor.execute(query, params)
    results = cursor.fetchall()
    conn.close()
    
    # Smart URL prioritization by category value
    url_category_priority = {
        'wikipedia': 1,        # Highest priority - most reliable
        'roster_pages': 2,     # Publisher rosters
        'credit_source': 3,    # Genius, Discogs, etc.
        'publication': 4,      # Music industry publications
        'social_media': 5      # Lowest priority
    }
    
    # Organize by producer
    producers_urls = {}
    for row in results:
        producer_name, url, url_category, title, snippet, capture_date = row
        
        if producer_name not in producers_urls:
            producers_urls[producer_name] = []
            
        producers_urls[producer_name].append({
            'url': url,
            'url_category': url_category,
            'title': title or '',
            'snippet': snippet or '',
            'capture_date': capture_date,
            'priority': url_category_priority.get(url_category, 6)
        })
    
    # Smart selection for each producer
    if limit_per_producer:
        for producer_name in producers_urls:
            urls = producers_urls[producer_name]
            
            # Sort by priority first, then by date
            urls.sort(key=lambda x: (x['priority'], x['capture_date']), reverse=False)
            
            # Take top URLs by priority, ensuring we get high-value sources
            selected_urls = []
            
            # Strategy: Take best from each category first, then fill remaining slots
            by_category = {}
            for url in urls:
                category = url['url_category']
                if category not in by_category:
                    by_category[category] = []
                by_category[category].append(url)
            
            # Take at least 1 from each high-priority category if available
            for category in ['wikipedia', 'roster_pages', 'credit_source']:
                if category in by_category and len(selected_urls) < limit_per_producer:
                    selected_urls.append(by_category[category][0])
            
            # Fill remaining slots with best remaining URLs
            remaining_urls = [url for url in urls if url not in selected_urls]
            needed = limit_per_producer - len(selected_urls)
            selected_urls.extend(remaining_urls[:needed])
            
            # Remove priority field before returning
            for url in selected_urls:
                del url['priority']
            
            producers_urls[producer_name] = selected_urls
    else:
        # Remove priority field if no limit
        for producer_name in producers_urls:
            for url in producers_urls[producer_name]:
                del url['priority']
    
    return producers_urls

def test_fast_extraction():
    """Test the fast extraction system"""
    logger = setup_logging()
    
    print("🚀 TESTING FAST PRODUCER EXTRACTION")
    print("=" * 60)
    
    # Database path
    db_path = '/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db'
    
    # Load URLs for our batch test producers
    batch_producers = ['Joey Moi', 'Charlie Handsome', 'MIKE DEAN', 'Julian Bunetta', 
                      'Jacob Kasher', 'Blake Pendergrass', 'Ashley Gorley']
    
    logger.info("Loading URLs from database...")
    start_time = time.time()
    
    producers_urls = load_producer_urls_from_db(
        db_path, 
        producer_names=batch_producers,
        limit_per_producer=10  # Limit for faster testing
    )
    
    load_time = time.time() - start_time
    logger.info(f"Loaded URLs for {len(producers_urls)} producers in {load_time:.2f}s")
    
    # Show what we loaded
    print("\n📊 LOADED DATA:")
    total_urls = 0
    for producer, urls in producers_urls.items():
        print(f"   • {producer}: {len(urls)} URLs")
        total_urls += len(urls)
    print(f"   • Total URLs: {total_urls}")
    
    # Initialize the fast extractor
    print("\n⚡ INITIALIZING FAST EXTRACTOR...")
    extractor = FastProducerExtractor()
    
    # Run extraction
    print("\n🎯 RUNNING FAST EXTRACTION...")
    extraction_start = time.time()
    
    results = extractor.extract_batch(producers_urls)
    
    extraction_time = time.time() - extraction_start
    total_time = time.time() - start_time
    
    # Display results
    print(f"\n✅ EXTRACTION COMPLETE!")
    print(f"⏱️  Total time: {total_time:.2f}s ({extraction_time:.2f}s extraction)")
    print(f"📈 Speed: {total_urls/extraction_time:.1f} URLs/second")
    
    print("\n" + "=" * 60)
    print("🎵 COMPREHENSIVE IDENTITY EXTRACTION RESULTS:")
    print("=" * 60)
    
    successful_extractions = {
        'real_name': 0, 'publisher': 0, 'stage_names': 0, 
        'also_known_as': 0, 'nicknames': 0, 'group_memberships': 0, 'legal_name': 0
    }
    
    for producer_name, data in results.items():
        print(f"\n🎹 {producer_name.upper()}:")
        print("-" * 50)
        
        # Real name
        if data['real_name']:
            real_name = data['real_name']
            print(f"   👤 REAL NAME: {real_name['value']}")
            print(f"      📊 Confidence: {real_name['confidence']:.2f}")
            print(f"      🔗 Source: {real_name['source'][:80]}...")
            successful_extractions['real_name'] += 1
        else:
            print("   👤 REAL NAME: Not found")
        
        # Publisher
        if data['publisher']:
            publisher = data['publisher']
            print(f"   🏢 PUBLISHER: {publisher['value']}")
            print(f"      📊 Confidence: {publisher['confidence']:.2f}")
            print(f"      🔗 Source: {publisher['source'][:80]}...")
            successful_extractions['publisher'] += 1
        else:
            print("   🏢 PUBLISHER: Not found")
        
        # Stage Names/Aliases
        if data['stage_names']:
            print(f"   🎭 STAGE NAMES ({len(data['stage_names'])}):")
            for i, stage_name in enumerate(data['stage_names'][:3], 1):  # Show top 3
                print(f"      {i}. {stage_name['value']} (confidence: {stage_name['confidence']:.2f})")
            if len(data['stage_names']) > 3:
                print(f"      ... and {len(data['stage_names']) - 3} more")
            successful_extractions['stage_names'] += 1
        else:
            print("   🎭 STAGE NAMES: None found")
        
        # Also Known As
        if data['also_known_as']:
            print(f"   🔀 ALSO KNOWN AS ({len(data['also_known_as'])}):")
            for i, aka in enumerate(data['also_known_as'][:3], 1):  # Show top 3
                print(f"      {i}. {aka['value']} (confidence: {aka['confidence']:.2f})")
            if len(data['also_known_as']) > 3:
                print(f"      ... and {len(data['also_known_as']) - 3} more")
            successful_extractions['also_known_as'] += 1
        else:
            print("   🔀 ALSO KNOWN AS: None found")
        
        # Nicknames
        if data['nicknames']:
            print(f"   💬 NICKNAMES ({len(data['nicknames'])}):")
            for i, nickname in enumerate(data['nicknames'][:3], 1):  # Show top 3
                print(f"      {i}. {nickname['value']} (confidence: {nickname['confidence']:.2f})")
            if len(data['nicknames']) > 3:
                print(f"      ... and {len(data['nicknames']) - 3} more")
            successful_extractions['nicknames'] += 1
        else:
            print("   💬 NICKNAMES: None found")
        
        # Group Memberships
        if data['group_memberships']:
            print(f"   👥 GROUPS/DUOS ({len(data['group_memberships'])}):")
            for i, group in enumerate(data['group_memberships'][:3], 1):  # Show top 3
                print(f"      {i}. {group['value']} (confidence: {group['confidence']:.2f})")
            if len(data['group_memberships']) > 3:
                print(f"      ... and {len(data['group_memberships']) - 3} more")
            successful_extractions['group_memberships'] += 1
        else:
            print("   👥 GROUPS/DUOS: None found")
        
        # Legal Name
        if data['legal_name']:
            legal_name = data['legal_name']
            print(f"   ⚖️  LEGAL NAME: {legal_name['value']}")
            print(f"      📊 Confidence: {legal_name['confidence']:.2f}")
            print(f"      🔗 Source: {legal_name['source'][:80]}...")
            successful_extractions['legal_name'] += 1
        else:
            print("   ⚖️  LEGAL NAME: Not found")
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 COMPREHENSIVE EXTRACTION SUMMARY:")
    print("=" * 60)
    print(f"🎵 Producers processed: {len(results)}")
    print(f"📍 URLs analyzed: {total_urls}")
    print(f"⏱️  Processing time: {extraction_time:.2f}s")
    print(f"📈 Speed: {total_urls/extraction_time:.1f} URLs/second")
    print()
    print("🎯 SUCCESS RATES:")
    print(f"   👤 Real names: {successful_extractions['real_name']}/{len(results)} ({successful_extractions['real_name']/len(results)*100:.1f}%)")
    print(f"   🏢 Publishers: {successful_extractions['publisher']}/{len(results)} ({successful_extractions['publisher']/len(results)*100:.1f}%)")
    print(f"   🎭 Stage names: {successful_extractions['stage_names']}/{len(results)} ({successful_extractions['stage_names']/len(results)*100:.1f}%)")
    print(f"   🔀 Also known as: {successful_extractions['also_known_as']}/{len(results)} ({successful_extractions['also_known_as']/len(results)*100:.1f}%)")
    print(f"   💬 Nicknames: {successful_extractions['nicknames']}/{len(results)} ({successful_extractions['nicknames']/len(results)*100:.1f}%)")
    print(f"   👥 Group memberships: {successful_extractions['group_memberships']}/{len(results)} ({successful_extractions['group_memberships']/len(results)*100:.1f}%)")
    print(f"   ⚖️  Legal names: {successful_extractions['legal_name']}/{len(results)} ({successful_extractions['legal_name']/len(results)*100:.1f}%)")
    
    # Speed comparison
    old_speed = 7.4 * 60  # 7.4 minutes per producer from batch test
    new_speed = extraction_time / len(results)
    speedup = old_speed / new_speed
    
    print(f"\n🚀 SPEED COMPARISON:")
    print(f"   Old system: {old_speed:.1f}s per producer")
    print(f"   New system: {new_speed:.1f}s per producer") 
    print(f"   🔥 Speedup: {speedup:.1f}x faster!")
    
    return results

def test_individual_producer(producer_name):
    """Test extraction for a single producer with detailed output"""
    logger = setup_logging()
    db_path = '/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db'
    
    print(f"🔍 DETAILED ANALYSIS: {producer_name}")
    print("=" * 60)
    
    # Load URLs for this producer
    producers_urls = load_producer_urls_from_db(db_path, [producer_name])
    
    if producer_name not in producers_urls:
        print(f"❌ No URLs found for {producer_name}")
        return
    
    urls_data = producers_urls[producer_name]
    print(f"📊 Analyzing {len(urls_data)} URLs...")
    
    # Show the URLs we're analyzing
    print("\n🔗 URLs TO ANALYZE:")
    for i, url_data in enumerate(urls_data[:5], 1):  # Show first 5
        print(f"   {i}. {url_data['url_category']}: {url_data.get('title', 'No title')}")
        print(f"      → {url_data['url'][:80]}...")
    
    if len(urls_data) > 5:
        print(f"   ... and {len(urls_data) - 5} more URLs")
    
    # Run extraction
    extractor = FastProducerExtractor()
    start_time = time.time()
    result = extractor.extract_from_urls(producer_name, urls_data)
    extraction_time = time.time() - start_time
    
    print(f"\n⏱️  Extraction completed in {extraction_time:.3f}s")
    print(f"📈 Speed: {len(urls_data)/extraction_time:.1f} URLs/second")
    
    # Detailed results
    print(f"\n🎯 COMPREHENSIVE IDENTITY PROFILE:")
    print("=" * 50)
    
    if result['real_name']:
        rn = result['real_name']
        print(f"👤 REAL NAME: {rn['value']}")
        print(f"   📊 Confidence: {rn['confidence']:.2f}")
        print(f"   🔗 Source: {rn['source']}")
        print(f"   🌐 URL: {rn['url']}")
    else:
        print("👤 REAL NAME: Not found")
    
    print()
    
    if result['publisher']:
        pub = result['publisher']
        print(f"🏢 PUBLISHER: {pub['value']}")
        print(f"   📊 Confidence: {pub['confidence']:.2f}")
        print(f"   🔗 Source: {pub['source']}")
        print(f"   🌐 URL: {pub['url']}")
    else:
        print("🏢 PUBLISHER: Not found")
    
    print()
    
    # Stage Names
    if result['stage_names']:
        print(f"🎭 STAGE NAMES ({len(result['stage_names'])}):")
        for i, stage_name in enumerate(result['stage_names'], 1):
            print(f"   {i}. {stage_name['value']} (confidence: {stage_name['confidence']:.2f})")
            print(f"      🔗 Source: {stage_name['source']}")
    else:
        print("🎭 STAGE NAMES: None found")
    
    print()
    
    # Also Known As
    if result['also_known_as']:
        print(f"🔀 ALSO KNOWN AS ({len(result['also_known_as'])}):")
        for i, aka in enumerate(result['also_known_as'], 1):
            print(f"   {i}. {aka['value']} (confidence: {aka['confidence']:.2f})")
            print(f"      🔗 Source: {aka['source']}")
    else:
        print("🔀 ALSO KNOWN AS: None found")
    
    print()
    
    # Nicknames
    if result['nicknames']:
        print(f"💬 NICKNAMES ({len(result['nicknames'])}):")
        for i, nickname in enumerate(result['nicknames'], 1):
            print(f"   {i}. {nickname['value']} (confidence: {nickname['confidence']:.2f})")
            print(f"      🔗 Source: {nickname['source']}")
    else:
        print("💬 NICKNAMES: None found")
    
    print()
    
    # Group Memberships
    if result['group_memberships']:
        print(f"👥 GROUPS/DUOS ({len(result['group_memberships'])}):")
        for i, group in enumerate(result['group_memberships'], 1):
            print(f"   {i}. {group['value']} (confidence: {group['confidence']:.2f})")
            print(f"      🔗 Source: {group['source']}")
    else:
        print("👥 GROUPS/DUOS: None found")
    
    print()
    
    # Legal Name
    if result['legal_name']:
        ln = result['legal_name']
        print(f"⚖️  LEGAL NAME: {ln['value']}")
        print(f"   📊 Confidence: {ln['confidence']:.2f}")
        print(f"   🔗 Source: {ln['source']}")
        print(f"   🌐 URL: {ln.get('url', 'N/A')}")
    else:
        print("⚖️  LEGAL NAME: Not found")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Test individual producer
        producer_name = ' '.join(sys.argv[1:])
        test_individual_producer(producer_name)
    else:
        # Test all producers
        test_fast_extraction() 