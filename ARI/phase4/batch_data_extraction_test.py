"""
Batch Data Extraction Test - Test the comprehensive data extraction system

This script tests the data extraction system on the producers from our 
URL collection batch tests. It processes their collected URLs and extracts
structured data points using both DOM extraction and text patterns.

Test Producers:
- Joey Moi (17 URLs)
- Charlie Handsome (21 URLs)  
- Metro Boomin (20 URLs)
- Julian Bunetta (18 URLs)
- Sounwave (22 URLs)
- Wheezy (21 URLs)
- Ojivolta (18 URLs)
- BandPlay (16 URLs)
"""

import sqlite3
import json
import logging
import time
from datetime import datetime
from typing import Dict, List
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from producer_data_extractor import ProducerDataExtractor

# Database configuration
DATABASE_PATH = "../data/music_industry_production.db"

class BatchDataExtractionTest:
    """Test batch data extraction on our collected URLs"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.setup_logging()
        self.extractor = ProducerDataExtractor(db_path)
        
        # Test producers from our batch collection
        self.test_producers = [
            "Joey Moi",
            "Charlie Handsome", 
            "Metro Boomin",
            "Julian Bunetta",
            "Sounwave",
            "Wheezy",
            "Ojivolta",
            "BandPlay"
        ]
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/batch_data_extraction_test.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def get_producer_url_counts(self) -> Dict:
        """Get URL counts for each test producer"""
        url_counts = {}
        
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            for producer in self.test_producers:
                cursor.execute("""
                    SELECT COUNT(*) as url_count,
                           COUNT(DISTINCT url_category) as categories
                    FROM producer_urls
                    WHERE producer_name = ? AND active = TRUE
                """, (producer,))
                
                result = cursor.fetchone()
                if result:
                    url_counts[producer] = {
                        'url_count': result['url_count'],
                        'categories': result['categories']
                    }
        
        return url_counts
    
    def get_producer_url_breakdown(self, producer_name: str) -> Dict:
        """Get detailed URL breakdown for a producer"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT url_category, COUNT(*) as count
                FROM producer_urls
                WHERE producer_name = ? AND active = TRUE
                GROUP BY url_category
                ORDER BY count DESC
            """, (producer_name,))
            
            breakdown = {}
            for row in cursor.fetchall():
                breakdown[row['url_category']] = row['count']
            
            return breakdown
    
    def run_extraction_test(self, producer_name: str = None) -> Dict:
        """Run extraction test on one or all producers"""
        
        if producer_name:
            producers_to_test = [producer_name]
        else:
            producers_to_test = self.test_producers
        
        batch_results = {
            'producers_processed': 0,
            'total_urls_processed': 0,
            'total_data_points_extracted': 0,
            'producer_results': {},
            'errors': []
        }
        
        for producer in producers_to_test:
            self.logger.info(f"\n🎯 Starting extraction test for: {producer}")
            
            # Show URL breakdown
            url_breakdown = self.get_producer_url_breakdown(producer)
            self.logger.info(f"📊 URL Categories for {producer}: {url_breakdown}")
            
            try:
                # Run extraction
                result = self.extractor.process_producer_urls(producer)
                
                batch_results['producer_results'][producer] = result
                batch_results['producers_processed'] += 1
                batch_results['total_urls_processed'] += result.get('urls_processed', 0)
                batch_results['total_data_points_extracted'] += result.get('data_points_extracted', 0)
                
                # Display results
                self.extractor.display_extraction_results(producer)
                
                # Brief pause between producers
                time.sleep(2)
                
            except Exception as e:
                error_msg = f"Error processing {producer}: {e}"
                self.logger.error(error_msg)
                batch_results['errors'].append(error_msg)
        
        return batch_results
    
    def analyze_extraction_results(self) -> Dict:
        """Analyze extraction results across all producers"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Data types discovered
            cursor.execute("""
                SELECT data_type, COUNT(*) as count, AVG(confidence_score) as avg_confidence
                FROM producer_structured_data
                WHERE producer_name IN ({})
                GROUP BY data_type
                ORDER BY count DESC
            """.format(','.join('?' * len(self.test_producers))), self.test_producers)
            
            data_types = {}
            for row in cursor.fetchall():
                data_types[row['data_type']] = {
                    'count': row['count'],
                    'avg_confidence': row['avg_confidence']
                }
            
            # Extraction methods performance
            cursor.execute("""
                SELECT extraction_method, COUNT(*) as count, AVG(confidence_score) as avg_confidence
                FROM producer_structured_data
                WHERE producer_name IN ({})
                GROUP BY extraction_method
                ORDER BY count DESC
            """.format(','.join('?' * len(self.test_producers))), self.test_producers)
            
            methods = {}
            for row in cursor.fetchall():
                methods[row['extraction_method']] = {
                    'count': row['count'],
                    'avg_confidence': row['avg_confidence']
                }
            
            # Source type performance
            cursor.execute("""
                SELECT source_type, COUNT(*) as count, AVG(confidence_score) as avg_confidence
                FROM producer_structured_data
                WHERE producer_name IN ({})
                GROUP BY source_type
                ORDER BY count DESC
            """.format(','.join('?' * len(self.test_producers))), self.test_producers)
            
            sources = {}
            for row in cursor.fetchall():
                sources[row['source_type']] = {
                    'count': row['count'],
                    'avg_confidence': row['avg_confidence']
                }
            
            return {
                'data_types': data_types,
                'extraction_methods': methods,
                'source_types': sources
            }
    
    def display_batch_summary(self, batch_results: Dict):
        """Display comprehensive batch processing summary"""
        print(f"\n{'='*60}")
        print(f"🎯 BATCH DATA EXTRACTION TEST SUMMARY")
        print(f"{'='*60}")
        
        print(f"📊 Overall Statistics:")
        print(f"   • Producers Processed: {batch_results['producers_processed']}")
        print(f"   • Total URLs Processed: {batch_results['total_urls_processed']}")
        print(f"   • Total Data Points Extracted: {batch_results['total_data_points_extracted']}")
        print(f"   • Errors: {len(batch_results['errors'])}")
        
        print(f"\n📋 Per-Producer Results:")
        for producer, result in batch_results['producer_results'].items():
            print(f"   • {producer}: {result.get('urls_processed', 0)} URLs → {result.get('data_points_extracted', 0)} data points")
        
        if batch_results['errors']:
            print(f"\n❌ Errors:")
            for error in batch_results['errors']:
                print(f"   • {error}")
        
        # Analysis results
        analysis = self.analyze_extraction_results()
        
        print(f"\n🏷️  Data Types Discovered:")
        for data_type, stats in analysis['data_types'].items():
            print(f"   • {data_type}: {stats['count']} instances (avg confidence: {stats['avg_confidence']:.2f})")
        
        print(f"\n🔧 Extraction Methods Performance:")
        for method, stats in analysis['extraction_methods'].items():
            print(f"   • {method}: {stats['count']} extractions (avg confidence: {stats['avg_confidence']:.2f})")
        
        print(f"\n📡 Source Types Performance:")
        for source, stats in analysis['source_types'].items():
            print(f"   • {source}: {stats['count']} extractions (avg confidence: {stats['avg_confidence']:.2f})")
    
    def run_single_producer_test(self, producer_name: str):
        """Run detailed test on a single producer"""
        if producer_name not in self.test_producers:
            self.logger.error(f"Producer {producer_name} not in test set")
            return
        
        print(f"\n🎯 Single Producer Test: {producer_name}")
        
        # Show URL breakdown
        url_breakdown = self.get_producer_url_breakdown(producer_name)
        print(f"📊 URL Categories: {url_breakdown}")
        
        # Run extraction
        result = self.extractor.process_producer_urls(producer_name)
        
        # Display detailed results
        self.extractor.display_extraction_results(producer_name)
        
        return result

def main():
    """Main test function"""
    batch_test = BatchDataExtractionTest()
    
    # Show current URL counts
    print("🔍 Current URL Counts for Test Producers:")
    url_counts = batch_test.get_producer_url_counts()
    for producer, stats in url_counts.items():
        print(f"   • {producer}: {stats['url_count']} URLs, {stats['categories']} categories")
    
    # Choose test mode
    import sys
    if len(sys.argv) > 1:
        # Single producer test
        producer_name = sys.argv[1]
        batch_test.run_single_producer_test(producer_name)
    else:
        # Full batch test
        print(f"\n🚀 Starting full batch extraction test...")
        batch_results = batch_test.run_extraction_test()
        batch_test.display_batch_summary(batch_results)

if __name__ == "__main__":
    main() 