#!/usr/bin/env python3
"""
Fix Roster Page Classification
==============================

Fixes the misclassification of publication/news articles as roster pages.
Many music industry publications are being incorrectly labeled as roster pages.
"""

import sqlite3
import time
from datetime import datetime

def fix_roster_classification():
    """Fix roster page misclassification"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("🔧 Fixing Roster Page Classification")
    print("=" * 50)
    
    # Known publication domains that should NOT be roster pages
    publication_domains = [
        'musicrow.com',
        'www.musicweek.com', 
        'www.musicbusinessworldwide.com',
        'variety.com',
        'www.billboard.com',
        'www.recordoftheday.com',
        'lawyerdrummer.com',
        'songtown.com',
        'www.quora.com',
        'pitchfork.com',
        'www.premierguitar.com',
        'celebrityaccess.com',
        'blog.symphonic.com',
        'www.allmusic.com',
        'genius.com'
    ]
    
    # URL patterns that indicate news articles/publications
    publication_patterns = [
        '/news/',
        '/article/',
        '/blog/',
        '/2019/',
        '/2020/', 
        '/2021/',
        '/2022/',
        '/2023/',
        '/2024/',
        '/2025/',
        '-signs-',
        '-deal-',
        '-publishing-',
        '-agreement-',
        'types-of-music-publishing',
        'how-to-get-publishing',
        'music-publishing-explained'
    ]
    
    # Get current stats
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM producer_urls WHERE url_category = 'roster_pages'")
        before_count = cursor.fetchone()[0]
    
    print(f"📊 Current roster_pages count: {before_count}")
    
    fixed_count = 0
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Fix by publication domains
        for domain in publication_domains:
            cursor.execute("""
                UPDATE producer_urls 
                SET url_category = 'publication'
                WHERE url_category = 'roster_pages' 
                AND (url LIKE ? OR url LIKE ?)
            """, (f'%{domain}%', f'%{domain.replace("www.", "")}%'))
            
            if cursor.rowcount > 0:
                print(f"   🔄 Fixed {cursor.rowcount} URLs from {domain}")
                fixed_count += cursor.rowcount
        
        # Fix by URL patterns
        for pattern in publication_patterns:
            cursor.execute("""
                UPDATE producer_urls 
                SET url_category = 'publication'
                WHERE url_category = 'roster_pages' 
                AND url LIKE ?
            """, (f'%{pattern}%',))
            
            if cursor.rowcount > 0:
                print(f"   🔄 Fixed {cursor.rowcount} URLs with pattern '{pattern}'")
                fixed_count += cursor.rowcount
        
        # Fix Reddit URLs (unless they're specifically about roster/writers)
        cursor.execute("""
            UPDATE producer_urls 
            SET url_category = 'publication'
            WHERE url_category = 'roster_pages' 
            AND url LIKE '%reddit.com%'
            AND NOT (url LIKE '%roster%' OR url LIKE '%writers%' OR url LIKE '%publishing%')
        """)
        
        if cursor.rowcount > 0:
            print(f"   🔄 Fixed {cursor.rowcount} Reddit URLs")
            fixed_count += cursor.rowcount
        
        # Fix Discogs URLs (unless they're artist pages)
        cursor.execute("""
            UPDATE producer_urls 
            SET url_category = 'credit_source'
            WHERE url_category = 'roster_pages' 
            AND url LIKE '%discogs.com%'
        """)
        
        if cursor.rowcount > 0:
            print(f"   🔄 Fixed {cursor.rowcount} Discogs URLs -> credit_source")
            fixed_count += cursor.rowcount
        
        conn.commit()
    
    # Get after stats
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM producer_urls WHERE url_category = 'roster_pages'")
        after_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT url_category, COUNT(*) FROM producer_urls GROUP BY url_category ORDER BY COUNT(*) DESC")
        final_categories = cursor.fetchall()
    
    print(f"\n✅ Classification Fix Complete!")
    print(f"   🔄 URLs reclassified: {fixed_count}")
    print(f"   📊 Roster pages before: {before_count}")
    print(f"   📊 Roster pages after: {after_count}")
    print(f"   📉 Reduction: {before_count - after_count}")
    
    print(f"\n📊 Updated category distribution:")
    for category, count in final_categories:
        print(f"   {category}: {count}")

if __name__ == "__main__":
    fix_roster_classification() 