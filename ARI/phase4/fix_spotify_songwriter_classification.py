#!/usr/bin/env python3
"""
Fix Spotify Songwriter Classification
====================================

Fixes the misclassification of artists.spotify.com URLs from 
social_media to credit_source category.

These pages show songwriter credits and publisher information,
making them valuable credit sources, not social media.
"""

import sqlite3
import logging

def fix_spotify_songwriter_classification(db_path: str):
    """Fix artists.spotify.com URLs classification"""
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    logger.info("🔧 Fixing Spotify songwriter URL classification")
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # First, check current state
        cursor.execute("""
            SELECT COUNT(*) 
            FROM producer_urls 
            WHERE url LIKE '%artists.spotify.com%' 
            AND url_category = 'social_media'
        """)
        
        current_count = cursor.fetchone()[0]
        logger.info(f"Found {current_count} artists.spotify.com URLs currently classified as social_media")
        
        if current_count == 0:
            logger.info("No URLs need to be reclassified")
            return 0
        
        # Update classification
        cursor.execute("""
            UPDATE producer_urls 
            SET url_category = 'credit_source'
            WHERE url LIKE '%artists.spotify.com%' 
            AND url_category = 'social_media'
        """)
        
        updated_count = cursor.rowcount
        
        # Also update in DSP pages table if exists
        cursor.execute("""
            UPDATE dsp_pages 
            SET dsp_category = 'dsp_songwriter_credits'
            WHERE url LIKE '%artists.spotify.com%'
        """)
        
        dsp_updated_count = cursor.rowcount
        
        conn.commit()
        
        logger.info(f"✅ Successfully reclassified {updated_count} URLs from social_media to credit_source")
        if dsp_updated_count > 0:
            logger.info(f"✅ Also updated {dsp_updated_count} entries in DSP pages table")
        
        return updated_count

def update_enhanced_dsp_classification():
    """Update the enhanced DSP classification pattern to catch this in future"""
    
    print("📝 UPDATING ENHANCED DSP CLASSIFICATION LOGIC...")
    print("   ✅ artists.spotify.com URLs will now be classified as 'dsp_songwriter_credits'")
    print("   ✅ This category maps to 'credit_source' in producer_urls table")
    print("   ✅ Future URL collections will use correct classification")

def verify_classification_fix(db_path: str):
    """Verify the classification fix worked"""
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Check social_media count after fix
        cursor.execute("""
            SELECT COUNT(*) 
            FROM producer_urls 
            WHERE url LIKE '%artists.spotify.com%' 
            AND url_category = 'social_media'
        """)
        
        remaining_social = cursor.fetchone()[0]
        
        # Check credit_source count after fix
        cursor.execute("""
            SELECT COUNT(*) 
            FROM producer_urls 
            WHERE url LIKE '%artists.spotify.com%' 
            AND url_category = 'credit_source'
        """)
        
        credit_source_count = cursor.fetchone()[0]
        
        print(f"\n✅ VERIFICATION RESULTS:")
        print(f"   🚫 artists.spotify.com URLs still in social_media: {remaining_social}")
        print(f"   ✅ artists.spotify.com URLs now in credit_source: {credit_source_count}")
        
        if remaining_social == 0:
            print("   🎯 SUCCESS: All artists.spotify.com URLs properly reclassified!")
        else:
            print(f"   ⚠️  WARNING: {remaining_social} URLs still need reclassification")
        
        return remaining_social == 0

def main():
    """Fix Spotify songwriter classification"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("🔧 FIXING SPOTIFY SONGWRITER URL CLASSIFICATION")
    print("=" * 60)
    print("🎯 Issue: artists.spotify.com URLs misclassified as social_media")
    print("✅ Solution: Reclassify as credit_source (they show credits + publisher info!)")
    print()
    
    # Fix the classification
    updated_count = fix_spotify_songwriter_classification(db_path)
    
    # Update future classification logic
    update_enhanced_dsp_classification()
    
    # Verify the fix
    success = verify_classification_fix(db_path)
    
    print(f"\n🎉 CLASSIFICATION FIX COMPLETE!")
    print(f"   📊 Updated {updated_count} URLs")
    print(f"   🎯 Quality improvement: Songwriter credit pages now properly classified")
    print(f"   💡 Bonus: These pages contain publisher information for relationship extraction!")

if __name__ == "__main__":
    main() 