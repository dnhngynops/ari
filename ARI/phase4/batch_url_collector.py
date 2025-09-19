#!/usr/bin/env python3

"""
Batch URL Collector for 100 Producers
=====================================

Fast URL-only collection for large producer batches.
This script collects URLs without text extraction for speed.

Usage:
    python batch_url_collector.py --count 100
    python batch_url_collector.py --producers "Producer1,Producer2,Producer3"
    python batch_url_collector.py --from-file producers.txt
"""

import sqlite3
import logging
import time
import argparse
import json
from datetime import datetime
from typing import List, Dict
import sys
import os

# Add project paths
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)
sys.path.insert(0, current_dir)

from safe_producer_collector import SafeProducerCollector

class BatchURLCollector:
    """Batch URL collection for multiple producers"""
    
    def __init__(self, db_path: str = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"):
        self.db_path = db_path
        self.setup_logging()
        self.collector = SafeProducerCollector(db_path)
        
    def setup_logging(self):
        """Setup batch logging"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = f"batch_url_collection_{timestamp}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"📝 Logging to: {log_file}")
    
    def get_producers_from_database(self, count: int = 100, exclude_with_urls: bool = True) -> List[str]:
        """Get producer names from database for batch processing"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                if exclude_with_urls:
                    # Get producers that don't already have URLs collected
                    query = """
                    SELECT DISTINCT p.name 
                    FROM producers p
                    LEFT JOIN producer_urls pu ON p.name = pu.producer_name
                    WHERE pu.producer_name IS NULL
                    ORDER BY p.name
                    LIMIT ?
                    """
                else:
                    # Get all producers
                    query = "SELECT name FROM producers ORDER BY name LIMIT ?"
                
                cursor.execute(query, (count,))
                producers = [row[0] for row in cursor.fetchall()]
                
                self.logger.info(f"📊 Found {len(producers)} producers for URL collection")
                return producers
                
        except Exception as e:
            self.logger.error(f"Error getting producers from database: {e}")
            return []
    
    def get_producers_from_file(self, file_path: str) -> List[str]:
        """Load producer names from file"""
        try:
            with open(file_path, 'r') as f:
                producers = [line.strip() for line in f if line.strip()]
            self.logger.info(f"📁 Loaded {len(producers)} producers from {file_path}")
            return producers
        except Exception as e:
            self.logger.error(f"Error loading producers from file: {e}")
            return []
    
    def run_batch_collection(self, producer_names: List[str]) -> Dict:
        """Run batch URL collection for multiple producers"""
        batch_start = time.time()
        
        batch_summary = {
            'total_producers': len(producer_names),
            'successful': 0,
            'failed': 0,
            'total_urls_collected': 0,
            'total_urls_stored': 0,
            'total_ai_summaries': 0,
            'results': [],
            'errors': []
        }
        
        self.logger.info(f"🚀 Starting batch URL collection for {len(producer_names)} producers")
        
        for i, producer_name in enumerate(producer_names, 1):
            try:
                print(f"\n{'='*60}")
                print(f"🎵 [{i}/{len(producer_names)}] COLLECTING: {producer_name}")
                print(f"{'='*60}")
                
                # Run fast URL-only collection
                producer_start = time.time()
                result = self.collector.collect_urls_only(producer_name)
                producer_duration = time.time() - producer_start
                
                # Update batch summary
                if result['urls_stored'] > 0:
                    batch_summary['successful'] += 1
                    status = "✅ Success"
                else:
                    batch_summary['failed'] += 1
                    status = "⚠️ No URLs"
                
                batch_summary['total_urls_collected'] += result['urls_collected']
                batch_summary['total_urls_stored'] += result['urls_stored']
                batch_summary['total_ai_summaries'] += result['ai_summaries_found']
                
                # Store individual result
                producer_result = {
                    'producer_name': producer_name,
                    'urls_collected': result['urls_collected'],
                    'urls_stored': result['urls_stored'],
                    'ai_summaries': result['ai_summaries_found'],
                    'duration': producer_duration,
                    'errors': len(result['errors']),
                    'status': status
                }
                batch_summary['results'].append(producer_result)
                
                # Progress report
                print(f"📊 RESULTS FOR {producer_name}:")
                print(f"   ✅ URLs collected: {result['urls_collected']}")
                print(f"   ✅ URLs stored: {result['urls_stored']}")
                print(f"   ✅ AI summaries: {result['ai_summaries_found']}")
                print(f"   ⏱️  Duration: {producer_duration:.1f}s")
                print(f"   ❌ Errors: {len(result['errors'])}")
                
                if result['errors']:
                    batch_summary['errors'].extend(result['errors'])
                
                # Small delay between producers to be respectful
                time.sleep(1)
                
            except Exception as e:
                error_msg = f"Batch error for {producer_name}: {e}"
                self.logger.error(error_msg)
                batch_summary['failed'] += 1
                batch_summary['errors'].append(error_msg)
        
        # Final batch summary
        batch_duration = time.time() - batch_start
        batch_summary['total_duration'] = batch_duration
        batch_summary['avg_per_producer'] = batch_duration / len(producer_names)
        
        self.print_batch_summary(batch_summary)
        self.save_batch_summary(batch_summary)
        
        return batch_summary
    
    def print_batch_summary(self, batch_summary: Dict):
        """Print comprehensive batch summary"""
        print(f"\n{'='*70}")
        print("🏆 BATCH URL COLLECTION SUMMARY")
        print(f"{'='*70}")
        
        print(f"📊 OVERALL RESULTS:")
        print(f"   🎵 Producers processed: {batch_summary['total_producers']}")
        print(f"   ✅ Successful: {batch_summary['successful']}")
        print(f"   ❌ Failed: {batch_summary['failed']}")
        print(f"   🔗 Total URLs collected: {batch_summary['total_urls_collected']}")
        print(f"   💾 Total URLs stored: {batch_summary['total_urls_stored']}")
        print(f"   🤖 Total AI summaries: {batch_summary['total_ai_summaries']}")
        
        print(f"\n⏱️  TIMING:")
        print(f"   📈 Total time: {batch_summary['total_duration']:.1f}s ({batch_summary['total_duration']/60:.1f}min)")
        print(f"   📈 Average per producer: {batch_summary['avg_per_producer']:.1f}s")
        print(f"   📈 Success rate: {batch_summary['successful']/batch_summary['total_producers']*100:.1f}%")
        
        if batch_summary['total_urls_stored'] > 0:
            print(f"   📈 URLs per minute: {batch_summary['total_urls_stored']/(batch_summary['total_duration']/60):.1f}")
        
        # Top performers
        top_results = sorted(batch_summary['results'], key=lambda x: x['urls_stored'], reverse=True)[:5]
        print(f"\n🏅 TOP 5 URL COLLECTORS:")
        for i, result in enumerate(top_results, 1):
            print(f"   {i}. {result['producer_name']}: {result['urls_stored']} URLs in {result['duration']:.1f}s")
        
        if batch_summary['errors']:
            print(f"\n❌ ERRORS ENCOUNTERED: {len(batch_summary['errors'])}")
            for error in batch_summary['errors'][:5]:  # Show first 5 errors
                print(f"   • {error}")
            if len(batch_summary['errors']) > 5:
                print(f"   ... and {len(batch_summary['errors']) - 5} more errors")
    
    def save_batch_summary(self, batch_summary: Dict):
        """Save batch summary to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        summary_file = f"batch_url_summary_{timestamp}.json"
        
        try:
            with open(summary_file, 'w') as f:
                json.dump(batch_summary, f, indent=2, default=str)
            self.logger.info(f"💾 Batch summary saved to: {summary_file}")
        except Exception as e:
            self.logger.error(f"Error saving batch summary: {e}")

def main():
    parser = argparse.ArgumentParser(description="Batch URL collection for producers")
    parser.add_argument("--count", type=int, default=100, help="Number of producers to process")
    parser.add_argument("--producers", type=str, help="Comma-separated list of producer names")
    parser.add_argument("--from-file", type=str, help="File containing producer names (one per line)")
    parser.add_argument("--include-existing", action="store_true", help="Include producers that already have URLs")
    
    args = parser.parse_args()
    
    collector = BatchURLCollector()
    
    # Determine producer list
    if args.producers:
        producer_names = [name.strip() for name in args.producers.split(",")]
    elif args.from_file:
        producer_names = collector.get_producers_from_file(args.from_file)
    else:
        producer_names = collector.get_producers_from_database(
            count=args.count, 
            exclude_with_urls=not args.include_existing
        )
    
    if not producer_names:
        print("❌ No producers found to process")
        return
    
    # Run batch collection
    collector.run_batch_collection(producer_names)

if __name__ == "__main__":
    main() 