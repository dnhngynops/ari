#!/usr/bin/env python3
"""
Manual Credit Addition Script
For songs where we can visually confirm credits but automated scraping failed
"""

import sqlite3
import logging
from typing import Dict, List
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DB_NAME = "music_industry.db"

class ManualCreditManager:
    """Manage manual credit additions to the database"""
    
    def __init__(self, db_name: str = DB_NAME):
        self.db_name = db_name
    
    def create_connection(self):
        """Create database connection"""
        try:
            conn = sqlite3.connect(self.db_name)
            conn.execute("PRAGMA foreign_keys = ON")
            return conn
        except sqlite3.Error as e:
            logger.error(f"Database connection failed: {e}")
            return None
    
    def get_or_create_songwriter(self, name: str, conn) -> int:
        """Get existing songwriter or create new one"""
        cursor = conn.cursor()
        
        # Normalize name for matching
        normalized_name = name.lower().strip()
        
        # Check if songwriter exists
        cursor.execute("SELECT id FROM songwriters WHERE normalized_name = ?", (normalized_name,))
        result = cursor.fetchone()
        
        if result:
            return result[0]
        else:
            # Create new songwriter
            cursor.execute("""
                INSERT INTO songwriters (name, normalized_name) 
                VALUES (?, ?)
            """, (name, normalized_name))
            return cursor.lastrowid
    
    def add_song_credits(self, song_title: str, artist_name: str, writers: List[str], producers: List[str] = None) -> bool:
        """Add credits to a specific song"""
        conn = self.create_connection()
        if not conn:
            return False
        
        try:
            cursor = conn.cursor()
            
            # Find the song
            cursor.execute("""
                SELECT id FROM songs 
                WHERE title = ? AND artist_name = ?
            """, (song_title, artist_name))
            
            song_result = cursor.fetchone()
            if not song_result:
                logger.error(f"Song not found: '{song_title}' by {artist_name}")
                return False
            
            song_id = song_result[0]
            logger.info(f"Found song: '{song_title}' by {artist_name} (ID: {song_id})")
            
            # Add writers
            if writers:
                for writer in writers:
                    writer = writer.strip()
                    if writer:
                        songwriter_id = self.get_or_create_songwriter(writer, conn)
                        cursor.execute("""
                            INSERT OR IGNORE INTO song_credits 
                            (song_id, songwriter_id, credit_type, source) 
                            VALUES (?, ?, 'writer', 'manual')
                        """, (song_id, songwriter_id))
                        logger.info(f"✅ Added writer: {writer}")
            
            # Add producers
            if producers:
                for producer in producers:
                    producer = producer.strip()
                    if producer:
                        songwriter_id = self.get_or_create_songwriter(producer, conn)
                        cursor.execute("""
                            INSERT OR IGNORE INTO song_credits 
                            (song_id, songwriter_id, credit_type, source) 
                            VALUES (?, ?, 'producer', 'manual')
                        """, (song_id, songwriter_id))
                        logger.info(f"✅ Added producer: {producer}")
            
            conn.commit()
            logger.info(f"🎯 Successfully added credits for '{song_title}'")
            return True
            
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    def add_multiple_credits(self, credits_data: List[Dict]) -> Dict:
        """Add credits for multiple songs"""
        stats = {
            'processed': 0,
            'successful': 0,
            'failed': 0,
            'errors': []
        }
        
        for credit_info in credits_data:
            try:
                success = self.add_song_credits(
                    credit_info['title'],
                    credit_info['artist'],
                    credit_info['writers'],
                    credit_info.get('producers', [])
                )
                
                if success:
                    stats['successful'] += 1
                else:
                    stats['failed'] += 1
                    
                stats['processed'] += 1
                
            except Exception as e:
                error_msg = f"Error processing {credit_info.get('title', 'Unknown')}: {e}"
                logger.error(error_msg)
                stats['errors'].append(error_msg)
                stats['failed'] += 1
        
        return stats

def main():
    """Main function to add known credits"""
    
    manager = ManualCreditManager()
    
    # Credits we can visually confirm from the screenshot and other sources
    known_credits = [
        {
            'title': "There Ain't a Bar",
            'artist': "Drew Green",
            'writers': ["Drew Green", "Mark Trussell", "Reid Isbell"],
            'producers': ["Mark Trussell"]
        },
        {
            'title': "Makeup",
            'artist': "The Bends",
            'writers': ["Hayden Field"],
            'producers': []  # No producer listed in the screenshot
        },
        # Add more as we discover them
    ]
    
    print("🎵 Manual Credit Addition Tool")
    print("=" * 50)
    print(f"Adding credits for {len(known_credits)} songs...")
    
    stats = manager.add_multiple_credits(known_credits)
    
    print("\n📊 Results:")
    print(f"   Processed: {stats['processed']}")
    print(f"   Successful: {stats['successful']}")
    print(f"   Failed: {stats['failed']}")
    
    if stats['errors']:
        print("\n❌ Errors:")
        for error in stats['errors']:
            print(f"   {error}")

if __name__ == "__main__":
    main() 