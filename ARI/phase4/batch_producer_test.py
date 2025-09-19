#!/usr/bin/env python3
"""
Batch Producer Collection Test
Test the comprehensive Phase 4 system with 7 diverse producers
"""

import sys
import os
import time
from datetime import datetime
import sqlite3

# Add project root to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from safe_producer_collector import SafeProducerCollector

def run_batch_test():
    """Run batch test with 7 carefully selected producers"""
    
    # Producers from actual database - diverse mix of fame levels and online presence
    test_producers = [
        "Joey Moi",          # 26 songs - Country producer, good online presence
        "Charlie Handsome",  # 21 songs - Hip-hop producer, modern presence  
        "MIKE DEAN",         # 13 songs - Hip-hop producer, well documented
        "Julian Bunetta",    # 12 songs - Pop producer, solid online footprint
        "Jacob Kasher",      # 10 songs - Pop songwriter/producer
        "Blake Pendergrass", # 13 songs - Country songwriter, moderate presence
        "Ashley Gorley"      # 11 songs - Country songwriter, industry veteran
    ]
    
    print("🚀 PHASE 4 BATCH PRODUCER COLLECTION TEST")
    print("=" * 70)
    print(f"📊 Testing {len(test_producers)} diverse producers")
    print(f"🎯 Selected for: Fame, online presence, content diversity")
    print(f"🕒 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Initialize collector
    collector = SafeProducerCollector()
    
    # Track overall results
    batch_results = []
    batch_start = time.time()
    
    # Process each producer
    for i, producer in enumerate(test_producers, 1):
        print(f"\n{'='*50}")
        print(f"🎵 [{i}/{len(test_producers)}] PROCESSING: {producer}")
        print(f"{'='*50}")
        
        producer_start = time.time()
        
        try:
            result = collector.collect_and_extract_producer_data(producer)
            
            # Calculate processing time
            processing_time = time.time() - producer_start
            result['processing_time'] = processing_time
            result['success'] = True
            
            print(f"\n📊 RESULTS FOR {producer}:")
            print(f"   ✅ URLs collected: {result['urls_collected']}")
            print(f"   ✅ URLs processed: {result['urls_processed']}")  
            print(f"   ✅ AI summaries: {result['ai_summaries_found']}")
            print(f"   ✅ Text chunks: {result['text_chunks_stored']}")
            print(f"   ⏱️  Processing time: {processing_time:.1f}s")
            print(f"   ❌ Errors: {len(result['errors'])}")
            
            if result['errors']:
                print("   📝 Sample errors:")
                for error in result['errors'][:2]:
                    print(f"      - {error}")
            
        except Exception as e:
            print(f"❌ CRITICAL ERROR processing {producer}: {e}")
            result = {
                'producer_name': producer,
                'success': False,
                'error': str(e),
                'processing_time': time.time() - producer_start,
                'urls_collected': 0,
                'urls_processed': 0,
                'ai_summaries_found': 0,
                'text_chunks_stored': 0,
                'errors': [str(e)]
            }
        
        batch_results.append(result)
        
        print(f"✅ Completed {producer} in {result['processing_time']:.1f}s")
    
    # Generate comprehensive batch summary
    total_time = time.time() - batch_start
    generate_batch_summary(batch_results, total_time)
    
    return batch_results

def generate_batch_summary(results, total_time):
    """Generate comprehensive summary of batch results"""
    
    print(f"\n{'='*70}")
    print("🏆 BATCH COLLECTION SUMMARY")
    print(f"{'='*70}")
    
    successful = [r for r in results if r.get('success', False)]
    failed = [r for r in results if not r.get('success', False)]
    
    # Overall metrics
    total_urls = sum(r['urls_collected'] for r in successful)
    total_processed = sum(r['urls_processed'] for r in successful)
    total_summaries = sum(r['ai_summaries_found'] for r in successful)
    total_chunks = sum(r['text_chunks_stored'] for r in successful)
    
    print(f"📊 OVERALL RESULTS:")
    print(f"   🎵 Producers processed: {len(results)}")
    print(f"   ✅ Successful: {len(successful)}")
    print(f"   ❌ Failed: {len(failed)}")
    print(f"   🔗 Total URLs collected: {total_urls}")
    print(f"   📄 Total URLs processed: {total_processed}")
    print(f"   🤖 Total AI summaries: {total_summaries}")
    print(f"   📝 Total text chunks: {total_chunks}")
    print(f"   ⏱️  Total time: {total_time:.1f}s ({total_time/60:.1f}min)")
    print(f"   📈 Average per producer: {total_time/len(results):.1f}s")
    
    # Success rate
    success_rate = len(successful) / len(results) * 100
    print(f"   🎯 Success rate: {success_rate:.1f}%")
    
    # Individual producer results
    print(f"\n📋 INDIVIDUAL PRODUCER RESULTS:")
    for result in results:
        name = result.get('producer_name', 'Unknown')
        status = "✅" if result.get('success', False) else "❌"
        time_taken = result.get('processing_time', 0)
        urls = result.get('urls_collected', 0)
        
        print(f"   {status} {name:<20} URLs:{urls:<3} Time:{time_taken:.1f}s")
    
    # Check database impact
    check_database_growth()
    
    print(f"\n🚀 BATCH TEST COMPLETE!")
    if success_rate >= 80:
        print("🎉 EXCELLENT SUCCESS RATE - System performing well!")
    elif success_rate >= 60:
        print("✅ GOOD SUCCESS RATE - System working with minor issues")
    else:
        print("⚠️  NEEDS IMPROVEMENT - Several issues to address")

def check_database_growth():
    """Check how the database grew during the batch"""
    try:
        conn = sqlite3.connect('../data/music_industry_production.db')
        cursor = conn.cursor()
        
        # Count current records
        cursor.execute("SELECT COUNT(*) FROM producer_urls")
        url_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM discovered_publications")  
        pub_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM producer_ai_summaries")
        summary_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM producer_raw_content")
        content_count = cursor.fetchone()[0]
        
        print(f"\n📊 DATABASE IMPACT:")
        print(f"   🔗 URLs stored: {url_count}")
        print(f"   📰 Publications discovered: {pub_count}")
        print(f"   🤖 AI summaries: {summary_count}")
        print(f"   📄 Content pages: {content_count}")
        
        # Show newest publications discovered
        cursor.execute("""
            SELECT domain, confidence_score, discovery_date 
            FROM discovered_publications 
            ORDER BY discovery_date DESC 
            LIMIT 3
        """)
        new_pubs = cursor.fetchall()
        
        if new_pubs:
            print(f"   🆕 Recent publication discoveries:")
            for domain, confidence, date in new_pubs:
                print(f"      • {domain} (confidence: {confidence:.2f})")
        
        conn.close()
        
    except Exception as e:
        print(f"   ⚠️  Could not check database growth: {e}")

if __name__ == "__main__":
    print("🚀 Starting Phase 4 Batch Producer Test...")
    results = run_batch_test() 