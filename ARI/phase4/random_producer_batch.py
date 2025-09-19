"""
Random Producer Batch Processing - Process 50 random pure producers

Features:
- Random selection of 50 pure producers (not alphabetical)
- Shows song credits for each producer before searching
- Real-time validation and due diligence
- Enhanced URL capture (Instagram, Genius, etc.)
"""

import sqlite3
import json
import logging
import time
import random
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

class RandomProducerBatch:
    """Process random batches of 50 pure producers with song credit display"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.publisher_search = None  # Initialize lazily
        self.producer_model = ProducerDataModel(db_path)
        
        # Setup comprehensive logging
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = f"logs/random_producer_batch_{timestamp}.log"
        self.results_file = f"data/random_producer_batch_results_{timestamp}.json"
        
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
        self.max_retries = 2
        
        self.logger.info("🎯 Random Producer Batch Processing Initialized")
        self.logger.info(f"📝 Log file: {self.log_file}")
        self.logger.info(f"💾 Results file: {self.results_file}")
    
    def get_database_connection(self) -> sqlite3.Connection:
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def get_random_pure_producers(self, count: int = 50) -> List[Dict]:
        """Get random PURE producers (exclude artist-producers) from database"""
        with self.get_database_connection() as conn:
            cursor = conn.cursor()
            
            # Get all available pure producers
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
            
            cursor.execute(query)
            all_producers = [dict(row) for row in cursor.fetchall()]
            
            # Randomly sample the requested count
            if len(all_producers) <= count:
                return all_producers
            else:
                return random.sample(all_producers, count)
    
    def get_producer_credits(self, producer_id: int) -> List[Dict]:
        """Get song credits for a specific producer"""
        with self.get_database_connection() as conn:
            cursor = conn.cursor()
            
            query = """
            SELECT DISTINCT 
                s.title as song_title,
                s.artist_name as song_artist,
                sc.credit_type,
                s.release_date,
                s.popularity,
                p.name as playlist_name
            FROM song_credits sc
            JOIN songs s ON sc.song_id = s.id
            LEFT JOIN playlist_songs ps ON s.id = ps.song_id
            LEFT JOIN playlists p ON ps.playlist_id = p.id
            WHERE sc.songwriter_id = ? AND sc.credit_type = 'producer'
            ORDER BY s.release_date DESC, s.popularity DESC
            LIMIT 10
            """
            
            cursor.execute(query, (producer_id,))
            return [dict(row) for row in cursor.fetchall()]
    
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
    
    def init_publisher_search(self) -> bool:
        """Initialize publisher search with retry logic"""
        try:
            self.publisher_search = PublisherSearch(headless=False)  # Visible for monitoring
            self.logger.info(f"✅ Browser initialized successfully")
            return True
        except Exception as e:
            self.logger.error(f"❌ Browser initialization failed: {e}")
            return False
    
    def display_producer_info(self, producer: Dict, credits: List[Dict]) -> None:
        """Display detailed producer information and credits"""
        print(f"\n" + "="*80)
        print(f"🎛️  PRODUCER: {producer['name']}")
        print(f"🆔 Database ID: {producer['id']}")
        print(f"="*80)
        
        if credits:
            print(f"🎵 PRODUCTION CREDITS ({len(credits)} songs shown):")
            for i, credit in enumerate(credits, 1):
                artist = credit['song_artist'] or 'Unknown Artist'
                title = credit['song_title'] or 'Unknown Title'
                date = credit['release_date'] or 'Unknown Date'
                popularity = f" (Pop: {credit['popularity']})" if credit['popularity'] else ""
                playlist = f" [{credit['playlist_name']}]" if credit['playlist_name'] else ""
                
                print(f"   {i:2d}. {artist} - {title}")
                print(f"       📅 {date}{popularity}{playlist}")
                
            print(f"\n💡 Use this info to verify if publisher results make sense!")
        else:
            print(f"❌ No production credits found in database")
        
        print(f"-" * 80)
    
    def process_single_producer(self, producer: Dict) -> Dict:
        """Process a single producer with detailed information display"""
        
        producer_name = producer['name']
        producer_id = producer['id']
        
        # Get and display producer credits
        credits = self.get_producer_credits(producer_id)
        self.display_producer_info(producer, credits)
        
        result = {
            'producer_name': producer_name,
            'producer_id': producer_id,
            'credits_count': len(credits),
            'credits': credits,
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
                print(f"🔍 Searching for publisher information...")
                search_results = self.publisher_search.search_for_artist(producer_name)
                
                if isinstance(search_results, dict):
                    # New enhanced format
                    publishers = search_results.get('publishers', [])
                    captured_urls = search_results.get('captured_urls', {})
                    url_summary = search_results.get('url_summary', {})
                    
                    result['publishers_found'] = len(publishers)
                    result['urls_captured'] = url_summary.get('total_captured', 0)
                    result['captured_urls'] = captured_urls
                    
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
                        result['publishers'] = publishers
                        
                        print(f"\n✅ SEARCH COMPLETE!")
                        print(f"   📊 Publishers found: {len(publishers)}")
                        print(f"   🔗 URLs captured: {result['urls_captured']}")
                        if result['is_group']:
                            print(f"   👥 Group detected: {len(result['group_members'])} members")
                        
                        if publishers:
                            print(f"\n🏢 PUBLISHER RESULTS:")
                            for i, pub in enumerate(publishers, 1):
                                print(f"   {i}. {pub['publisher']} (confidence: {pub['confidence']:.2f})")
                                print(f"      Source: {pub['source']}")
                        
                        self.success_count += 1
                    else:
                        print(f"\n❌ No results found")
                        result['database_stored'] = False
                        result['success'] = True  # Still searched successfully
                        self.success_count += 1
                else:
                    # Old format fallback
                    publishers = search_results if search_results else []
                    result['publishers_found'] = len(publishers)
                    result['publishers'] = publishers
                    
                    if publishers:
                        storage_result = self.producer_model.store_producer_search_results(
                            producer_name,
                            {'publishers': publishers, 'captured_urls': {}}
                        )
                        result['success'] = True
                        result['database_stored'] = True
                        self.success_count += 1
                        
                        print(f"\n✅ Found {len(publishers)} publisher(s)")
                    else:
                        result['database_stored'] = False
                        result['success'] = True
                        self.success_count += 1
                        print(f"\n❌ No publishers found")
                
                # If we get here, processing was successful
                break
                
            except Exception as e:
                error_msg = str(e)
                result['retry_count'] = attempt + 1
                
                self.logger.warning(f"⚠️ Error on attempt {attempt + 1} for {producer_name}: {error_msg}")
                
                if attempt < self.max_retries - 1:
                    print(f"   🔄 Retrying... (attempt {attempt + 2}/{self.max_retries})")
                    time.sleep(2)
                    
                    # Try to reinitialize browser
                    if self.publisher_search:
                        try:
                            self.publisher_search.cleanup()
                        except:
                            pass
                    self.publisher_search = None
                    continue
                else:
                    result['error'] = error_msg
                    self.error_count += 1
                    print(f"\n💥 SEARCH FAILED after {self.max_retries} attempts")
                    print(f"   Error: {error_msg}")
        
        self.processed_count += 1
        
        # Ask for user validation
        print(f"\n🤔 VALIDATION:")
        if result['success'] and result.get('publishers'):
            print(f"   Does the publisher result look correct based on the song credits? (y/n/unknown): ", end="")
        else:
            print(f"   Do you know the correct publisher for this producer? (enter name or 'unknown'): ", end="")
        
        try:
            validation = input().strip()
            result['manual_validation'] = validation
            
            if validation.lower() == 'y':
                result['validation_result'] = 'correct'
                print(f"   ✅ Marked as CORRECT")
            elif validation.lower() == 'n':
                result['validation_result'] = 'incorrect'
                expected = input(f"   What's the correct publisher? ").strip()
                result['expected_publisher'] = expected
                print(f"   ❌ Marked as INCORRECT, expected: {expected}")
            elif validation.lower() in ['unknown', 'u']:
                result['validation_result'] = 'unknown'
                print(f"   ❓ Marked as UNKNOWN")
            else:
                result['validation_result'] = 'provided'
                result['expected_publisher'] = validation
                print(f"   📝 Expected publisher: {validation}")
                
        except KeyboardInterrupt:
            print(f"\n⚠️ Batch interrupted by user")
            raise
        except:
            result['manual_validation'] = 'error'
            result['validation_result'] = 'error'
        
        return result
    
    def run_batch(self) -> Dict:
        """Run a batch of 50 random producers"""
        
        self.start_time = datetime.now()
        print(f"\n🎯 RANDOM PRODUCER BATCH PROCESSING")
        print(f"=" * 80)
        
        # Get initial statistics
        stats = self.get_producer_statistics()
        print(f"📊 Database Statistics:")
        print(f"   🎵 Total producers: {stats['total_producers']:,}")
        print(f"   🎤 Artist-producers: {stats['artist_producers']:,}")
        print(f"   🎛️  Pure producers: {stats['pure_producers']:,}")
        print(f"   ✅ Already processed: {stats['processed']:,}")
        print(f"   📋 Remaining: {stats['remaining']:,}")
        print(f"   📊 Completion rate: {stats['completion_rate']:.1f}%")
        
        if stats['remaining'] == 0:
            print("✅ All producers already processed!")
            return {"message": "All producers already processed", "stats": stats}
        
        # Get random batch
        print(f"\n🎲 Selecting 50 random pure producers...")
        batch = self.get_random_pure_producers(50)
        
        if not batch:
            print("❌ No unprocessed producers available")
            return {"error": "No producers available"}
        
        print(f"✅ Selected {len(batch)} random producers for processing")
        print(f"🔗 Will capture: Wikipedia, Instagram, Genius, Spotify, websites, etc.")
        
        # Confirm before starting
        proceed = input(f"\n🤔 Ready to process this batch? (y/n): ").strip().lower()
        if proceed != 'y':
            print("❌ Batch processing cancelled")
            return {"cancelled": True}
        
        # Process each producer
        all_results = []
        
        try:
            for i, producer in enumerate(batch, 1):
                print(f"\n" + "🎯" * 40)
                print(f"PRODUCER {i}/{len(batch)}")
                print(f"🎯" * 40)
                
                result = self.process_single_producer(producer)
                all_results.append(result)
                
                # Brief pause between producers
                if i < len(batch):
                    print(f"\n⏳ Moving to next producer in 3 seconds...")
                    time.sleep(3)
        
        except KeyboardInterrupt:
            print(f"\n⚠️ Batch interrupted by user")
            self.save_results(all_results)
            raise
        
        # Final results
        end_time = datetime.now()
        duration = (end_time - self.start_time).total_seconds()
        
        # Calculate validation accuracy
        validated_results = [r for r in all_results if r.get('validation_result') in ['correct', 'incorrect']]
        correct_results = [r for r in validated_results if r.get('validation_result') == 'correct']
        accuracy = (len(correct_results) / len(validated_results)) * 100 if validated_results else 0
        
        final_results = {
            'batch_size': len(batch),
            'total_processed': self.processed_count,
            'successful_searches': self.success_count,
            'errors': self.error_count,
            'search_success_rate': (self.success_count / self.processed_count) * 100 if self.processed_count > 0 else 0,
            'validation_accuracy': accuracy,
            'validated_count': len(validated_results),
            'duration_seconds': duration,
            'duration_formatted': self.format_duration(duration),
            'start_time': self.start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'results': all_results,
            'stats': self.get_producer_statistics()
        }
        
        # Save results
        self.save_results(final_results)
        
        # Clean up browser
        if self.publisher_search:
            try:
                self.publisher_search.cleanup()
            except:
                pass
        
        # Display summary
        self.display_summary(final_results)
        
        return final_results
    
    def save_results(self, results) -> None:
        """Save results to JSON file"""
        with open(self.results_file, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"💾 Results saved to: {self.results_file}")
    
    def display_summary(self, results: Dict) -> None:
        """Display final batch summary"""
        print(f"\n" + "🎉" * 40)
        print(f"BATCH PROCESSING COMPLETE!")
        print(f"🎉" * 40)
        print(f"📊 SUMMARY:")
        print(f"   Producers processed: {results['total_processed']}")
        print(f"   Successful searches: {results['successful_searches']}")
        print(f"   Search success rate: {results['search_success_rate']:.1f}%")
        print(f"   Manual validations: {results['validated_count']}")
        print(f"   Validation accuracy: {results['validation_accuracy']:.1f}%")
        print(f"   Duration: {results['duration_formatted']}")
        print(f"   Results saved: {self.results_file}")
        
        if results['validation_accuracy'] >= 85:
            print(f"\n🎯 EXCELLENT! Accuracy above 85% target!")
        elif results['validation_accuracy'] >= 70:
            print(f"\n📈 Good progress! Getting closer to 85% target.")
        else:
            print(f"\n🔄 More validation needed to reach 85% accuracy target.")
    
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
    """Main function to run random batch processing"""
    
    print("🎯 RANDOM PRODUCER BATCH PROCESSOR")
    print("=" * 80)
    print("🎲 Processes 50 random pure producers")
    print("🎵 Shows song credits for validation")
    print("🔍 Enhanced publisher search with URL capture")
    print("📊 Real-time accuracy tracking")
    print("=" * 80)
    
    # Initialize and run
    batch_processor = RandomProducerBatch()
    
    try:
        results = batch_processor.run_batch()
        
        if not results.get('cancelled') and not results.get('error'):
            print(f"\n✅ Batch complete! Run again to process another 50 random producers.")
        
    except KeyboardInterrupt:
        print(f"\n⚠️ Processing interrupted")
        
    except Exception as e:
        print(f"\n💥 Processing failed: {e}")

if __name__ == "__main__":
    main() 