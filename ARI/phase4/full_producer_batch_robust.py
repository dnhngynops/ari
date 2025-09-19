"""
Robust Full Producer Batch Processing - Process all 1,453 pure producers

This is a more robust version that handles browser crashes and includes retry logic.
"""

import sqlite3
import json
import logging
import time
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from publisher_finder import PublisherSearch
from producer_data_model import ProducerDataModel

# Database configuration
DATABASE_PATH = "../data/music_industry_production.db"

class RobustProducerBatch:
    """More robust version of producer batch processing"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.publisher_search = None  # Initialize lazily
        self.producer_model = ProducerDataModel(db_path)
        
        # Setup comprehensive logging
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = f"logs/robust_producer_batch_{timestamp}.log"
        self.checkpoint_file = f"data/robust_producer_batch_checkpoint_{timestamp}.json"
        
        os.makedirs("logs", exist_ok=True)
        os.makedirs("data", exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Progress tracking
        self.start_time = None
        self.processed_count = 0
        self.success_count = 0
        self.error_count = 0
        self.chrome_crash_count = 0
        self.checkpoint_interval = 25  # Save checkpoint every 25 producers
        self.max_retries = 3
        
        self.logger.info("🎯 Robust Producer Batch Processing Initialized")
        self.logger.info(f"📝 Log file: {self.log_file}")
        self.logger.info(f"💾 Checkpoint file: {self.checkpoint_file}")
    
    def init_publisher_search(self) -> bool:
        """Initialize publisher search with retry logic"""
        max_attempts = 3
        for attempt in range(max_attempts):
            try:
                self.publisher_search = PublisherSearch(headless=True)
                self.logger.info(f"✅ Browser initialized successfully (attempt {attempt + 1})")
                return True
            except Exception as e:
                self.logger.warning(f"❌ Browser initialization failed (attempt {attempt + 1}): {e}")
                if attempt < max_attempts - 1:
                    time.sleep(5)  # Wait before retry
        
        self.logger.error("💥 Failed to initialize browser after all attempts")
        return False
    
    def reinit_browser(self):
        """Reinitialize browser after crash"""
        self.logger.info("🔄 Reinitializing browser after crash...")
        
        # Clean up existing browser
        if self.publisher_search:
            try:
                self.publisher_search.cleanup()
            except:
                pass
        
        # Wait a bit
        time.sleep(3)
        
        # Reinitialize
        return self.init_publisher_search()
    
    def get_database_connection(self) -> sqlite3.Connection:
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def get_pure_producers(self, limit: int = None, offset: int = 0) -> List[Dict]:
        """Get PURE producers (exclude artist-producers) from database"""
        with self.get_database_connection() as conn:
            cursor = conn.cursor()
            
            # Get producers who are NOT also artists and NOT already processed
            query = """
            SELECT DISTINCT s.id, s.name, s.normalized_name
            FROM songwriters s
            JOIN song_credits sc ON s.id = sc.songwriter_id
            WHERE sc.credit_type = 'producer'
            AND s.normalized_name NOT IN (
                SELECT a.normalized_name 
                FROM artists a
            )
            AND s.normalized_name NOT IN (
                SELECT DISTINCT pp.normalized_name
                FROM producer_profiles pp
                WHERE pp.publisher IS NOT NULL
            )
            ORDER BY s.name
            """
            
            if limit:
                query += f" LIMIT {limit} OFFSET {offset}"
            
            cursor.execute(query)
            results = cursor.fetchall()
            
            return [dict(row) for row in results]
    
    def get_producer_statistics(self) -> Dict:
        """Get comprehensive producer statistics"""
        with self.get_database_connection() as conn:
            cursor = conn.cursor()
            
            # Total producers
            cursor.execute("""
                SELECT COUNT(DISTINCT s.id) as total_producers
                FROM songwriters s
                JOIN song_credits sc ON s.id = sc.songwriter_id
                WHERE sc.credit_type = 'producer'
            """)
            total_producers = cursor.fetchone()['total_producers']
            
            # Artist-producers
            cursor.execute("""
                SELECT COUNT(DISTINCT s.id) as artist_producers
                FROM songwriters s
                JOIN song_credits sc ON s.id = sc.songwriter_id
                JOIN artists a ON s.normalized_name = a.normalized_name
                WHERE sc.credit_type = 'producer'
            """)
            artist_producers = cursor.fetchone()['artist_producers']
            
            # Pure producers
            pure_producers = total_producers - artist_producers
            
            # Already processed
            cursor.execute("""
                SELECT COUNT(*) as processed
                FROM producer_profiles
                WHERE publisher IS NOT NULL
            """)
            processed = cursor.fetchone()['processed']
            
            # Remaining to process
            remaining = pure_producers - processed
            
            return {
                'total_producers': total_producers,
                'artist_producers': artist_producers,
                'pure_producers': pure_producers,
                'processed': processed,
                'remaining': remaining,
                'completion_rate': (processed / pure_producers) * 100 if pure_producers > 0 else 0
            }
    
    def process_single_producer(self, producer: Dict) -> Dict:
        """Process a single producer with retry logic"""
        
        producer_name = producer['name']
        producer_id = producer['id']
        
        self.logger.info(f"🎛️  Processing: {producer_name} (ID: {producer_id})")
        
        result = {
            'producer_name': producer_name,
            'producer_id': producer_id,
            'timestamp': datetime.now().isoformat(),
            'success': False,
            'publishers_found': 0,
            'urls_captured': 0,
            'is_group': False,
            'error': None,
            'retry_count': 0
        }
        
        # Retry logic for browser crashes
        for attempt in range(self.max_retries):
            try:
                # Ensure browser is initialized
                if not self.publisher_search:
                    if not self.init_publisher_search():
                        raise Exception("Failed to initialize browser")
                
                # Run enhanced publisher search
                search_results = self.publisher_search.search_for_artist(producer_name)
                
                if isinstance(search_results, dict):
                    # New enhanced format
                    publishers = search_results.get('publishers', [])
                    captured_urls = search_results.get('captured_urls', {})
                    url_summary = search_results.get('url_summary', {})
                    
                    result['publishers_found'] = len(publishers)
                    result['urls_captured'] = url_summary.get('total_captured', 0)
                    
                    # Store in database
                    if publishers or captured_urls:
                        storage_result = self.producer_model.store_producer_search_results(
                            producer_name,
                            search_results
                        )
                        
                        result['success'] = True
                        result['is_group'] = storage_result.get('producer_type') == 'group'
                        result['group_members'] = storage_result.get('members', [])
                        result['database_stored'] = True
                        
                        self.logger.info(f"✅ {producer_name}: {len(publishers)} publishers, {result['urls_captured']} URLs")
                        if result['is_group']:
                            self.logger.info(f"   👥 Group detected: {len(result['group_members'])} members")
                        
                        self.success_count += 1
                    else:
                        self.logger.info(f"❌ {producer_name}: No results found")
                        result['database_stored'] = False
                        # Still count as success since we searched successfully
                        result['success'] = True
                        self.success_count += 1
                else:
                    # Old format fallback
                    publishers = search_results if search_results else []
                    result['publishers_found'] = len(publishers)
                    
                    if publishers:
                        storage_result = self.producer_model.store_producer_search_results(
                            producer_name,
                            {'publishers': publishers, 'captured_urls': {}}
                        )
                        result['success'] = True
                        result['database_stored'] = True
                        self.success_count += 1
                    else:
                        result['database_stored'] = False
                        result['success'] = True  # Still searched successfully
                        self.success_count += 1
                
                # If we get here, processing was successful
                break
                
            except Exception as e:
                error_msg = str(e)
                result['retry_count'] = attempt + 1
                
                # Check if it's a browser crash
                if "chrome" in error_msg.lower() or "driver" in error_msg.lower():
                    self.chrome_crash_count += 1
                    self.logger.warning(f"🔄 Chrome crash detected for {producer_name} (attempt {attempt + 1}): {error_msg}")
                    
                    if attempt < self.max_retries - 1:
                        # Try to reinitialize browser
                        self.reinit_browser()
                        time.sleep(2)
                        continue
                else:
                    self.logger.error(f"💥 Non-browser error for {producer_name}: {error_msg}")
                
                # If this is the last attempt, record the error
                if attempt == self.max_retries - 1:
                    result['error'] = error_msg
                    self.error_count += 1
                    self.logger.error(f"💥 Final error for {producer_name} after {self.max_retries} attempts: {error_msg}")
        
        self.processed_count += 1
        return result
    
    def save_checkpoint(self, results: List[Dict]) -> None:
        """Save checkpoint data for recovery"""
        checkpoint_data = {
            'timestamp': datetime.now().isoformat(),
            'processed_count': self.processed_count,
            'success_count': self.success_count,
            'error_count': self.error_count,
            'chrome_crash_count': self.chrome_crash_count,
            'results': results,
            'stats': self.get_producer_statistics()
        }
        
        with open(self.checkpoint_file, 'w') as f:
            json.dump(checkpoint_data, f, indent=2)
        
        self.logger.info(f"💾 Checkpoint saved: {self.processed_count} processed, {self.chrome_crash_count} crashes")
    
    def run_batch(self, batch_size: int = 50) -> Dict:
        """Run the batch processing with robust error handling"""
        
        self.start_time = datetime.now()
        self.logger.info("🚀 Starting robust producer batch processing...")
        
        # Get initial statistics
        stats = self.get_producer_statistics()
        self.logger.info(f"📊 Initial Statistics:")
        self.logger.info(f"   Total producers: {stats['total_producers']:,}")
        self.logger.info(f"   Artist-producers: {stats['artist_producers']:,}")
        self.logger.info(f"   Pure producers: {stats['pure_producers']:,}")
        self.logger.info(f"   Already processed: {stats['processed']:,}")
        self.logger.info(f"   Remaining: {stats['remaining']:,}")
        self.logger.info(f"   Completion rate: {stats['completion_rate']:.1f}%")
        
        if stats['remaining'] == 0:
            self.logger.info("✅ All producers already processed!")
            return {"message": "All producers already processed", "stats": stats}
        
        # Initialize browser
        if not self.init_publisher_search():
            self.logger.error("💥 Failed to initialize browser - aborting")
            return {"error": "Failed to initialize browser"}
        
        # Process in batches
        all_results = []
        offset = 0
        
        try:
            while True:
                # Get batch of producers
                batch = self.get_pure_producers(limit=batch_size, offset=offset)
                
                if not batch:
                    self.logger.info("✅ No more producers to process")
                    break
                
                self.logger.info(f"📦 Processing batch {offset//batch_size + 1}: {len(batch)} producers")
                
                batch_results = []
                for producer in batch:
                    # Process single producer
                    result = self.process_single_producer(producer)
                    batch_results.append(result)
                    all_results.append(result)
                    
                    # Save checkpoint periodically
                    if self.processed_count % self.checkpoint_interval == 0:
                        self.save_checkpoint(all_results)
                        self.show_progress()
                    
                    # Brief pause between producers
                    time.sleep(1)
                
                offset += batch_size
                
                # Show batch summary
                batch_success = len([r for r in batch_results if r['success']])
                batch_crashes = len([r for r in batch_results if r.get('retry_count', 0) > 0])
                self.logger.info(f"📊 Batch complete: {batch_success}/{len(batch_results)} successful, {batch_crashes} crashes")
                
                # Longer pause between batches
                time.sleep(3)
        
        except KeyboardInterrupt:
            self.logger.info("⚠️  Processing interrupted by user")
            self.save_checkpoint(all_results)
            raise
        
        # Final results
        end_time = datetime.now()
        duration = (end_time - self.start_time).total_seconds()
        
        final_results = {
            'total_processed': self.processed_count,
            'successful': self.success_count,
            'errors': self.error_count,
            'chrome_crashes': self.chrome_crash_count,
            'success_rate': (self.success_count / self.processed_count) * 100 if self.processed_count > 0 else 0,
            'duration_seconds': duration,
            'duration_formatted': self.format_duration(duration),
            'start_time': self.start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'results': all_results,
            'final_stats': self.get_producer_statistics()
        }
        
        # Save final checkpoint
        self.save_checkpoint(all_results)
        
        # Clean up browser
        if self.publisher_search:
            try:
                self.publisher_search.cleanup()
            except:
                pass
        
        self.logger.info("🎉 Batch processing complete!")
        self.logger.info(f"📊 Final Results:")
        self.logger.info(f"   Processed: {self.processed_count:,}")
        self.logger.info(f"   Successful: {self.success_count:,}")
        self.logger.info(f"   Errors: {self.error_count:,}")
        self.logger.info(f"   Chrome crashes: {self.chrome_crash_count:,}")
        self.logger.info(f"   Success rate: {final_results['success_rate']:.1f}%")
        self.logger.info(f"   Duration: {final_results['duration_formatted']}")
        
        return final_results
    
    def show_progress(self) -> None:
        """Show current progress"""
        if self.start_time:
            elapsed = (datetime.now() - self.start_time).total_seconds()
            rate = self.processed_count / elapsed if elapsed > 0 else 0
            
            stats = self.get_producer_statistics()
            remaining = stats['remaining']
            
            eta_seconds = remaining / rate if rate > 0 else 0
            eta_formatted = self.format_duration(eta_seconds)
            
            self.logger.info(f"📈 Progress: {self.processed_count:,} processed, {self.success_count:,} successful")
            self.logger.info(f"   Rate: {rate:.1f} producers/second")
            self.logger.info(f"   Chrome crashes: {self.chrome_crash_count:,}")
            self.logger.info(f"   Remaining: {remaining:,}")
            self.logger.info(f"   ETA: {eta_formatted}")
    
    def format_duration(self, seconds: float) -> str:
        """Format duration in human-readable format"""
        if seconds < 60:
            return f"{seconds:.1f}s"
        elif seconds < 3600:
            minutes = seconds / 60
            return f"{minutes:.1f}m"
        else:
            hours = seconds / 3600
            return f"{hours:.1f}h"

def main():
    """Main function to run the robust batch processing"""
    
    print("🎯 ROBUST PRODUCER BATCH PROCESSING")
    print("=" * 80)
    print("🎛️  Processing ALL 1,453 pure producers")
    print("🚫 Excluding artist-producers (will process separately)")
    print("🔗 Capturing URLs: Wikipedia, websites, roster pages, Instagram, Genius")
    print("👥 Handling producer groups and individual relationships")
    print("🔄 Robust error handling with retry logic")
    print("💾 Automatic checkpoints and crash recovery")
    print("=" * 80)
    
    # Confirm before starting
    proceed = input("\n🤔 Ready to start robust batch processing? (y/n): ").strip().lower()
    
    if proceed != 'y':
        print("❌ Batch processing cancelled")
        return
    
    # Initialize and run
    batch_processor = RobustProducerBatch()
    
    try:
        results = batch_processor.run_batch(batch_size=25)  # Smaller batches for stability
        
        # Save final results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = f"data/robust_producer_batch_results_{timestamp}.json"
        
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"\n✅ Batch processing complete!")
        print(f"📊 Results saved to: {results_file}")
        print(f"📝 Logs saved to: {batch_processor.log_file}")
        
    except KeyboardInterrupt:
        print(f"\n⚠️  Batch processing interrupted by user")
        print(f"💾 Progress saved in checkpoint file")
        batch_processor.show_progress()
        
    except Exception as e:
        print(f"\n💥 Batch processing failed: {e}")
        print(f"📝 Check log file: {batch_processor.log_file}")

if __name__ == "__main__":
    main() 