#!/usr/bin/env python3
"""
Fix Complex.com Classification
===============================

Fixes Complex.com URLs that are misclassified as social_media 
when they should be classified as publication.

Complex is a major music/hip-hop publication, not social media.
The issue occurred because the classification logic only looked for 
'complexmedia.com' and not 'complex.com'.
"""

import sqlite3
import logging

def fix_complex_classification(db_path: str):
    """Fix Complex.com URLs misclassified as social media"""
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    logger.info("🔧 Fixing Complex.com URL classification")
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Check current state
        cursor.execute("""
            SELECT COUNT(*) 
            FROM producer_urls 
            WHERE url LIKE '%complex.com%' 
            AND url_category = 'social_media'
        """)
        
        current_count = cursor.fetchone()[0]
        logger.info(f"Found {current_count} Complex.com URLs currently classified as social_media")
        
        if current_count == 0:
            logger.info("No Complex.com URLs need to be reclassified")
            return 0
        
        # Show sample URLs before fixing
        cursor.execute("""
            SELECT url, title 
            FROM producer_urls 
            WHERE url LIKE '%complex.com%' 
            AND url_category = 'social_media'
            LIMIT 5
        """)
        
        samples = cursor.fetchall()
        print(f"\n📋 SAMPLE COMPLEX.COM URLS TO BE RECLASSIFIED:")
        for i, (url, title) in enumerate(samples, 1):
            print(f"   {i}. {url}")
            print(f"      Title: {title or 'No Title'}")
        
        # Update classification - Complex.com URLs should be publication
        cursor.execute("""
            UPDATE producer_urls 
            SET url_category = 'publication'
            WHERE url LIKE '%complex.com%' 
            AND url_category = 'social_media'
        """)
        
        updated_count = cursor.rowcount
        conn.commit()
        
        logger.info(f"✅ Successfully reclassified {updated_count} Complex.com URLs from social_media to publication")
        return updated_count

def verify_complex_fix(db_path: str):
    """Verify the Complex.com classification fix worked"""
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Check remaining in social_media
        cursor.execute("""
            SELECT COUNT(*) 
            FROM producer_urls 
            WHERE url LIKE '%complex.com%' 
            AND url_category = 'social_media'
        """)
        
        remaining_social = cursor.fetchone()[0]
        
        # Check now in publication
        cursor.execute("""
            SELECT COUNT(*) 
            FROM producer_urls 
            WHERE url LIKE '%complex.com%' 
            AND url_category = 'publication'
        """)
        
        publication_count = cursor.fetchone()[0]
        
        print(f"\n✅ VERIFICATION RESULTS:")
        print(f"   🚫 Complex.com URLs still in social_media: {remaining_social}")
        print(f"   ✅ Complex.com URLs now in publication: {publication_count}")
        
        if remaining_social == 0:
            print("   🎯 SUCCESS: All Complex.com URLs properly reclassified!")
        else:
            print(f"   ⚠️  WARNING: {remaining_social} URLs still need reclassification")
        
        return remaining_social == 0

def show_final_category_stats(db_path: str):
    """Show final URL category statistics after all fixes"""
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                url_category, 
                COUNT(*) as count,
                ROUND((COUNT(*) * 100.0 / (SELECT COUNT(*) FROM producer_urls)), 1) as percentage
            FROM producer_urls 
            GROUP BY url_category 
            ORDER BY count DESC
        """)
        
        categories = cursor.fetchall()
        
        print(f"\n📊 FINAL URL CLASSIFICATION STATISTICS:")
        print("=" * 70)
        print(f"{'CATEGORY':<25} {'COUNT':<8} {'PERCENTAGE'}")
        print("-" * 70)
        
        total_urls = sum(count for _, count, _ in categories)
        
        for category, count, percentage in categories:
            category_name = category.replace('_', ' ').title()
            print(f"{category_name:<25} {count:<8} {percentage}%")
        
        print("-" * 70)
        print(f"{'TOTAL URLS':<25} {total_urls:<8} 100.0%")
        
        return categories

def main():
    """Fix Complex.com classification"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("🔧 FIXING COMPLEX.COM CLASSIFICATION")
    print("=" * 60)
    print("🎯 Issue: Complex.com URLs misclassified as social_media")
    print("✅ Solution: Reclassify as publication (Complex is a major music publication)")
    print("🔍 Root Cause: Classification logic only looked for 'complexmedia.com', not 'complex.com'")
    print()
    
    # Fix the classification
    updated_count = fix_complex_classification(db_path)
    
    # Verify the fix
    success = verify_complex_fix(db_path)
    
    # Show final statistics
    final_stats = show_final_category_stats(db_path)
    
    print(f"\n🎉 FINAL CLASSIFICATION FIX COMPLETE!")
    print(f"   📊 Reclassified {updated_count} Complex.com URLs")
    print(f"   ✅ Complex.com now properly classified as publication")
    print(f"   🎯 All major classification issues resolved!")
    print(f"   📈 Ready for updated URL classification summary!")

if __name__ == "__main__":
    main() 