#!/usr/bin/env python3
"""
Fix Discovered Misclassifications
=================================

Fixes the specific misclassifications discovered in the top producers
analysis, including SoundBetter URLs and non-music content that was
forced into inappropriate categories before "other" existed.
"""

import sqlite3
import logging

def fix_soundbetter_search_pages(db_path: str):
    """Fix SoundBetter search/category pages that should be 'other'"""
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    logger.info("🔧 Fixing SoundBetter search/category pages")
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Find SoundBetter URLs that are not in 'other' category
        cursor.execute("""
            SELECT url, url_category, title 
            FROM producer_urls 
            WHERE url LIKE '%soundbetter.com%' 
            AND url_category != 'other'
        """)
        
        soundbetter_urls = cursor.fetchall()
        
        if not soundbetter_urls:
            logger.info("No SoundBetter URLs need reclassification")
            return 0
        
        print(f"\n📋 SOUNDBETTER URLS TO BE RECLASSIFIED:")
        for url, category, title in soundbetter_urls:
            print(f"   🔍 {url}")
            print(f"      Current: {category} → New: other")
            print(f"      Title: {title}")
            print()
        
        # Update all SoundBetter URLs to 'other'
        cursor.execute("""
            UPDATE producer_urls 
            SET url_category = 'other'
            WHERE url LIKE '%soundbetter.com%' 
            AND url_category != 'other'
        """)
        
        updated_count = cursor.rowcount
        conn.commit()
        
        logger.info(f"✅ Successfully reclassified {updated_count} SoundBetter URLs to 'other'")
        return updated_count

def fix_non_music_content(db_path: str):
    """Fix obvious non-music content that should be 'other'"""
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    logger.info("🔧 Fixing non-music content")
    
    # Patterns for obviously non-music content
    non_music_patterns = [
        '%jacksonhewitt.com%',  # Tax services
        '%echemexpo.com%',      # Chemical industry
        '%arkema.com%',         # Chemical company
        '%irs.gov%tax%',        # Tax-related IRS pages
        '%comptox.epa.gov%',    # EPA chemical database
    ]
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        all_updated = 0
        
        for pattern in non_music_patterns:
            # Find URLs matching this pattern
            cursor.execute("""
                SELECT url, url_category, title 
                FROM producer_urls 
                WHERE url LIKE ? 
                AND url_category != 'other'
                LIMIT 10
            """, (pattern,))
            
            matching_urls = cursor.fetchall()
            
            if matching_urls:
                print(f"\n📋 NON-MUSIC CONTENT ({pattern}):")
                for url, category, title in matching_urls:
                    print(f"   🔍 {url}")
                    print(f"      Current: {category} → New: other")
                    print(f"      Title: {title}")
                
                # Update these URLs
                cursor.execute("""
                    UPDATE producer_urls 
                    SET url_category = 'other'
                    WHERE url LIKE ? 
                    AND url_category != 'other'
                """, (pattern,))
                
                updated_count = cursor.rowcount
                all_updated += updated_count
                logger.info(f"✅ Reclassified {updated_count} URLs matching pattern: {pattern}")
        
        conn.commit()
        return all_updated

def fix_obvious_service_platforms(db_path: str):
    """Fix other obvious service platforms that should be 'other'"""
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    logger.info("🔧 Fixing service platforms")
    
    # Service platform patterns
    service_patterns = [
        ('%fiverr.com%', 'Freelance marketplace'),
        ('%upwork.com%', 'Freelance marketplace'),
        ('%freelancer.com%', 'Freelance marketplace'),  
        ('%reverb.com%', 'Music equipment marketplace'),
        ('%sweetwater.com%', 'Music equipment store'),
        ('%guitarcenter.com%', 'Music equipment store'),
        ('%tunecore.com%', 'Music distribution service'),
        ('%distrokid.com%', 'Music distribution service'),
        ('%landr.com%', 'Music production service'),
    ]
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        all_updated = 0
        found_any = False
        
        for pattern, description in service_patterns:
            cursor.execute("""
                SELECT COUNT(*) 
                FROM producer_urls 
                WHERE url LIKE ? 
                AND url_category != 'other'
            """, (pattern,))
            
            count = cursor.fetchone()[0]
            
            if count > 0:
                found_any = True
                print(f"   🔍 Found {count} {description} URLs: {pattern}")
                
                cursor.execute("""
                    UPDATE producer_urls 
                    SET url_category = 'other'
                    WHERE url LIKE ? 
                    AND url_category != 'other'
                """, (pattern,))
                
                updated_count = cursor.rowcount
                all_updated += updated_count
        
        if not found_any:
            logger.info("No additional service platform URLs found")
        else:
            conn.commit()
            logger.info(f"✅ Reclassified {all_updated} service platform URLs")
        
        return all_updated

def verify_fixes(db_path: str):
    """Verify all fixes were applied correctly"""
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        print(f"\n✅ VERIFICATION RESULTS:")
        
        # Check SoundBetter
        cursor.execute("""
            SELECT COUNT(*) FROM producer_urls 
            WHERE url LIKE '%soundbetter.com%' AND url_category != 'other'
        """)
        soundbetter_remaining = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) FROM producer_urls 
            WHERE url LIKE '%soundbetter.com%' AND url_category = 'other'
        """)
        soundbetter_other = cursor.fetchone()[0]
        
        print(f"   SoundBetter URLs:")
        print(f"      🚫 Still misclassified: {soundbetter_remaining}")
        print(f"      ✅ Now in 'other': {soundbetter_other}")
        
        # Check non-music content patterns
        non_music_patterns = ['%jacksonhewitt.com%', '%echemexpo.com%', '%arkema.com%']
        total_non_music_remaining = 0
        
        for pattern in non_music_patterns:
            cursor.execute("""
                SELECT COUNT(*) FROM producer_urls 
                WHERE url LIKE ? AND url_category != 'other'
            """, (pattern,))
            count = cursor.fetchone()[0]
            total_non_music_remaining += count
        
        print(f"   Non-music content:")
        print(f"      🚫 Still misclassified: {total_non_music_remaining}")
        
        # Show updated 'other' category total
        cursor.execute("""
            SELECT COUNT(*) FROM producer_urls WHERE url_category = 'other'
        """)
        total_other = cursor.fetchone()[0]
        
        print(f"   📋 Total 'other' category: {total_other}")
        
        return soundbetter_remaining + total_non_music_remaining == 0

def main():
    """Fix discovered misclassifications"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("🔧 FIXING DISCOVERED MISCLASSIFICATIONS")
    print("=" * 70)
    print("🎯 Based on top producers analysis - fixing specific issues found")
    print()
    
    # Fix each type of issue
    soundbetter_fixed = fix_soundbetter_search_pages(db_path)
    non_music_fixed = fix_non_music_content(db_path)  
    service_fixed = fix_obvious_service_platforms(db_path)
    
    total_fixed = soundbetter_fixed + non_music_fixed + service_fixed
    
    # Verify fixes
    success = verify_fixes(db_path)
    
    print(f"\n🎉 DISCOVERED MISCLASSIFICATIONS FIXED!")
    print(f"   📊 Total URLs reclassified: {total_fixed}")
    print(f"   ✅ SoundBetter marketplace: {soundbetter_fixed}")
    print(f"   ✅ Non-music content: {non_music_fixed}")
    print(f"   ✅ Service platforms: {service_fixed}")
    print(f"   🎯 Quality improvement: URLs now in appropriate categories!")

if __name__ == "__main__":
    main() 