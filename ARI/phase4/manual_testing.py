"""
Phase 4 Manual Testing Script

This script allows manual testing of the publisher finder functionality 
without browser automation issues, focusing on accuracy validation.
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict
import os
import sys

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

class ManualTesting:
    """Manual testing framework for publisher finder accuracy"""
    
    def __init__(self):
        self.db_path = "../data/music_industry_production.db"
        self.results = []
        
    def get_test_sample(self, sample_size: int = 10, category: str = "songwriters") -> List[Dict]:
        """Get a sample of artists/songwriters/producers for testing"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            if category == "artists":
                query = """
                SELECT DISTINCT a.id, a.name, a.normalized_name
                FROM artists a
                ORDER BY RANDOM()
                LIMIT ?
                """
            elif category == "producers":
                query = """
                SELECT DISTINCT s.id, s.name, s.normalized_name
                FROM songwriters s
                JOIN song_credits sc ON s.id = sc.songwriter_id
                WHERE sc.credit_type = 'producer'
                ORDER BY RANDOM()
                LIMIT ?
                """
            else:  # songwriters
                query = """
                SELECT DISTINCT s.id, s.name, s.normalized_name
                FROM songwriters s
                ORDER BY RANDOM()
                LIMIT ?
                """
            
            cursor.execute(query, (sample_size,))
            results = cursor.fetchall()
            return [dict(row) for row in results]
    
    def test_publisher_finder_manual(self, test_name: str):
        """Manual testing of publisher finder with user validation"""
        
        print(f"\n🧪 Manual Testing: {test_name}")
        print("=" * 60)
        
        # Get test sample
        sample = self.get_test_sample(10, "songwriters")
        
        print(f"📋 Test Sample ({len(sample)} songwriters):")
        for i, item in enumerate(sample, 1):
            print(f"   {i}. {item['name']}")
        
        print("\n🔍 Testing Instructions:")
        print("For each songwriter, I'll show you what our system would search for.")
        print("You can then manually verify if the search terms are appropriate.")
        print("This helps us validate our search strategy before automation.")
        
        results = {
            "test_name": test_name,
            "timestamp": datetime.now().isoformat(),
            "sample_size": len(sample),
            "results": [],
            "search_terms_quality": 0,
            "expected_accuracy": 0
        }
        
        search_terms_good = 0
        
        for i, item in enumerate(sample, 1):
            print(f"\n--- Testing {i}/{len(sample)}: {item['name']} ---")
            
            # Generate search terms (same as publisher finder)
            search_queries = [
                f"{item['name']} songwriter publisher",
                f"{item['name']} music publisher",
                f"{item['name']} publishing deal",
                f"{item['name']} record label publisher"
            ]
            
            print("🔍 Search terms that would be used:")
            for j, query in enumerate(search_queries, 1):
                print(f"   {j}. \"{query}\"")
            
            # Manual validation
            print("\n❓ Questions:")
            print("   A. Are these search terms appropriate? (y/n)")
            print("   B. Do you expect these to find the correct publisher? (y/n)")
            print("   C. What publisher do you expect to find? (or 'unknown')")
            
            search_appropriate = input("   A: ").lower().strip() == 'y'
            expect_success = input("   B: ").lower().strip() == 'y'
            expected_publisher = input("   C: ").strip()
            
            if search_appropriate:
                search_terms_good += 1
            
            results["results"].append({
                "name": item['name'],
                "search_terms": search_queries,
                "search_appropriate": search_appropriate,
                "expect_success": expect_success,
                "expected_publisher": expected_publisher,
                "notes": f"Manual validation for {item['name']}"
            })
        
        # Calculate metrics
        results["search_terms_quality"] = (search_terms_good / len(sample)) * 100
        results["expected_accuracy"] = (sum(1 for r in results["results"] if r["expect_success"]) / len(sample)) * 100
        
        # Save results
        filename = f"data/manual_test_{test_name.replace(' ', '_').lower()}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        
        # Summary
        print(f"\n✅ Manual Testing Complete!")
        print(f"   Search Terms Quality: {results['search_terms_quality']:.1f}%")
        print(f"   Expected Accuracy: {results['expected_accuracy']:.1f}%")
        print(f"   Results saved to: {filename}")
        
        return results
    
    def create_known_publisher_test_set(self):
        """Create a test set with known publishers for validation"""
        
        print("\n🎯 Creating Known Publisher Test Set")
        print("=" * 60)
        
        # Common known publishers and their artists
        known_publishers = {
            "Universal Music Publishing Group": [
                "Taylor Swift", "Drake", "The Weeknd", "Billie Eilish"
            ],
            "Sony/ATV Music Publishing": [
                "Beyoncé", "John Legend", "Alicia Keys", "Ed Sheeran"
            ],
            "Warner Chappell Music": [
                "Bruno Mars", "Katy Perry", "Green Day", "Red Hot Chili Peppers"
            ],
            "BMG Rights Management": [
                "Kylie Minogue", "Duran Duran", "Iron Maiden"
            ]
        }
        
        test_set = []
        
        print("📋 Known Publisher Test Set:")
        for publisher, artists in known_publishers.items():
            print(f"\n{publisher}:")
            for artist in artists:
                print(f"   - {artist}")
                test_set.append({
                    "name": artist,
                    "expected_publisher": publisher,
                    "confidence": "high",
                    "source": "industry_knowledge"
                })
        
        # Save test set
        filename = f"data/known_publisher_test_set_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(test_set, f, indent=2)
        
        print(f"\n✅ Known Publisher Test Set Created!")
        print(f"   Total test cases: {len(test_set)}")
        print(f"   Test set saved to: {filename}")
        
        return test_set
    
    def suggest_testing_strategy(self):
        """Suggest a comprehensive testing strategy"""
        
        strategy = {
            "phase_1": {
                "title": "Manual Search Term Validation",
                "description": "Validate that our search terms are appropriate",
                "method": "Manual review of search queries",
                "target": "100% appropriate search terms",
                "sample_size": 10
            },
            "phase_2": {
                "title": "Known Publisher Validation",
                "description": "Test against artists with known publishers",
                "method": "Compare results with industry knowledge",
                "target": "85% accuracy on known publishers",
                "sample_size": 20
            },
            "phase_3": {
                "title": "Browser Automation Fix",
                "description": "Fix Chrome browser compatibility issues",
                "method": "Technical debugging and configuration",
                "target": "Stable browser automation",
                "sample_size": "N/A"
            },
            "phase_4": {
                "title": "Full Batch Testing",
                "description": "Run automated batch processing",
                "method": "Automated processing with validation",
                "target": "85% accuracy on full batches",
                "sample_size": 100
            }
        }
        
        return strategy


def main():
    """Main function for manual testing"""
    
    print("🧪 Phase 4 Manual Testing Framework")
    print("=" * 60)
    
    testing = ManualTesting()
    
    print("🤔 What would you like to do?")
    print("1. Test search term quality (manual validation)")
    print("2. Create known publisher test set")
    print("3. See testing strategy recommendation")
    print("4. Run sample database query")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == "1":
        test_name = input("Enter test name (e.g., 'Search Terms Quality'): ").strip()
        testing.test_publisher_finder_manual(test_name)
        
    elif choice == "2":
        testing.create_known_publisher_test_set()
        
    elif choice == "3":
        strategy = testing.suggest_testing_strategy()
        print("\n📋 Recommended Testing Strategy:")
        for phase_name, phase_info in strategy.items():
            print(f"\n{phase_name.upper()}: {phase_info['title']}")
            print(f"   Description: {phase_info['description']}")
            print(f"   Method: {phase_info['method']}")
            print(f"   Target: {phase_info['target']}")
            print(f"   Sample Size: {phase_info['sample_size']}")
            
    elif choice == "4":
        sample = testing.get_test_sample(5, "songwriters")
        print("\n📋 Sample Database Query (5 songwriters):")
        for i, item in enumerate(sample, 1):
            print(f"   {i}. {item['name']}")
        print(f"\nTotal songwriters available: 3,146")
        
    else:
        print("\n❌ Invalid choice. Please run the script again.")


if __name__ == "__main__":
    main() 