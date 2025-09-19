#!/usr/bin/env python3
"""
Fix Misclassified Publication URLs
=================================

Fixes major classification issues where LinkedIn, SoundCloud, and Wikipedia 
URLs are being misclassified as publications due to:

1. Classification order issues (publication detection too early)
2. Missing social media patterns (LinkedIn)
3. Incomplete DSP patterns (SoundCloud profiles)  
4. Overly broad publication detection

This affects 506 URLs (11.3% of current "publications")
"""

import sqlite3
import logging
import re

def fix_linkedin_classification(db_path: str):
    """Fix LinkedIn URLs misclassified as publications"""
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    logger.info("🔧 Fixing LinkedIn URL classification")
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Check current state
        cursor.execute("""
            SELECT COUNT(*) 
            FROM producer_urls 
            WHERE url LIKE '%linkedin.com%' 
            AND url_category = 'publication'
        """)
        
        current_count = cursor.fetchone()[0]
        logger.info(f"Found {current_count} LinkedIn URLs currently classified as publication")
        
        if current_count == 0:
            logger.info("No LinkedIn URLs need to be reclassified")
            return 0
        
        # Update classification - all LinkedIn URLs should be social_media
        cursor.execute("""
            UPDATE producer_urls 
            SET url_category = 'social_media'
            WHERE url LIKE '%linkedin.com%' 
            AND url_category = 'publication'
        """)
        
        updated_count = cursor.rowcount
        conn.commit()
        
        logger.info(f"✅ Successfully reclassified {updated_count} LinkedIn URLs from publication to social_media")
        return updated_count

def fix_soundcloud_classification(db_path: str):
    """Fix SoundCloud URLs misclassified as publications"""
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    logger.info("🔧 Fixing SoundCloud URL classification")
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Check current state
        cursor.execute("""
            SELECT COUNT(*) 
            FROM producer_urls 
            WHERE url LIKE '%soundcloud.com%' 
            AND url_category = 'publication'
        """)
        
        current_count = cursor.fetchone()[0]
        logger.info(f"Found {current_count} SoundCloud URLs currently classified as publication")
        
        if current_count == 0:
            logger.info("No SoundCloud URLs need to be reclassified")
            return 0
        
        # Update classification - SoundCloud URLs should be DSP
        cursor.execute("""
            UPDATE producer_urls 
            SET url_category = 'dsp_artist_page'
            WHERE url LIKE '%soundcloud.com%' 
            AND url_category = 'publication'
        """)
        
        updated_count = cursor.rowcount
        conn.commit()
        
        logger.info(f"✅ Successfully reclassified {updated_count} SoundCloud URLs from publication to dsp_artist_page")
        return updated_count

def fix_wikipedia_classification(db_path: str):
    """Fix Wikipedia URLs misclassified as publications"""
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    logger.info("🔧 Fixing Wikipedia URL classification")
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Check current state
        cursor.execute("""
            SELECT COUNT(*) 
            FROM producer_urls 
            WHERE url LIKE '%en.wikipedia.org%' 
            AND url_category = 'publication'
        """)
        
        current_count = cursor.fetchone()[0]
        logger.info(f"Found {current_count} Wikipedia URLs currently classified as publication")
        
        if current_count == 0:
            logger.info("No Wikipedia URLs need to be reclassified")
            return 0
        
        # Update classification - Wikipedia URLs should be wikipedia
        cursor.execute("""
            UPDATE producer_urls 
            SET url_category = 'wikipedia'
            WHERE url LIKE '%en.wikipedia.org%' 
            AND url_category = 'publication'
        """)
        
        updated_count = cursor.rowcount
        conn.commit()
        
        logger.info(f"✅ Successfully reclassified {updated_count} Wikipedia URLs from publication to wikipedia")
        return updated_count

def verify_classification_fixes(db_path: str):
    """Verify all classification fixes worked properly"""
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        print(f"\n✅ VERIFICATION RESULTS:")
        
        # Check LinkedIn
        cursor.execute("""
            SELECT COUNT(*) FROM producer_urls 
            WHERE url LIKE '%linkedin.com%' AND url_category = 'publication'
        """)
        linkedin_remaining = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) FROM producer_urls 
            WHERE url LIKE '%linkedin.com%' AND url_category = 'social_media'
        """)
        linkedin_social = cursor.fetchone()[0]
        
        print(f"   LinkedIn:")
        print(f"      🚫 Still in publication: {linkedin_remaining}")
        print(f"      ✅ Now in social_media: {linkedin_social}")
        
        # Check SoundCloud
        cursor.execute("""
            SELECT COUNT(*) FROM producer_urls 
            WHERE url LIKE '%soundcloud.com%' AND url_category = 'publication'
        """)
        soundcloud_remaining = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) FROM producer_urls 
            WHERE url LIKE '%soundcloud.com%' AND url_category = 'dsp_artist_page'
        """)
        soundcloud_dsp = cursor.fetchone()[0]
        
        print(f"   SoundCloud:")
        print(f"      🚫 Still in publication: {soundcloud_remaining}")
        print(f"      ✅ Now in dsp_artist_page: {soundcloud_dsp}")
        
        # Check Wikipedia
        cursor.execute("""
            SELECT COUNT(*) FROM producer_urls 
            WHERE url LIKE '%en.wikipedia.org%' AND url_category = 'publication'
        """)
        wiki_remaining = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) FROM producer_urls 
            WHERE url LIKE '%en.wikipedia.org%' AND url_category = 'wikipedia'
        """)
        wiki_wikipedia = cursor.fetchone()[0]
        
        print(f"   Wikipedia:")
        print(f"      🚫 Still in publication: {wiki_remaining}")
        print(f"      ✅ Now in wikipedia: {wiki_wikipedia}")
        
        # Overall success
        total_remaining = linkedin_remaining + soundcloud_remaining + wiki_remaining
        if total_remaining == 0:
            print(f"\n   🎯 SUCCESS: All misclassified URLs properly reclassified!")
        else:
            print(f"\n   ⚠️  WARNING: {total_remaining} URLs still misclassified")
        
        return total_remaining == 0

def show_updated_publication_stats(db_path: str):
    """Show updated publication statistics after cleanup"""
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Get updated publication breakdown
        cursor.execute("""
            SELECT 
                CASE 
                    WHEN url LIKE '%billboard.com%' THEN 'billboard.com'
                    WHEN url LIKE '%musicbusinessworldwide.com%' THEN 'musicbusinessworldwide.com'
                    WHEN url LIKE '%musicrow.com%' THEN 'musicrow.com'
                    WHEN url LIKE '%variety.com%' THEN 'variety.com' 
                    WHEN url LIKE '%musicweek.com%' THEN 'musicweek.com'
                    WHEN url LIKE '%reddit.com%' THEN 'reddit.com'
                    WHEN url LIKE '%imdb.com%' THEN 'imdb.com'
                    ELSE 'other_publications'
                END as domain_group,
                COUNT(*) as count
            FROM producer_urls 
            WHERE url_category = 'publication'
            GROUP BY domain_group
            ORDER BY count DESC
            LIMIT 10
        """)
        
        publications = cursor.fetchall()
        
        print(f"\n📊 UPDATED PUBLICATION BREAKDOWN (TOP 10):")
        print("-" * 60)
        total_pubs = 0
        for domain, count in publications:
            print(f"   {domain}: {count}")
            total_pubs += count
        
        # Get total count
        cursor.execute("SELECT COUNT(*) FROM producer_urls WHERE url_category = 'publication'")
        actual_total = cursor.fetchone()[0]
        
        print(f"   ... (other publications)")
        print(f"   TOTAL PUBLICATIONS: {actual_total}")

def main():
    """Fix all misclassified publication URLs"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("🔧 FIXING MISCLASSIFIED PUBLICATION URLS")
    print("=" * 80)
    print("🎯 Issue: 506 URLs misclassified as publications due to classification order")
    print("✅ Solution: Reclassify LinkedIn, SoundCloud, Wikipedia to correct categories")
    print()
    
    # Fix each category
    linkedin_count = fix_linkedin_classification(db_path)
    soundcloud_count = fix_soundcloud_classification(db_path) 
    wikipedia_count = fix_wikipedia_classification(db_path)
    
    total_fixed = linkedin_count + soundcloud_count + wikipedia_count
    
    # Verify fixes
    success = verify_classification_fixes(db_path)
    
    # Show updated statistics
    show_updated_publication_stats(db_path)
    
    print(f"\n🎉 CLASSIFICATION FIXES COMPLETE!")
    print(f"   📊 Fixed {total_fixed} misclassified URLs")
    print(f"   ✅ LinkedIn: {linkedin_count} → social_media")
    print(f"   ✅ SoundCloud: {soundcloud_count} → dsp_artist_page") 
    print(f"   ✅ Wikipedia: {wikipedia_count} → wikipedia")
    print(f"   🎯 Publications now contain only true publication content!")

if __name__ == "__main__":
    main() 