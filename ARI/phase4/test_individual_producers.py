"""
Test individual producers from the database to monitor performance and accuracy
"""

import sqlite3
import sys
import os
from datetime import datetime

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from publisher_finder import PublisherSearch

class IndividualTester:
    """Test individual producers and monitor performance"""
    
    def __init__(self):
        self.db_path = "../data/music_industry_production.db"
        self.search = PublisherSearch(headless=False)  # Visible for monitoring
        self.results_log = []
        
    def get_random_producers(self, count=5):
        """Get random PURE producers from database (excludes artist-producers)"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = """
            SELECT DISTINCT s.id, s.name, s.normalized_name
            FROM songwriters s
            JOIN song_credits sc ON s.id = sc.songwriter_id
            WHERE sc.credit_type = 'producer'
            AND s.normalized_name NOT IN (
                SELECT a.normalized_name 
                FROM artists a
            )
            ORDER BY RANDOM()
            LIMIT ?
            """
            
            cursor.execute(query, (count,))
            results = cursor.fetchall()
            return [dict(row) for row in results]
    
    def get_producer_statistics(self):
        """Get statistics about producer categories"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Total producers
            cursor.execute("""
                SELECT COUNT(DISTINCT s.id) as total_producers
                FROM songwriters s
                JOIN song_credits sc ON s.id = sc.songwriter_id
                WHERE sc.credit_type = 'producer'
            """)
            total_producers = cursor.fetchone()[0]
            
            # Artist-producers (those who are also artists)
            cursor.execute("""
                SELECT COUNT(DISTINCT s.id) as artist_producers
                FROM songwriters s
                JOIN song_credits sc ON s.id = sc.songwriter_id
                JOIN artists a ON s.normalized_name = a.normalized_name
                WHERE sc.credit_type = 'producer'
            """)
            artist_producers = cursor.fetchone()[0]
            
            # Pure producers (those who are NOT also artists)
            pure_producers = total_producers - artist_producers
            
            return {
                'total_producers': total_producers,
                'artist_producers': artist_producers,
                'pure_producers': pure_producers,
                'artist_producer_percentage': (artist_producers / total_producers) * 100 if total_producers > 0 else 0
            }
    
    def get_random_artist_producers(self, count=5):
        """Get random ARTIST-PRODUCERS from database (for reference/testing)"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = """
            SELECT DISTINCT s.id, s.name, s.normalized_name
            FROM songwriters s
            JOIN song_credits sc ON s.id = sc.songwriter_id
            JOIN artists a ON s.normalized_name = a.normalized_name
            WHERE sc.credit_type = 'producer'
            ORDER BY RANDOM()
            LIMIT ?
            """
            
            cursor.execute(query, (count,))
            results = cursor.fetchall()
            return [dict(row) for row in results]
    
    def test_producer(self, producer):
        """Test a single producer and collect detailed feedback"""
        
        print(f"\n" + "="*80)
        print(f"🎯 Testing Producer: {producer['name']}")
        print(f"📍 Database ID: {producer['id']}")
        print(f"="*80)
        
        # Record start time
        start_time = datetime.now()
        
        try:
            # Run the search - NEW: Handle enhanced return format
            search_results = self.search.search_for_artist(producer['name'])
            
            # Record end time
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            # Extract publishers and URLs from new format
            if isinstance(search_results, dict):
                publishers = search_results.get('publishers', [])
                captured_urls = search_results.get('captured_urls', {})
                url_summary = search_results.get('url_summary', {})
            else:
                # Fallback for old format
                publishers = search_results if search_results else []
                captured_urls = {}
                url_summary = {}
            
            # Analyze results
            if publishers:
                print(f"\n✅ SUCCESS - Found {len(publishers)} publisher(s):")
                for i, result in enumerate(publishers, 1):
                    print(f"   {i}. {result['publisher']}")
                    print(f"      → Confidence: {result['confidence']:.2f}")
                    print(f"      → Source: {result['source']}")
                    print(f"      → URL: {result.get('url', 'N/A')[:60]}...")
                
                top_result = publishers[0]
                success = True
                
            else:
                print(f"\n❌ NO RESULTS - No publishers found")
                top_result = None
                success = False
            
            # Show captured URLs if any
            if captured_urls and any(len(urls) > 0 for urls in captured_urls.values()):
                print(f"\n🔗 CAPTURED VALUABLE URLs:")
                for url_type, urls in captured_urls.items():
                    if urls:
                        print(f"   📋 {url_type.replace('_', ' ').title()}: {len(urls)} URLs")
                        for url_info in urls[:2]:  # Show first 2
                            print(f"      → {url_info['title'][:50]}...")
                        if len(urls) > 2:
                            print(f"      → ... and {len(urls) - 2} more")
            
            # Manual validation prompt
            print(f"\n🤔 MANUAL VALIDATION:")
            print(f"   Producer: {producer['name']}")
            if publishers:
                print(f"   Found: {top_result['publisher']} (confidence: {top_result['confidence']:.2f})")
                print(f"   Does this look correct? (y/n/unknown): ", end="")
            else:
                print(f"   No publishers found.")
                print(f"   Do you know the correct publisher? (enter name or 'unknown'): ", end="")
            
            validation = input().strip()
            
            # Record detailed results
            test_result = {
                "producer_name": producer['name'],
                "producer_id": producer['id'], 
                "timestamp": start_time.isoformat(),
                "duration_seconds": duration,
                "publishers_found": len(publishers) if publishers else 0,
                "top_publisher": top_result['publisher'] if top_result else None,
                "top_confidence": top_result['confidence'] if top_result else 0,
                "top_source": top_result['source'] if top_result else None,
                "all_publisher_results": publishers,
                "captured_urls": captured_urls,
                "url_summary": url_summary,
                "manual_validation": validation,
                "success": success
            }
            
            # Determine accuracy
            if validation.lower() == 'y':
                test_result["accuracy"] = "correct"
                print(f"   ✅ MARKED AS CORRECT")
            elif validation.lower() == 'n':
                test_result["accuracy"] = "incorrect"
                print(f"   ❌ MARKED AS INCORRECT")
                expected = input(f"   What's the correct publisher? ").strip()
                test_result["expected_publisher"] = expected
            elif validation.lower() == 'unknown':
                test_result["accuracy"] = "unknown"
                print(f"   ❓ MARKED AS UNKNOWN")
            else:
                # User provided publisher name when none was found
                test_result["accuracy"] = "missing"
                test_result["expected_publisher"] = validation
                print(f"   📝 NOTED: Expected '{validation}'")
            
            self.results_log.append(test_result)
            
            # Summary
            print(f"\n📊 Test Summary:")
            print(f"   Duration: {duration:.1f} seconds")
            print(f"   Publishers found: {len(publishers) if publishers else 0}")
            print(f"   URLs captured: {url_summary.get('total_captured', 0)}")
            print(f"   Result quality: {test_result['accuracy']}")
            
            return test_result
            
        except Exception as e:
            print(f"\n💥 ERROR during search: {e}")
            
            error_result = {
                "producer_name": producer['name'],
                "producer_id": producer['id'],
                "timestamp": start_time.isoformat(),
                "error": str(e),
                "success": False,
                "accuracy": "error"
            }
            
            self.results_log.append(error_result)
            return error_result
    
    def calculate_running_accuracy(self):
        """Calculate running accuracy based on manual validations"""
        if not self.results_log:
            return 0, 0
        
        total_tests = len(self.results_log)
        correct_tests = len([r for r in self.results_log if r.get('accuracy') == 'correct'])
        
        accuracy_rate = (correct_tests / total_tests) * 100 if total_tests > 0 else 0
        
        return accuracy_rate, total_tests
    
    def show_progress_summary(self):
        """Show current progress toward 85% accuracy goal"""
        accuracy, total = self.calculate_running_accuracy()
        
        print(f"\n" + "🎯" + "="*78)
        print(f"📊 ACCURACY PROGRESS REPORT")
        print(f"="*80)
        print(f"   Tests completed: {total}")
        print(f"   Current accuracy: {accuracy:.1f}%")
        print(f"   Target accuracy: 85%")
        
        if accuracy >= 85:
            print(f"   🎉 TARGET ACHIEVED! Ready for batch processing!")
        elif total < 10:
            print(f"   📈 Need more tests (recommend 10+ for reliable measurement)")
        else:
            gap = 85 - accuracy
            print(f"   📊 Need {gap:.1f}% improvement to reach target")
        
        # Show breakdown
        correct = len([r for r in self.results_log if r.get('accuracy') == 'correct'])
        incorrect = len([r for r in self.results_log if r.get('accuracy') == 'incorrect'])
        unknown = len([r for r in self.results_log if r.get('accuracy') == 'unknown'])
        errors = len([r for r in self.results_log if r.get('accuracy') == 'error'])
        
        print(f"\n   Breakdown:")
        print(f"   ✅ Correct: {correct}")
        print(f"   ❌ Incorrect: {incorrect}")
        print(f"   ❓ Unknown: {unknown}")
        print(f"   💥 Errors: {errors}")
        print(f"="*80)

def main():
    """Main testing function"""
    
    print(f"🎯 Individual Producer Testing - Monitor Performance")
    print(f"="*80)
    print(f"💡 Purpose: Test individual PURE producers to monitor accuracy")
    print(f"🎯 Goal: Achieve 85% accuracy before batch processing")
    print(f"📝 You'll manually validate each result")
    print(f"🔗 BONUS: Also capturing Wikipedia, websites, roster pages, Instagram, Genius!")
    print(f"="*80)
    
    tester = IndividualTester()
    
    # Show producer statistics
    stats = tester.get_producer_statistics()
    print(f"\n📊 PRODUCER DATABASE STATISTICS:")
    print(f"   🎵 Total producers: {stats['total_producers']:,}")
    print(f"   🎤 Artist-producers: {stats['artist_producers']:,} ({stats['artist_producer_percentage']:.1f}%)")
    print(f"   🎛️  Pure producers: {stats['pure_producers']:,} (our search target)")
    print(f"   💡 Strategy: Search pure producers first, artist-producers later")
    
    while True:
        print(f"\n🤔 What would you like to do?")
        print(f"1. Test 5 random PURE producers (recommended)")
        print(f"2. Test 1 specific producer") 
        print(f"3. Show accuracy progress")
        print(f"4. View producer statistics")
        print(f"5. Test 5 random ARTIST-producers (for comparison)")
        print(f"6. Exit")
        
        choice = input("\nEnter choice (1-6): ").strip()
        
        if choice == "1":
            # Test 5 random producers
            producers = tester.get_random_producers(5)
            print(f"\n📋 Selected 5 random producers:")
            for i, prod in enumerate(producers, 1):
                print(f"   {i}. {prod['name']}")
            
            proceed = input(f"\nProceed with testing? (y/n): ").strip().lower()
            if proceed == 'y':
                for producer in producers:
                    tester.test_producer(producer)
                    
                    # Show running progress
                    tester.show_progress_summary()
                    
                    # Ask to continue
                    if producer != producers[-1]:  # Not the last one
                        cont = input(f"\nContinue to next producer? (y/n): ").strip().lower()
                        if cont != 'y':
                            break
        
        elif choice == "2":
            # Test specific producer
            name = input("Enter producer name: ").strip()
            if name:
                # Create mock producer record
                producer = {"id": 0, "name": name, "normalized_name": name.lower()}
                tester.test_producer(producer)
                tester.show_progress_summary()
        
        elif choice == "3":
            # Show progress
            tester.show_progress_summary()
        
        elif choice == "4":
            # Show producer statistics
            stats = tester.get_producer_statistics()
            print(f"\n📊 DETAILED PRODUCER STATISTICS:")
            print(f"   🎵 Total producers in database: {stats['total_producers']:,}")
            print(f"   🎤 Artist-producers (also recording artists): {stats['artist_producers']:,}")
            print(f"   🎛️  Pure producers (behind-the-scenes only): {stats['pure_producers']:,}")
            print(f"   📊 Artist-producer percentage: {stats['artist_producer_percentage']:.1f}%")
            print(f"\n💡 Our strategy:")
            print(f"   → Search PURE producers with 'producer publisher' queries")
            print(f"   → Search ARTIST-producers with 'artist publisher' queries later")
            print(f"   → This avoids duplication and maximizes efficiency")
        
        elif choice == "5":
            # Test 5 random artist-producers for comparison
            artist_producers = tester.get_random_artist_producers(5)
            print(f"\n📋 Selected 5 random ARTIST-PRODUCERS (for comparison):")
            for i, prod in enumerate(artist_producers, 1):
                print(f"   {i}. {prod['name']} (recording artist + producer)")
            
            print(f"\n💡 Note: These are artists who also produce. They should be")
            print(f"   searched as 'artist publisher' not 'producer publisher'")
            
            proceed = input(f"\nProceed with testing anyway? (y/n): ").strip().lower()
            if proceed == 'y':
                for producer in artist_producers:
                    tester.test_producer(producer)
                    
                    # Show running progress
                    tester.show_progress_summary()
                    
                    # Ask to continue
                    if producer != artist_producers[-1]:  # Not the last one
                        cont = input(f"\nContinue to next artist-producer? (y/n): ").strip().lower()
                        if cont != 'y':
                            break
        
        elif choice == "6":
            break
        
        else:
            print("❌ Invalid choice")

if __name__ == "__main__":
    main() 