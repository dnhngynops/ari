#!/usr/bin/env python3
"""
Batch Producer URL Test
Run producer URL collector for multiple producers and compare results
"""

import os
import sys
import json
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from phase4.producer_url_collector import ProducerURLCollector

# Our 10 most prolific producers
TEST_PRODUCERS = [
    "Joey Moi",
    "Charlie Handsome", 
    "Metro Boomin",
    "Julian Bunetta",
    "Dann Huff",
    "MIKE DEAN",
    "BandPlay",
    "Sounwave",
    "Ojivolta",
    "Wheezy"
]

def run_single_producer(producer_name):
    """Run URL collection for a single producer"""
    print(f"🔍 Starting collection for: {producer_name}")
    
    try:
        collector = ProducerURLCollector()
        session_data = collector.collect_urls_for_producer(producer_name)
        
        # Calculate total URLs collected
        total_urls = sum(len(urls) for urls in session_data['collected_urls'].values())
        
        print(f"✅ Completed {producer_name}: {total_urls} URLs found")
        return {
            'producer': producer_name,
            'success': True,
            'url_count': total_urls,
            'session_data': session_data,
            'timestamp': datetime.now().isoformat()
        }
        
    except Exception as e:
        print(f"❌ Error with {producer_name}: {e}")
        return {
            'producer': producer_name,
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }

def run_batch_test(producers, max_workers=3):
    """Run batch test for multiple producers"""
    print(f"🚀 BATCH PRODUCER URL TEST")
    print(f"{'='*60}")
    print(f"📊 Testing {len(producers)} producers")
    print(f"⚡ Max workers: {max_workers}")
    print(f"🕒 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    results = {}
    start_time = time.time()
    
    # Run producers in parallel with limited concurrency
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        future_to_producer = {
            executor.submit(run_single_producer, producer): producer 
            for producer in producers
        }
        
        # Collect results as they complete
        for future in as_completed(future_to_producer):
            producer = future_to_producer[future]
            try:
                result = future.result()
                results[producer] = result
            except Exception as e:
                print(f"❌ Thread error for {producer}: {e}")
                results[producer] = {
                    'producer': producer,
                    'success': False,
                    'error': f"Thread error: {e}",
                    'timestamp': datetime.now().isoformat()
                }
    
    end_time = time.time()
    duration = end_time - start_time
    
    # Generate comprehensive report
    generate_batch_report(results, duration)
    
    # Save results to file
    save_results(results, duration)
    
    return results

def generate_batch_report(results, duration):
    """Generate a comprehensive batch report"""
    print(f"\n📊 BATCH TEST RESULTS")
    print(f"{'='*60}")
    print(f"🕒 Duration: {duration:.1f} seconds")
    print()
    
    successful = [r for r in results.values() if r['success']]
    failed = [r for r in results.values() if not r['success']]
    
    print(f"✅ Successful: {len(successful)}/{len(results)}")
    print(f"❌ Failed: {len(failed)}/{len(results)}")
    print()
    
    if successful:
        print(f"🔗 URL COLLECTION SUMMARY:")
        print(f"{'Producer':<15} {'URLs':<6} {'Top Domain':<20} {'Quality'}")
        print(f"{'-'*15} {'-'*6} {'-'*20} {'-'*10}")
        
        for result in sorted(successful, key=lambda x: x['url_count'], reverse=True):
            producer = result['producer']
            url_count = result['url_count']
            
            if url_count > 0:
                # Analyze top domain from session data
                session_data = result['session_data']
                domains = {}
                for category, urls in session_data['collected_urls'].items():
                    for url_data in urls:
                        from urllib.parse import urlparse
                        domain = urlparse(url_data['url']).netloc
                        domains[domain] = domains.get(domain, 0) + 1
                
                top_domain = max(domains.items(), key=lambda x: x[1])[0] if domains else 'N/A'
                
                # Quality assessment
                quality = "🟢 High" if url_count >= 8 else "🟡 Med" if url_count >= 5 else "🔴 Low"
                
                print(f"{producer:<15} {url_count:<6} {top_domain:<20} {quality}")
            else:
                print(f"{producer:<15} {url_count:<6} {'N/A':<20} {'🔴 None'}")
        
        print()
        
        # Domain analysis
        print(f"🌐 DOMAIN ANALYSIS:")
        all_domains = {}
        for result in successful:
            if result['url_count'] > 0:
                session_data = result['session_data']
                for category, urls in session_data['collected_urls'].items():
                    for url_data in urls:
                        from urllib.parse import urlparse
                        domain = urlparse(url_data['url']).netloc
                        all_domains[domain] = all_domains.get(domain, 0) + 1
        
        top_domains = sorted(all_domains.items(), key=lambda x: x[1], reverse=True)[:5]
        for domain, count in top_domains:
            print(f"   {domain}: {count} URLs")
        
        print()
        
        # Category analysis (instead of URL type)
        print(f"🏷️ CATEGORY ANALYSIS:")
        all_categories = {}
        for result in successful:
            if result['url_count'] > 0:
                session_data = result['session_data']
                for category, urls in session_data['collected_urls'].items():
                    all_categories[category] = all_categories.get(category, 0) + len(urls)
        
        for category, count in sorted(all_categories.items(), key=lambda x: x[1], reverse=True):
            print(f"   {category}: {count} URLs")
    
    if failed:
        print(f"\n❌ FAILED PRODUCERS:")
        for result in failed:
            print(f"   {result['producer']}: {result['error']}")

def save_results(results, duration):
    """Save results to JSON file"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"batch_producer_test_{timestamp}.json"
    
    output_data = {
        'timestamp': datetime.now().isoformat(),
        'duration_seconds': duration,
        'total_producers': len(results),
        'successful': len([r for r in results.values() if r['success']]),
        'failed': len([r for r in results.values() if not r['success']]),
        'results': results
    }
    
    with open(filename, 'w') as f:
        json.dump(output_data, f, indent=2)
    
    print(f"💾 Results saved to: {filename}")

def main():
    """Main function"""
    print("🎛️ BATCH PRODUCER URL COLLECTOR TEST")
    print("=" * 60)
    
    # Configuration
    max_workers = 3  # Parallel workers (be respectful to search engines)
    
    # Run batch test
    results = run_batch_test(TEST_PRODUCERS, max_workers=max_workers)
    
    print(f"\n🎉 Batch test completed!")
    print(f"💡 Review the results above and in the saved JSON file")
    print(f"🔄 Run again with different parameters if needed")

if __name__ == "__main__":
    main() 