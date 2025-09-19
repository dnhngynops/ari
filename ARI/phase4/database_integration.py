"""
Phase 4 Database Integration for Publisher Finder

This module handles:
1. Extracting artists, songwriters, and producers from the database
2. Running publisher searches in batches of 10
3. Storing results back to the database
4. Tracking progress and success rates
"""

import sqlite3
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from publisher_finder import PublisherSearch

# Database configuration
DATABASE_PATH = "../data/music_industry_production.db"

class DatabaseIntegration:
    """Handles database operations for publisher finder"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.publisher_search = PublisherSearch(headless=False)  # Visible for testing
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('phase4_batch_processing.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def get_database_connection(self) -> sqlite3.Connection:
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def get_unprocessed_artists(self, limit: int = 10) -> List[Dict]:
        """Get artists without publisher information"""
        with self.get_database_connection() as conn:
            cursor = conn.cursor()
            
            # Get artists not in songwriter_publishers table
            query = """
            SELECT DISTINCT a.id, a.name, a.normalized_name
            FROM artists a
            LEFT JOIN songwriter_publishers sp ON a.id = sp.songwriter_id
            WHERE sp.songwriter_id IS NULL
            ORDER BY a.name
            LIMIT ?
            """
            
            cursor.execute(query, (limit,))
            results = cursor.fetchall()
            
            return [dict(row) for row in results]
    
    def get_unprocessed_songwriters(self, limit: int = 10) -> List[Dict]:
        """Get songwriters without publisher information"""
        with self.get_database_connection() as conn:
            cursor = conn.cursor()
            
            # Get songwriters not in songwriter_publishers table
            query = """
            SELECT DISTINCT s.id, s.name, s.normalized_name
            FROM songwriters s
            LEFT JOIN songwriter_publishers sp ON s.id = sp.songwriter_id
            WHERE sp.songwriter_id IS NULL
            ORDER BY s.name
            LIMIT ?
            """
            
            cursor.execute(query, (limit,))
            results = cursor.fetchall()
            
            return [dict(row) for row in results]
    
    def get_unprocessed_producers(self, limit: int = 10) -> List[Dict]:
        """Get producers (from song_credits) without publisher information"""
        with self.get_database_connection() as conn:
            cursor = conn.cursor()
            
            # Get producers from song_credits who aren't in songwriter_publishers
            query = """
            SELECT DISTINCT s.id, s.name, s.normalized_name
            FROM songwriters s
            JOIN song_credits sc ON s.id = sc.songwriter_id
            LEFT JOIN songwriter_publishers sp ON s.id = sp.songwriter_id
            WHERE sc.credit_type = 'producer'
            AND sp.songwriter_id IS NULL
            ORDER BY s.name
            LIMIT ?
            """
            
            cursor.execute(query, (limit,))
            results = cursor.fetchall()
            
            return [dict(row) for row in results]
    
    def create_publisher_if_not_exists(self, publisher_name: str, publisher_type: str = "unknown") -> int:
        """Create a publisher in the database if it doesn't exist"""
        with self.get_database_connection() as conn:
            cursor = conn.cursor()
            
            # Check if publisher already exists
            cursor.execute(
                "SELECT id FROM publishers WHERE name = ? OR normalized_name = ?",
                (publisher_name, publisher_name.lower())
            )
            existing = cursor.fetchone()
            
            if existing:
                return existing['id']
            
            # Create new publisher
            cursor.execute("""
                INSERT INTO publishers (name, normalized_name, publisher_type, created_at, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """, (publisher_name, publisher_name.lower(), publisher_type))
            
            conn.commit()
            publisher_id = cursor.lastrowid
            
            self.logger.info(f"Created new publisher: {publisher_name} (ID: {publisher_id})")
            return publisher_id
    
    def store_publisher_relationship(self, songwriter_id: int, publisher_id: int, 
                                   confidence_score: float, source: str, source_url: str) -> bool:
        """Store a songwriter-publisher relationship"""
        with self.get_database_connection() as conn:
            cursor = conn.cursor()
            
            # Check if relationship already exists
            cursor.execute("""
                SELECT id FROM songwriter_publishers 
                WHERE songwriter_id = ? AND publisher_id = ?
            """, (songwriter_id, publisher_id))
            
            existing = cursor.fetchone()
            if existing:
                self.logger.info(f"Relationship already exists: songwriter {songwriter_id} -> publisher {publisher_id}")
                return False
            
            # Insert new relationship
            cursor.execute("""
                INSERT INTO songwriter_publishers 
                (songwriter_id, publisher_id, confidence_score, source, source_url, created_at)
                VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (songwriter_id, publisher_id, confidence_score, source, source_url))
            
            conn.commit()
            
            self.logger.info(f"Stored relationship: songwriter {songwriter_id} -> publisher {publisher_id} (confidence: {confidence_score})")
            return True
    
    def process_batch(self, batch_type: str = "songwriters", batch_size: int = 10) -> Dict:
        """Process a batch of artists/songwriters/producers"""
        
        # Get the batch
        if batch_type == "artists":
            batch = self.get_unprocessed_artists(batch_size)
        elif batch_type == "producers":
            batch = self.get_unprocessed_producers(batch_size)
        else:
            batch = self.get_unprocessed_songwriters(batch_size)
        
        if not batch:
            self.logger.info(f"No unprocessed {batch_type} found")
            return {"total": 0, "processed": 0, "success": 0, "results": []}
        
        self.logger.info(f"Processing batch of {len(batch)} {batch_type}")
        
        results = {
            "total": len(batch),
            "processed": 0,
            "success": 0,
            "results": [],
            "batch_type": batch_type,
            "timestamp": datetime.now().isoformat()
        }
        
        for item in batch:
            self.logger.info(f"Processing {item['name']}...")
            
            try:
                # Search for publishers
                publisher_results = self.publisher_search.search_for_artist(item['name'])
                
                results["processed"] += 1
                
                if publisher_results:
                    self.logger.info(f"Found {len(publisher_results)} publisher(s) for {item['name']}")
                    
                    # Store the top result (highest confidence)
                    top_result = publisher_results[0]
                    
                    # Create publisher if it doesn't exist
                    publisher_id = self.create_publisher_if_not_exists(
                        top_result['publisher'], 
                        "major" if top_result['confidence'] > 0.9 else "indie"
                    )
                    
                    # Store relationship
                    success = self.store_publisher_relationship(
                        item['id'],
                        publisher_id,
                        top_result['confidence'],
                        top_result['source'],
                        top_result.get('url', '')
                    )
                    
                    if success:
                        results["success"] += 1
                    
                    # Store full results for analysis
                    results["results"].append({
                        "name": item['name'],
                        "publishers_found": len(publisher_results),
                        "top_publisher": top_result['publisher'],
                        "top_confidence": top_result['confidence'],
                        "source": top_result['source'],
                        "all_results": publisher_results
                    })
                    
                else:
                    self.logger.info(f"No publishers found for {item['name']}")
                    results["results"].append({
                        "name": item['name'],
                        "publishers_found": 0,
                        "top_publisher": None,
                        "top_confidence": 0,
                        "source": None,
                        "all_results": []
                    })
                    
            except Exception as e:
                self.logger.error(f"Error processing {item['name']}: {str(e)}")
                results["results"].append({
                    "name": item['name'],
                    "error": str(e),
                    "publishers_found": 0,
                    "top_publisher": None,
                    "top_confidence": 0,
                    "source": None,
                    "all_results": []
                })
        
        # Calculate success rate
        success_rate = (results["success"] / results["processed"]) * 100 if results["processed"] > 0 else 0
        results["success_rate"] = success_rate
        
        self.logger.info(f"Batch complete: {results['success']}/{results['processed']} ({success_rate:.1f}% success rate)")
        
        return results
    
    def save_batch_results(self, results: Dict, filename: str = None) -> str:
        """Save batch results to JSON file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"data/batch_results_{results['batch_type']}_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        
        self.logger.info(f"Batch results saved to {filename}")
        return filename
    
    def get_processing_summary(self) -> Dict:
        """Get summary of processing progress"""
        with self.get_database_connection() as conn:
            cursor = conn.cursor()
            
            # Get total counts
            cursor.execute("SELECT COUNT(*) as total FROM artists")
            total_artists = cursor.fetchone()['total']
            
            cursor.execute("SELECT COUNT(*) as total FROM songwriters")
            total_songwriters = cursor.fetchone()['total']
            
            cursor.execute("SELECT COUNT(DISTINCT songwriter_id) as total FROM song_credits WHERE credit_type = 'producer'")
            total_producers = cursor.fetchone()['total']
            
            # Get processed counts
            cursor.execute("SELECT COUNT(DISTINCT songwriter_id) as processed FROM songwriter_publishers")
            processed_count = cursor.fetchone()['processed']
            
            cursor.execute("SELECT COUNT(*) as total_relationships FROM songwriter_publishers")
            total_relationships = cursor.fetchone()['total_relationships']
            
            cursor.execute("SELECT COUNT(*) as total_publishers FROM publishers")
            total_publishers = cursor.fetchone()['total_publishers']
            
            return {
                "total_artists": total_artists,
                "total_songwriters": total_songwriters,
                "total_producers": total_producers,
                "processed_count": processed_count,
                "total_relationships": total_relationships,
                "total_publishers": total_publishers,
                "completion_rate": (processed_count / total_songwriters) * 100 if total_songwriters > 0 else 0
            }

def main():
    """Main function for running batch processing"""
    
    # Initialize database integration
    db_integration = DatabaseIntegration()
    
    print("🎯 Phase 4: Publisher Finder - Database Integration")
    print("=" * 60)
    
    # Show current status
    summary = db_integration.get_processing_summary()
    print(f"📊 Current Status:")
    print(f"   Total Artists: {summary['total_artists']:,}")
    print(f"   Total Songwriters: {summary['total_songwriters']:,}")
    print(f"   Total Producers: {summary['total_producers']:,}")
    print(f"   Processed: {summary['processed_count']:,}")
    print(f"   Publisher Relationships: {summary['total_relationships']:,}")
    print(f"   Total Publishers: {summary['total_publishers']:,}")
    print(f"   Completion Rate: {summary['completion_rate']:.1f}%")
    print()
    
    # Process a batch
    print("🔄 Processing batch of 10 songwriters...")
    results = db_integration.process_batch("songwriters", 10)
    
    # Save results
    results_file = db_integration.save_batch_results(results)
    
    # Display summary
    print("\n✅ Batch Processing Complete!")
    print(f"   Processed: {results['processed']}")
    print(f"   Success: {results['success']}")
    print(f"   Success Rate: {results['success_rate']:.1f}%")
    print(f"   Results saved to: {results_file}")
    
    # Show individual results
    print("\n📋 Individual Results:")
    for i, result in enumerate(results["results"], 1):
        print(f"   {i}. {result['name']}")
        if result.get('top_publisher'):
            print(f"      └─ {result['top_publisher']} (confidence: {result['top_confidence']:.2f})")
        else:
            print(f"      └─ No publisher found")

if __name__ == "__main__":
    main() 