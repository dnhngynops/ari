#!/usr/bin/env python3
"""
Batch Producer URL Test V2 - Fixed Version
Addresses database locking, browser crashes, and JSON serialization issues
"""

import os
import sys
import json
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
import threading
import queue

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

# Thread-safe result storage
results_lock = threading.Lock()
results_queue = queue.Queue()

def serialize_session_data(session_data):
    """Convert session_data to JSON-serializable format"""
    if not isinstance(session_data, dict):
        return session_data
    
    serialized = {}
    for key, value in session_data.items():
        if isinstance(value, set):
            serialized[key] = list(value)
        elif isinstance(value, dict):
            serialized[key] = serialize_session_data(value)
        elif isinstance(value, list):
            serialized[key] = [serialize_session_data(item) if isinstance(item, dict) else item for item in value]
        else:
            serialized[key] = value
    
    return serialized

def run_single_producer_safe(producer_name, result_queue):
    """Run URL collection for a single producer with better error handling"""
    print(f"🔍 Starting collection for: {producer_name}")
    
    try:
        # Use a unique database path for each producer to avoid locking
        db_path = f"../data/temp_producer_data_{producer_name.replace(' ', '_').lower()}.db"
        
        collector = ProducerURLCollector(db_path=db_path)
        session_data = collector.collect_urls_for_producer(producer_name)
        
        # Calculate total URLs collected
        total_urls = sum(len(urls) for urls in session_data['collected_urls'].values())
        
        # Serialize the session data to handle sets
        serialized_session_data = serialize_session_data(session_data)
        
        result = {
            'producer': producer_name,
            'success': True,
            'url_count': total_urls,
            'session_data': serialized_session_data,
            'timestamp': datetime.now().isoformat(),
            'database_path': db_path
        }
        
        # Validate the result
        if total_urls == 0 and len(session_data.get('errors', [])) > 0:
            result['success'] = False
            result['error'] = f"No URLs collected, {len(session_data['errors'])} search failures"
        
        print(f"✅ Completed {producer_name}: {total_urls} URLs found")
        result_queue.put(result)
        return result
        
    except Exception as e:
        error_msg = str(e)
        print(f"❌ Error with {producer_name}: {error_msg}")
        
        result = {
            'producer': producer_name,
            'success': False,
            'error': error_msg,
            'timestamp': datetime.now().isoformat()
        }
        result_queue.put(result)
        return result

def run_sequential_test(producers):
    """Run producers sequentially to avoid database conflicts"""
    print(f"🚀 SEQUENTIAL PRODUCER URL TEST")
    print(f"{'='*60}")
    print(f"📊 Testing {len(producers)} producers")
    print(f"🔄 Running sequentially to avoid database conflicts")
    print(f"🕒 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    results = {}
    start_time = time.time()
    
    # Process each producer sequentially
    for i, producer in enumerate(producers, 1):
        print(f"\n[{i}/{len(producers)}] Processing {producer}...")
        
        result = run_single_producer_safe(producer, results_queue)
        results[producer] = result
        
        # Small delay between producers to let system settle
        time.sleep(2)
    
    end_time = time.time()
    duration = end_time - start_time
    
    # Generate comprehensive report
    generate_batch_report(results, duration)
    
    # Save results to file
    save_results(results, duration)
    
    # Cleanup temporary databases
    cleanup_temp_databases(results)
    
    return results

def run_limited_parallel_test(producers, max_workers=2):
    """Run with limited parallelism and better error handling"""
    print(f"🚀 LIMITED PARALLEL PRODUCER URL TEST")
    print(f"{'='*60}")
    print(f"📊 Testing {len(producers)} producers")
    print(f"⚡ Max workers: {max_workers} (reduced for stability)")
    print(f"🕒 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    results = {}
    start_time = time.time()
    
    # Run producers in limited parallel batches
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        future_to_producer = {
            executor.submit(run_single_producer_safe, producer, results_queue): producer 
            for producer in producers
        }
        
        # Collect results as they complete
        for future in as_completed(future_to_producer):
            producer = future_to_producer[future]
            try:
                result = future.result()
                with results_lock:
                    results[producer] = result
            except Exception as e:
                print(f"❌ Thread error for {producer}: {e}")
                with results_lock:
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
    
    # Cleanup temporary databases
    cleanup_temp_databases(results)
    
    return results

def generate_batch_report(results, duration):
    """Generate a comprehensive batch report"""
    print(f"\n📊 BATCH TEST RESULTS")
    print(f"{'='*60}")
    print(f"🕒 Duration: {duration:.1f} seconds ({duration/60:.1f} minutes)")
    print()
    
    successful = [r for r in results.values() if r['success']]
    failed = [r for r in results.values() if not r['success']]
    
    print(f"✅ Successful: {len(successful)}/{len(results)}")
    print(f"❌ Failed: {len(failed)}/{len(results)}")
    print()
    
    if successful:
        print(f"🔗 URL COLLECTION SUMMARY:")
        print(f"{'Producer':<15} {'URLs':<6} {'Top Domain':<25} {'Quality'}")
        print(f"{'-'*15} {'-'*6} {'-'*25} {'-'*10}")
        
        total_urls = 0
        for result in sorted(successful, key=lambda x: x['url_count'], reverse=True):
            producer = result['producer']
            url_count = result['url_count']
            total_urls += url_count
            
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
                quality = "🟢 High" if url_count >= 15 else "🟡 Med" if url_count >= 8 else "🔴 Low"
                
                print(f"{producer:<15} {url_count:<6} {top_domain:<25} {quality}")
            else:
                print(f"{producer:<15} {url_count:<6} {'N/A':<25} {'🔴 None'}")
        
        print(f"\n📈 SUMMARY:")
        print(f"   Total URLs collected: {total_urls}")
        print(f"   Average per successful producer: {total_urls/len(successful):.1f}")
        
        # Domain analysis
        print(f"\n🌐 TOP DOMAINS:")
        all_domains = {}
        for result in successful:
            if result['url_count'] > 0:
                session_data = result['session_data']
                for category, urls in session_data['collected_urls'].items():
                    for url_data in urls:
                        from urllib.parse import urlparse
                        domain = urlparse(url_data['url']).netloc
                        all_domains[domain] = all_domains.get(domain, 0) + 1
        
        top_domains = sorted(all_domains.items(), key=lambda x: x[1], reverse=True)[:8]
        for domain, count in top_domains:
            print(f"   {domain}: {count} URLs")
        
        # Category analysis
        print(f"\n🏷️ URL CATEGORIES:")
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
            error = result.get('error', 'Unknown error')
            print(f"   {result['producer']}: {error}")

def save_results(results, duration):
    """Save results to JSON file with proper serialization"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"batch_producer_test_v2_{timestamp}.json"
    
    # Count successful vs failed
    successful_count = len([r for r in results.values() if r['success']])
    failed_count = len([r for r in results.values() if not r['success']])
    
    output_data = {
        'timestamp': datetime.now().isoformat(),
        'duration_seconds': duration,
        'duration_minutes': duration / 60,
        'total_producers': len(results),
        'successful': successful_count,
        'failed': failed_count,
        'success_rate': successful_count / len(results) if results else 0,
        'results': results
    }
    
    try:
        with open(filename, 'w') as f:
            json.dump(output_data, f, indent=2)
        
        print(f"\n💾 Results saved to: {filename}")
        print(f"📊 Success rate: {output_data['success_rate']:.1%}")
    except Exception as e:
        print(f"❌ Error saving results: {e}")

def cleanup_temp_databases(results):
    """Clean up temporary database files"""
    print(f"\n🧹 Cleaning up temporary files...")
    
    cleaned = 0
    for result in results.values():
        if result['success'] and 'database_path' in result:
            db_path = result['database_path']
            try:
                if os.path.exists(db_path):
                    os.remove(db_path)
                    cleaned += 1
            except Exception as e:
                print(f"   Warning: Could not remove {db_path}: {e}")
    
    print(f"   Cleaned up {cleaned} temporary database files")

def main():
    """Main function with options"""
    print("🎛️ BATCH PRODUCER URL COLLECTOR TEST V2")
    print("=" * 60)
    
    print("\nChoose test mode:")
    print("1. Sequential (safer, slower)")
    print("2. Limited parallel (faster, some risk)")
    print("3. Test with just 3 producers first")
    
    choice = input("\nEnter choice (1-3, default=1): ").strip() or "1"
    
    if choice == "3":
        # Test with just 3 successful producers first
        test_producers = ["Joey Moi", "MIKE DEAN", "Sounwave"]
        print(f"\n🧪 Testing with 3 known-good producers first...")
        results = run_sequential_test(test_producers)
    elif choice == "2":
        print(f"\n⚡ Running limited parallel test...")
        results = run_limited_parallel_test(TEST_PRODUCERS, max_workers=2)
    else:
        print(f"\n🔄 Running sequential test...")
        results = run_sequential_test(TEST_PRODUCERS)
    
    print(f"\n🎉 Batch test completed!")
    print(f"💡 Review the results above and in the saved JSON file")
    
    # Summary recommendation
    successful = len([r for r in results.values() if r['success']])
    if successful >= 7:
        print(f"🟢 Excellent results! Ready for production use.")
    elif successful >= 5:
        print(f"🟡 Good results, minor issues to address.")
    else:
        print(f"🔴 Issues detected, investigation needed.")

if __name__ == "__main__":
    main() 