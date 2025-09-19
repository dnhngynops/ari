#!/usr/bin/env python3
"""
Batch Targeted URL Collector
===========================

Runs the targeted URL collection system on a batch of producers
and generates comprehensive summary reports for manual review
and accuracy verification.

Features:
- Batch processing with progress tracking
- Detailed URL summary logs
- Quality metrics and statistics
- Easy manual verification format
"""

import sqlite3
import time
import json
from datetime import datetime
from typing import List, Dict
from collections import defaultdict, Counter

from targeted_producer_collector import TargetedProducerCollector

class BatchTargetedCollector:
    """Batch processor for targeted URL collection with comprehensive logging"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.collector = TargetedProducerCollector(db_path)
        self.batch_results = []
        
    def get_producer_sample(self, limit: int = 10) -> List[str]:
        """Get a sample of producers for testing"""
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Get producers that haven't been processed with targeted collection yet
            cursor.execute("""
                SELECT DISTINCT producer_name 
                FROM producer_urls 
                WHERE producer_name NOT IN (
                    SELECT DISTINCT producer_name 
                    FROM producer_urls_targeted
                )
                ORDER BY producer_name
                LIMIT ?
            """, (limit,))
            
            producers = [row[0] for row in cursor.fetchall()]
            
        if not producers:
            # Fallback: get any producers
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor() 
                cursor.execute("""
                    SELECT DISTINCT producer_name 
                    FROM producer_urls 
                    ORDER BY producer_name
                    LIMIT ?
                """, (limit,))
                producers = [row[0] for row in cursor.fetchall()]
                
        return producers
    
    def run_batch_collection(self, producer_names: List[str] = None, batch_size: int = 10) -> Dict:
        """
        Run targeted collection on a batch of producers
        
        Args:
            producer_names: Specific producers to process (optional)
            batch_size: Number of producers if producer_names not provided
            
        Returns:
            Dict with batch results and summary
        """
        
        # Get producers to process
        if not producer_names:
            producer_names = self.get_producer_sample(batch_size)
            
        if not producer_names:
            return {
                'success': False,
                'error': 'No producers found for batch processing'
            }
        
        print(f"🚀 STARTING BATCH TARGETED COLLECTION")
        print(f"📊 Processing {len(producer_names)} producers")
        print(f"🎯 Target: 10-14 URLs per producer")
        print("=" * 70)
        
        batch_start_time = time.time()
        batch_stats = {
            'total_producers': len(producer_names),
            'successful': 0,
            'failed': 0,
            'total_urls': 0,
            'avg_urls_per_producer': 0,
            'avg_quality_score': 0,
            'avg_collection_time': 0,
            'category_distribution': defaultdict(int)
        }
        
        self.batch_results = []
        
        # Process each producer
        for i, producer_name in enumerate(producer_names, 1):
            print(f"\n{i}/{len(producer_names)} 🎵 Processing: {producer_name}")
            print("-" * 50)
            
            try:
                # Run targeted collection
                result = self.collector.collect_producer_urls(producer_name)
                
                if result['success']:
                    batch_stats['successful'] += 1
                    batch_stats['total_urls'] += result['total_urls']
                    
                    # Track category distribution
                    for category, count in result['categories'].items():
                        batch_stats['category_distribution'][category] += count
                    
                    print(f"✅ Collected {result['total_urls']} URLs")
                    print(f"📊 Categories: {result['categories']}")
                    print(f"🎯 Quality: {result['quality_score']:.2f}")
                    
                else:
                    batch_stats['failed'] += 1
                    print(f"❌ Failed: {result.get('error', 'Unknown error')}")
                
                self.batch_results.append(result)
                
            except Exception as e:
                batch_stats['failed'] += 1
                error_result = {
                    'success': False,
                    'producer_name': producer_name,
                    'error': str(e),
                    'collection_time': 0
                }
                self.batch_results.append(error_result)
                print(f"❌ Exception: {str(e)}")
            
            # Brief pause between producers
            if i < len(producer_names):
                time.sleep(2)
        
        # Calculate final statistics
        successful_results = [r for r in self.batch_results if r['success']]
        if successful_results:
            batch_stats['avg_urls_per_producer'] = batch_stats['total_urls'] / len(successful_results)
            batch_stats['avg_quality_score'] = sum(r['quality_score'] for r in successful_results) / len(successful_results)
            batch_stats['avg_collection_time'] = sum(r['collection_time'] for r in successful_results) / len(successful_results)
        
        batch_stats['total_time'] = time.time() - batch_start_time
        
        # Generate comprehensive summary report
        summary_file = self.generate_batch_summary_report(batch_stats)
        
        print(f"\n🎉 BATCH COLLECTION COMPLETE!")
        print(f"✅ Successful: {batch_stats['successful']}/{batch_stats['total_producers']}")
        print(f"📊 Total URLs: {batch_stats['total_urls']}")
        print(f"🎯 Avg URLs per producer: {batch_stats['avg_urls_per_producer']:.1f}")
        print(f"⏱️  Total time: {batch_stats['total_time']:.1f}s")
        print(f"📋 Summary report: {summary_file}")
        
        return {
            'success': True,
            'batch_stats': batch_stats,
            'results': self.batch_results,
            'summary_report': summary_file
        }
    
    def generate_batch_summary_report(self, batch_stats: Dict) -> str:
        """Generate comprehensive summary report for manual review"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"batch_targeted_summary_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("🎯 TARGETED URL COLLECTION - BATCH SUMMARY REPORT\n")
            f.write("=" * 80 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Batch ID: {timestamp}\n\n")
            
            # Batch Statistics
            f.write("📊 BATCH STATISTICS\n")
            f.write("-" * 40 + "\n")
            f.write(f"Total Producers: {batch_stats['total_producers']}\n")
            f.write(f"Successful: {batch_stats['successful']}\n")
            f.write(f"Failed: {batch_stats['failed']}\n")
            f.write(f"Success Rate: {(batch_stats['successful']/batch_stats['total_producers']*100):.1f}%\n\n")
            
            f.write(f"Total URLs Collected: {batch_stats['total_urls']}\n")
            f.write(f"Average URLs per Producer: {batch_stats['avg_urls_per_producer']:.1f}\n")
            f.write(f"Average Quality Score: {batch_stats['avg_quality_score']:.2f}\n")
            f.write(f"Average Collection Time: {batch_stats['avg_collection_time']:.1f}s\n")
            f.write(f"Total Batch Time: {batch_stats['total_time']:.1f}s\n\n")
            
            # Category Distribution
            f.write("📋 CATEGORY DISTRIBUTION\n")
            f.write("-" * 40 + "\n")
            sorted_categories = sorted(batch_stats['category_distribution'].items(), 
                                     key=lambda x: x[1], reverse=True)
            for category, count in sorted_categories:
                percentage = (count / batch_stats['total_urls']) * 100 if batch_stats['total_urls'] > 0 else 0
                f.write(f"{category}: {count} ({percentage:.1f}%)\n")
            f.write("\n")
            
            # Detailed Results by Producer
            f.write("🎵 DETAILED RESULTS BY PRODUCER\n")
            f.write("=" * 80 + "\n\n")
            
            successful_results = [r for r in self.batch_results if r['success']]
            failed_results = [r for r in self.batch_results if not r['success']]
            
            # Successful Collections
            for i, result in enumerate(successful_results, 1):
                f.write(f"{i}. 🎤 {result['producer_name'].upper()}\n")
                f.write("=" * (len(result['producer_name']) + 6) + "\n")
                f.write(f"URLs Collected: {result['total_urls']}\n")
                f.write(f"Quality Score: {result['quality_score']:.2f}\n")
                f.write(f"Collection Time: {result['collection_time']:.1f}s\n")
                f.write(f"Phase Stats: Broad={result['phase_stats']['broad']}, Targeted={result['phase_stats']['targeted']}\n\n")
                
                # Get detailed URLs for this producer
                detailed_urls = self.get_producer_detailed_urls(result['producer_name'])
                
                # Group URLs by category
                urls_by_category = defaultdict(list)
                for url_data in detailed_urls:
                    urls_by_category[url_data['category']].append(url_data)
                
                # Display each category
                for category in sorted(urls_by_category.keys()):
                    category_urls = urls_by_category[category]
                    f.write(f"  📁 {category.replace('_', ' ').title()}: {len(category_urls)} URLs\n")
                    
                    for url_data in category_urls:
                        f.write(f"     ├── {url_data['url']}\n")
                        f.write(f"         └── \"{url_data['title'][:60]}{'...' if len(url_data['title']) > 60 else ''}\"\n")
                        f.write(f"         └── Priority: {url_data['priority_score']:.2f} | Phase: {url_data['collection_phase']}\n")
                    f.write("\n")
                
                f.write("-" * 80 + "\n\n")
            
            # Failed Collections
            if failed_results:
                f.write("❌ FAILED COLLECTIONS\n")
                f.write("-" * 40 + "\n")
                for result in failed_results:
                    f.write(f"Producer: {result['producer_name']}\n")
                    f.write(f"Error: {result['error']}\n\n")
            
            # Quality Assessment Guide
            f.write("🔍 MANUAL VERIFICATION GUIDE\n")
            f.write("=" * 40 + "\n")
            f.write("For each producer, verify:\n")
            f.write("✅ Instagram URL leads to correct producer profile\n")
            f.write("✅ Wikipedia page is accurate and relevant\n") 
            f.write("✅ Publication articles discuss the producer specifically\n")
            f.write("✅ Roster pages show current industry relationships\n")
            f.write("✅ Credit sources contain producer's actual credits\n")
            f.write("✅ No junk/irrelevant URLs collected\n\n")
            
            f.write("🎯 TARGET QUALITY METRICS:\n")
            f.write("- URLs per producer: 10-14 (current avg: {:.1f})\n".format(batch_stats['avg_urls_per_producer']))
            f.write("- Quality score: >0.7 (current avg: {:.2f})\n".format(batch_stats['avg_quality_score']))
            f.write("- Relevance rate: >90%\n")
            f.write("- Publishing deal focus maintained\n\n")
            
        return filename
    
    def get_producer_detailed_urls(self, producer_name: str) -> List[Dict]:
        """Get detailed URL data for a specific producer"""
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT url, url_category, url_subcategory, title, snippet, 
                       priority_score, collection_phase
                FROM producer_urls_targeted
                WHERE producer_name = ?
                ORDER BY url_category, priority_score DESC
            """, (producer_name,))
            
            results = []
            for row in cursor.fetchall():
                results.append({
                    'url': row[0],
                    'category': row[1],
                    'subcategory': row[2] or '',
                    'title': row[3] or 'No Title',
                    'snippet': row[4] or '',
                    'priority_score': row[5] or 0.5,
                    'collection_phase': row[6] or 'unknown'
                })
                
        return results
    
    def generate_verification_checklist(self, producer_name: str) -> str:
        """Generate a verification checklist for manual review"""
        
        urls = self.get_producer_detailed_urls(producer_name)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"verification_checklist_{producer_name.replace(' ', '_')}_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"🔍 MANUAL VERIFICATION CHECKLIST: {producer_name.upper()}\n")
            f.write("=" * 60 + "\n\n")
            
            urls_by_category = defaultdict(list)
            for url_data in urls:
                urls_by_category[url_data['category']].append(url_data)
            
            for category, category_urls in urls_by_category.items():
                f.write(f"📁 {category.replace('_', ' ').title()}: {len(category_urls)} URLs\n")
                f.write("-" * 40 + "\n")
                
                for i, url_data in enumerate(category_urls, 1):
                    f.write(f"{i}. {url_data['url']}\n")
                    f.write(f"   Title: {url_data['title']}\n")
                    f.write(f"   [ ] Correct producer? [ ] Relevant content? [ ] Good quality?\n")
                    f.write(f"   Notes: ________________________\n\n")
                
        return filename

def main():
    """Run batch targeted collection with comprehensive reporting"""
    
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    batch_collector = BatchTargetedCollector(db_path)
    
    # Test with a small batch
    print("🎯 Select batch size for testing:")
    print("1. Small test (5 producers)")
    print("2. Medium test (10 producers)")
    print("3. Large test (20 producers)")
    
    try:
        choice = input("Enter choice (1-3): ").strip()
        
        batch_sizes = {'1': 5, '2': 10, '3': 20}
        batch_size = batch_sizes.get(choice, 10)
        
        print(f"\n🚀 Running batch collection with {batch_size} producers...")
        
        result = batch_collector.run_batch_collection(batch_size=batch_size)
        
        if result['success']:
            print(f"\n📋 Review the summary report: {result['summary_report']}")
            print("🔍 Use this for manual verification and quality assessment!")
        else:
            print(f"❌ Batch failed: {result['error']}")
            
    except KeyboardInterrupt:
        print("\n⏹️  Batch collection interrupted by user")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    main() 