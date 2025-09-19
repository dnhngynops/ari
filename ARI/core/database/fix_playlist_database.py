#!/usr/bin/env python3
"""
Database Correction Script for Playlist URL Mix-ups
Fixes incorrect playlist names associated with Spotify IDs
"""

import sqlite3
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DB_NAME = "music_industry.db"

def create_connection():
    """Create database connection"""
    try:
        conn = sqlite3.connect(DB_NAME, timeout=20)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn
    except sqlite3.Error as e:
        logger.error(f"Database connection failed: {e}")
        return None

def backup_database():
    """Create a backup before making corrections"""
    backup_name = f"{DB_NAME}.backup_corrections_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    try:
        import shutil
        shutil.copy2(DB_NAME, backup_name)
        logger.info(f"✅ Database backed up to: {backup_name}")
        return backup_name
    except Exception as e:
        logger.error(f"❌ Backup failed: {e}")
        return None

def fix_playlist_names():
    """Fix the incorrect playlist names in the database"""
    
    # Mapping of Spotify ID to correct playlist name
    corrections = {
        # Charts section corrections
        '0LcdYl5suJyMcsuBtearEn': 'Billboard Hot 100',  # Was incorrectly labeled as "Hot Country"
        '68q0MvEM2hTAfeIWTM1l6t': 'Today\'s Top Hits',  # Was incorrectly labeled as "Viral Hits" 
        '3cS7jw5qz9kNc2Bs0q4MAD': 'Top 50 - Global',    # Was incorrectly labeled as "New Boots"
        
        # These were incorrectly assigned to wrong playlists:
        '7BSMZt3wQyox87JmmFCbBF': 'New Boots',          # Was incorrectly labeled as "Billboard Hot 100"
        '6jbQmcdJpor6H1VnuDPsvN': 'New Noise',          # Was incorrectly labeled as "Today's Top Hits"
        '71AG9IidPT5ncH772RJlF1': 'Pop Rising',         # Was incorrectly labeled as "Top 50 - Global"
    }
    
    logger.info("🔄 Starting playlist name corrections...")
    
    conn = create_connection()
    if not conn:
        logger.error("Failed to connect to database")
        return False
    
    try:
        cursor = conn.cursor()
        
        # Show current state
        logger.info("📊 Current playlist names in database:")
        for spotify_id, correct_name in corrections.items():
            cursor.execute("SELECT name FROM playlists WHERE spotify_id = ?", (spotify_id,))
            result = cursor.fetchone()
            if result:
                current_name = result[0]
                logger.info(f"  {spotify_id}: '{current_name}' → should be '{correct_name}'")
        
        # Apply corrections
        corrections_made = 0
        for spotify_id, correct_name in corrections.items():
            cursor.execute("""
                UPDATE playlists 
                SET name = ?, updated_at = ?
                WHERE spotify_id = ?
            """, (correct_name, datetime.now(), spotify_id))
            
            if cursor.rowcount > 0:
                corrections_made += 1
                logger.info(f"✅ Fixed: {spotify_id} → '{correct_name}'")
            else:
                logger.warning(f"⚠️ No playlist found with ID: {spotify_id}")
        
        # Update playlist snapshots too
        logger.info("🔄 Updating playlist snapshots...")
        for spotify_id, correct_name in corrections.items():
            cursor.execute("""
                UPDATE playlist_snapshots 
                SET name = ?
                WHERE playlist_id = (
                    SELECT id FROM playlists WHERE spotify_id = ?
                )
            """, (correct_name, spotify_id))
            
            if cursor.rowcount > 0:
                logger.info(f"✅ Updated snapshots for: '{correct_name}'")
        
        conn.commit()
        logger.info(f"🎉 Successfully applied {corrections_made} playlist name corrections!")
        return True
        
    except sqlite3.Error as e:
        logger.error(f"❌ Error applying corrections: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def verify_corrections():
    """Verify the corrections were applied correctly"""
    logger.info("🔍 Verifying corrections...")
    
    conn = create_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        
        # Check the corrected playlists
        expected_names = {
            '0LcdYl5suJyMcsuBtearEn': 'Billboard Hot 100',
            '68q0MvEM2hTAfeIWTM1l6t': 'Today\'s Top Hits',
            '3cS7jw5qz9kNc2Bs0q4MAD': 'Top 50 - Global',
            '7BSMZt3wQyox87JmmFCbBF': 'New Boots',
            '6jbQmcdJpor6H1VnuDPsvN': 'New Noise',
            '71AG9IidPT5ncH772RJlF1': 'Pop Rising',
        }
        
        all_correct = True
        for spotify_id, expected_name in expected_names.items():
            cursor.execute("SELECT name FROM playlists WHERE spotify_id = ?", (spotify_id,))
            result = cursor.fetchone()
            
            if result and result[0] == expected_name:
                logger.info(f"✅ Verified: {spotify_id} = '{expected_name}'")
            else:
                actual_name = result[0] if result else "NOT FOUND"
                logger.error(f"❌ Mismatch: {spotify_id} = '{actual_name}', expected '{expected_name}'")
                all_correct = False
        
        if all_correct:
            logger.info("🎉 All corrections verified successfully!")
        else:
            logger.error("❌ Some corrections were not applied properly")
            
        return all_correct
        
    except sqlite3.Error as e:
        logger.error(f"❌ Error verifying corrections: {e}")
        return False
    finally:
        conn.close()

def main():
    """Run the correction process"""
    print("🔧 Playlist Database Correction Script")
    print("=" * 50)
    print("This will fix the playlist name mix-ups identified in the URL comparison.")
    print()
    
    # Create backup
    backup_file = backup_database()
    if not backup_file:
        print("❌ Correction aborted - backup failed")
        return
    
    # Apply corrections
    if fix_playlist_names():
        # Verify corrections
        if verify_corrections():
            print("\n🎉 Database corrections completed successfully!")
            print("All playlist names now match their correct Spotify IDs.")
            print(f"📁 Backup saved as: {backup_file}")
        else:
            print("\n⚠️ Corrections applied but verification failed.")
            print("Please check the logs for details.")
    else:
        print("\n❌ Correction failed!")
        print("Database was not modified.")

if __name__ == "__main__":
    main() 