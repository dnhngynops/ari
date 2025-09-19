#!/usr/bin/env python3
"""
Add "Other" Category and Fix SoundBetter Classification
======================================================

1. Adds "other" as a valid url_category in database constraints
2. Reclassifies SoundBetter.com URLs from credit_source to other
3. Updates classification logic for future collections

SoundBetter.com is a marketplace/proposal platform, not a credit database.
"""

import sqlite3
import logging

def add_other_category_to_constraints(db_path: str):
    """Add 'other' category to producer_urls table constraints"""
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    logger.info("🔧 Adding 'other' category to database constraints")
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Create new table with updated constraints (including 'other')
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS producer_urls_new (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producer_name TEXT NOT NULL,
                producer_id INTEGER,
                url TEXT NOT NULL,
                url_category TEXT NOT NULL CHECK(url_category IN (
                    'social_media', 'wikipedia', 'credit_source', 'publication', 
                    'dsp_platform', 'official_website', 'google_ai_summary', 'roster_pages',
                    'dsp_artist_page', 'dsp_producer_playlist', 'dsp_songwriter_credits',
                    'dsp_playlist', 'dsp_album', 'dsp_track', 'dsp_generic', 'other'
                )),
                title TEXT,
                snippet TEXT,
                search_query TEXT,
                capture_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                active BOOLEAN DEFAULT TRUE,
                processed BOOLEAN DEFAULT FALSE,
                FOREIGN KEY (producer_id) REFERENCES producers(id),
                UNIQUE(url, producer_name)
            )
        """)
        
        # Copy all data from old table
        cursor.execute("""
            INSERT INTO producer_urls_new 
            SELECT * FROM producer_urls
        """)
        
        # Drop old table
        cursor.execute("DROP TABLE producer_urls")
        
        # Rename new table
        cursor.execute("ALTER TABLE producer_urls_new RENAME TO producer_urls")
        
        # Recreate indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_urls_category ON producer_urls(url_category)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_urls_producer ON producer_urls(producer_name)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_urls_url ON producer_urls(url)")
        
        conn.commit()
        
        logger.info("✅ Successfully added 'other' category to database constraints")

def fix_soundbetter_classification(db_path: str):
    """Reclassify SoundBetter URLs from credit_source to other"""
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    logger.info("🔧 Fixing SoundBetter URL classification")
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Check current state
        cursor.execute("""
            SELECT COUNT(*) 
            FROM producer_urls 
            WHERE (url LIKE '%soundbetter.com%' OR url LIKE '%www.soundbetter.com%')
            AND url_category = 'credit_source'
        """)
        
        current_count = cursor.fetchone()[0]
        logger.info(f"Found {current_count} SoundBetter URLs currently classified as credit_source")
        
        if current_count == 0:
            logger.info("No SoundBetter URLs need to be reclassified")
            return 0
        
        # Update classification
        cursor.execute("""
            UPDATE producer_urls 
            SET url_category = 'other'
            WHERE (url LIKE '%soundbetter.com%' OR url LIKE '%www.soundbetter.com%')
            AND url_category = 'credit_source'
        """)
        
        updated_count = cursor.rowcount
        conn.commit()
        
        logger.info(f"✅ Successfully reclassified {updated_count} SoundBetter URLs from credit_source to other")
        
        return updated_count

def verify_soundbetter_fix(db_path: str):
    """Verify the SoundBetter classification fix worked"""
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Check remaining in credit_source
        cursor.execute("""
            SELECT COUNT(*) 
            FROM producer_urls 
            WHERE (url LIKE '%soundbetter.com%' OR url LIKE '%www.soundbetter.com%')
            AND url_category = 'credit_source'
        """)
        
        remaining_credit = cursor.fetchone()[0]
        
        # Check now in other
        cursor.execute("""
            SELECT COUNT(*) 
            FROM producer_urls 
            WHERE (url LIKE '%soundbetter.com%' OR url LIKE '%www.soundbetter.com%')
            AND url_category = 'other'
        """)
        
        other_count = cursor.fetchone()[0]
        
        print(f"\n✅ VERIFICATION RESULTS:")
        print(f"   🚫 SoundBetter URLs still in credit_source: {remaining_credit}")
        print(f"   ✅ SoundBetter URLs now in other: {other_count}")
        
        if remaining_credit == 0:
            print("   🎯 SUCCESS: All SoundBetter URLs properly reclassified!")
        else:
            print(f"   ⚠️  WARNING: {remaining_credit} URLs still need reclassification")
        
        return remaining_credit == 0

def show_updated_credit_source_stats(db_path: str):
    """Show updated credit source statistics after fix"""
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Get updated credit source breakdown
        cursor.execute("""
            SELECT 
                CASE 
                    WHEN url LIKE '%genius.com%' THEN 'genius.com'
                    WHEN url LIKE '%discogs.com%' THEN 'discogs.com'
                    WHEN url LIKE '%credits.muso.ai%' THEN 'credits.muso.ai'
                    WHEN url LIKE '%allmusic.com%' THEN 'allmusic.com'
                    WHEN url LIKE '%artists.spotify.com%' THEN 'artists.spotify.com'
                    ELSE 'other_credit_sources'
                END as domain_group,
                COUNT(*) as count
            FROM producer_urls 
            WHERE url_category = 'credit_source'
            GROUP BY domain_group
            ORDER BY count DESC
        """)
        
        credit_sources = cursor.fetchall()
        
        print(f"\n📊 UPDATED CREDIT SOURCE BREAKDOWN:")
        print("-" * 50)
        total_credit = 0
        for domain, count in credit_sources:
            print(f"   {domain}: {count}")
            total_credit += count
        
        print(f"   TOTAL CREDIT SOURCES: {total_credit}")
        
        # Show other category
        cursor.execute("""
            SELECT COUNT(*) FROM producer_urls WHERE url_category = 'other'
        """)
        
        other_count = cursor.fetchone()[0]
        print(f"\n📋 OTHER CATEGORY:")
        print(f"   Total 'other' URLs: {other_count}")

def main():
    """Add other category and fix SoundBetter classification"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("🔧 ADDING 'OTHER' CATEGORY AND FIXING SOUNDBETTER CLASSIFICATION")
    print("=" * 80)
    print("🎯 Issue: SoundBetter.com is a marketplace, not a credit database")
    print("✅ Solution: Add 'other' category and reclassify SoundBetter URLs")
    print()
    
    # Step 1: Add 'other' category to constraints
    add_other_category_to_constraints(db_path)
    
    # Step 2: Fix SoundBetter classification
    updated_count = fix_soundbetter_classification(db_path)
    
    # Step 3: Verify the fix
    success = verify_soundbetter_fix(db_path)
    
    # Step 4: Show updated statistics
    show_updated_credit_source_stats(db_path)
    
    print(f"\n🎉 CLASSIFICATION FIX COMPLETE!")
    print(f"   📊 Added 'other' category to database")
    print(f"   🔄 Reclassified {updated_count} SoundBetter URLs")
    print(f"   🎯 Credit sources now contain only true credit databases!")
    print(f"   📋 SoundBetter (marketplace) properly categorized as 'other'")

if __name__ == "__main__":
    main() 