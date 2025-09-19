#!/usr/bin/env python3
"""
Phase 2 Re-Process All Songs
Re-process ALL songs (including those with existing credits) to ensure complete credit extraction
after fixing the Spotify credit extraction bug.
"""

import os
import sys
import sqlite3
import time
from datetime import datetime
from typing import Dict, List, Tuple, Optional

# Add project paths
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, "src"))

from phase2.aggregators.optimized_credit_aggregator import get_optimized_production_credits
from core.config.database_config import DATABASE_PATH

class Phase2ReprocessAllSongs:
    """Re-process ALL songs for complete credit extraction"""
    
    def __init__(self, db_name: str = None):
        self.db_name = db_name or DATABASE_PATH
        self.session_name = f"Phase2_Reprocess_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
    def create_connection(self):
        """Create database connection"""
        try:
            conn = sqlite3.connect(self.db_name, timeout=20)
            conn.execute("PRAGMA foreign_keys = ON")
            return conn
        except sqlite3.Error as e:
            print(f"❌ Database connection failed: {e}")
            return None
    
    def get_all_songs(self) -> List[Tuple]:
        """Get ALL songs from database for re-processing"""
        conn = self.create_connection()
        if not conn:
            return []
        
        try:
            cursor = conn.cursor()
            
            # Get ALL songs, regardless of whether they have credits
            cursor.execute("""
                SELECT DISTINCT s.id, s.title, s.artist_name, s.spotify_id
                FROM songs s
                ORDER BY s.id
            """)
            
            return cursor.fetchall()
            
        except Exception as e:
            print(f"❌ Error getting songs: {e}")
            return []
        finally:
            conn.close()
    
    def clear_existing_credits(self, song_id: int) -> bool:
        """Clear existing credits for a song to ensure fresh extraction"""
        conn = self.create_connection()
        if not conn:
            return False
        
        try:
            cursor = conn.cursor()
            
            # Delete existing song credits
            cursor.execute("DELETE FROM song_credits WHERE song_id = ?", (song_id,))
            
            # Note: We don't delete songwriters themselves as they might be used by other songs
            
            conn.commit()
            return True
            
        except Exception as e:
            print(f"❌ Error clearing credits for song {song_id}: {e}")
            return False
        finally:
            conn.close()
    
    def save_credits_to_database(self, song_id: int, credits_result: Dict) -> bool:
        """Save extracted credits to the database"""
        conn = self.create_connection()
        if not conn:
            return False
        
        try:
            cursor = conn.cursor()
            
            # Parse writers and producers
            writers = []
            producers = []
            
            if credits_result.get('writers') and credits_result['writers'] != 'Information not available':
                writers = [w.strip() for w in credits_result['writers'].split(',') if w.strip()]
            
            if credits_result.get('producers') and credits_result['producers'] != 'Information not available':
                producers = [p.strip() for p in credits_result['producers'].split(',') if p.strip()]
            
            # Store songwriters and credits
            for writer in writers:
                # Get or create songwriter
                cursor.execute("SELECT id FROM songwriters WHERE name = ?", (writer,))
                songwriter_result = cursor.fetchone()
                
                if songwriter_result:
                    songwriter_id = songwriter_result[0]
                else:
                    cursor.execute(
                        "INSERT INTO songwriters (name, created_at) VALUES (?, ?)",
                        (writer, datetime.now())
                    )
                    songwriter_id = cursor.lastrowid
                
                # Create song credit relationship
                cursor.execute("""
                    INSERT OR REPLACE INTO song_credits (song_id, songwriter_id, credit_type, source, created_at)
                    VALUES (?, ?, ?, ?, ?)
                """, (song_id, songwriter_id, 'writer', credits_result.get('source', 'unknown'), datetime.now()))
            
            # Store producers
            for producer in producers:
                # Get or create songwriter (producers are also stored in songwriters table)
                cursor.execute("SELECT id FROM songwriters WHERE name = ?", (producer,))
                songwriter_result = cursor.fetchone()
                
                if songwriter_result:
                    songwriter_id = songwriter_result[0]
                else:
                    cursor.execute(
                        "INSERT INTO songwriters (name, created_at) VALUES (?, ?)",
                        (producer, datetime.now())
                    )
                    songwriter_id = cursor.lastrowid
                
                # Create song credit relationship
                cursor.execute("""
                    INSERT OR REPLACE INTO song_credits (song_id, songwriter_id, credit_type, source, created_at)
                    VALUES (?, ?, ?, ?, ?)
                """, (song_id, songwriter_id, 'producer', credits_result.get('source', 'unknown'), datetime.now()))
            
            conn.commit()
            return True
            
        except Exception as e:
            print(f"❌ Error saving credits for song {song_id}: {e}")
            return False
        finally:
            conn.close()
    
    def process_all_songs(self, batch_size: int = 25, max_songs: Optional[int] = None) -> Dict:
        """Re-process ALL songs to extract complete credits"""
        
        print(f"🔄 PHASE 2 RE-PROCESS ALL SONGS - {self.session_name}")
        print("=" * 70)
        print("🎯 This will re-process ALL songs to ensure complete credit extraction")
        print("🔧 Using the FIXED Spotify extraction logic")
        
        # Get all songs
        songs_to_process = self.get_all_songs()
        
        if not songs_to_process:
            print("❌ No songs found!")
            return {
                'total_songs': 0,
                'processed': 0,
                'successful': 0,
                'failed': 0,
                'session_name': self.session_name
            }
        
        total_songs = len(songs_to_process)
        if max_songs:
            songs_to_process = songs_to_process[:max_songs]
            total_songs = len(songs_to_process)
        
        print(f"📊 Found {total_songs} songs to re-process")
        print(f"🎯 Processing in batches of {batch_size}")
        
        # Process statistics
        processed = 0
        successful = 0
        failed = 0
        start_time = time.time()
        
        for i in range(0, total_songs, batch_size):
            batch = songs_to_process[i:i + batch_size]
            batch_num = (i // batch_size) + 1
            total_batches = (total_songs + batch_size - 1) // batch_size
            
            print(f"\n📦 BATCH {batch_num}/{total_batches} ({len(batch)} songs)")
            print("-" * 50)
            
            for j, (song_id, title, artist, spotify_id) in enumerate(batch):
                song_num = i + j + 1
                print(f"   {song_num:3d}/{total_songs}: {title} by {artist}")
                
                try:
                    # Clear existing credits first
                    self.clear_existing_credits(song_id)
                    
                    # Extract credits using the updated aggregator
                    credits_result = get_optimized_production_credits(
                        title, 
                        artist, 
                        use_vision=False,  # Start without vision for speed
                        debug=False  # Disable debug for clean output
                    )
                    
                    if credits_result:
                        # Save to database
                        if self.save_credits_to_database(song_id, credits_result):
                            successful += 1
                            writers = credits_result.get('writers', 'N/A')
                            producers = credits_result.get('producers', 'N/A')
                            source = credits_result.get('source', 'N/A')
                            
                            print(f"      ✅ Success ({source}): W: {writers[:50]}{'...' if len(writers) > 50 else ''}")
                            print(f"                            P: {producers[:50]}{'...' if len(producers) > 50 else ''}")
                        else:
                            failed += 1
                            print(f"      ❌ Database error")
                    else:
                        failed += 1
                        print(f"      ❌ No credits found")
                    
                    processed += 1
                    
                    # Brief pause to avoid overwhelming APIs
                    time.sleep(1)
                    
                except Exception as e:
                    failed += 1
                    processed += 1
                    print(f"      ❌ Error: {e}")
            
            # Batch complete - show progress
            elapsed = time.time() - start_time
            rate = processed / elapsed if elapsed > 0 else 0
            eta = (total_songs - processed) / rate if rate > 0 else 0
            
            print(f"\n📈 Batch {batch_num} complete:")
            print(f"   • Processed: {processed}/{total_songs} ({processed/total_songs*100:.1f}%)")
            print(f"   • Successful: {successful} ({successful/processed*100:.1f}% success rate)")
            print(f"   • Failed: {failed}")
            print(f"   • Rate: {rate:.1f} songs/min")
            print(f"   • ETA: {eta/60:.1f} minutes remaining")
        
        # Final results
        total_time = time.time() - start_time
        
        print(f"\n🎉 PHASE 2 RE-PROCESSING COMPLETE!")
        print("=" * 50)
        print(f"📊 Final Results:")
        print(f"   • Total songs: {total_songs}")
        print(f"   • Processed: {processed}")
        print(f"   • Successful: {successful} ({successful/processed*100:.1f}% success rate)")
        print(f"   • Failed: {failed}")
        print(f"   • Total time: {total_time/60:.1f} minutes")
        print(f"   • Average rate: {processed/(total_time/60):.1f} songs/min")
        
        return {
            'total_songs': total_songs,
            'processed': processed,
            'successful': successful,
            'failed': failed,
            'session_name': self.session_name,
            'duration_minutes': total_time / 60,
            'success_rate': successful / processed * 100 if processed > 0 else 0
        }
    
    def show_current_status(self):
        """Show current database status for credits"""
        conn = self.create_connection()
        if not conn:
            return
        
        try:
            cursor = conn.cursor()
            
            print("📊 CURRENT CREDIT STATUS (BEFORE RE-PROCESSING)")
            print("=" * 50)
            
            # Count songs with and without credits
            cursor.execute("SELECT COUNT(*) FROM songs")
            total_songs = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(DISTINCT s.id) 
                FROM songs s 
                JOIN song_credits sc ON s.id = sc.song_id
            """)
            songs_with_credits = cursor.fetchone()[0]
            
            songs_without_credits = total_songs - songs_with_credits
            
            print(f"🎵 Total songs: {total_songs}")
            print(f"✅ Songs with credits: {songs_with_credits}")
            print(f"❌ Songs without credits: {songs_without_credits}")
            print(f"📈 Coverage: {songs_with_credits/total_songs*100:.1f}%")
            
            # Count songwriters and credit types
            cursor.execute("SELECT COUNT(*) FROM songwriters")
            total_songwriters = cursor.fetchone()[0]
            
            cursor.execute("SELECT credit_type, COUNT(*) FROM song_credits GROUP BY credit_type")
            credit_breakdown = cursor.fetchall()
            
            print(f"\n👥 Total songwriters: {total_songwriters}")
            print(f"📝 Credit breakdown:")
            for credit_type, count in credit_breakdown:
                print(f"   • {credit_type}: {count}")
            
            # Show credit sources
            cursor.execute("SELECT source, COUNT(*) FROM song_credits GROUP BY source")
            source_breakdown = cursor.fetchall()
            
            print(f"\n🔗 Credit sources:")
            for source, count in source_breakdown:
                print(f"   • {source}: {count}")
            
        except Exception as e:
            print(f"❌ Error getting status: {e}")
        finally:
            conn.close()

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Phase 2 Re-Process All Songs')
    parser.add_argument('--batch-size', type=int, default=25, help='Batch size for processing')
    parser.add_argument('--max-songs', type=int, help='Maximum songs to process (for testing)')
    parser.add_argument('--status', action='store_true', help='Show current status only')
    
    args = parser.parse_args()
    
    processor = Phase2ReprocessAllSongs()
    
    if args.status:
        processor.show_current_status()
    else:
        processor.process_all_songs(args.batch_size, args.max_songs)

if __name__ == "__main__":
    main() 