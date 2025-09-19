#!/usr/bin/env python3
"""
Fix Roster Page Detection
=========================

Refines roster page classification by:
1. Identifying legitimate company roster pages
2. Moving misclassified content to appropriate categories
3. Creating better patterns for future detection
"""

import sqlite3
import re
from typing import Dict, List
from urllib.parse import urlparse

def analyze_roster_classifications():
    """Analyze current roster page classifications to identify issues"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("🔍 Analyzing Roster Page Classifications")
    print("=" * 60)
    
    # Legitimate roster page patterns
    legitimate_roster_patterns = [
        # Publishing company rosters
        (r'concord\.com/publishing-roster/', 'Concord Music Publishing'),
        (r'umusicpub\.com/us/Artists/', 'Universal Music Publishing'),
        (r'sonymusicpub\.com.*roster', 'Sony Music Publishing'),
        (r'warnermusicgroup\.com.*roster', 'Warner Music Group'),
        (r'bmg\.com.*roster', 'BMG Rights Management'),
        
        # Management company rosters
        (r'artistpg\.com/producers', 'Artist Publishing Group'),
        (r'sotadtla\.com/roster/', 'State of the Art Management'),
        (r'roc-nation\.com/management/', 'Roc Nation Management'),
        (r'liveration\.com/roster/', 'Live Nation Management'),
        
        # Label rosters (but only specific roster pages)
        (r'/roster/.*[a-zA-Z]', 'Generic Roster Pattern'),
        (r'/artists/.*[a-zA-Z].*\.(?:aspx|html|php)', 'Artist Profile Pages'),
    ]
    
    # Content that should NOT be roster pages
    misclassified_patterns = [
        # Social/profile platforms
        (r'artists\.spotify\.com/songwriter/', 'social_media', 'Spotify for Artists profiles'),
        (r'soundbetter\.com/', 'credit_source', 'Freelance services platform'),
        
        # Educational/blog content
        (r'aristake\.com/', 'publication', 'Educational blog content'),
        (r'berklee\.edu/', 'publication', 'Educational institution'),
        (r'blog\.songtrust\.com/', 'publication', 'Publishing education blog'),
        
        # Discussion forums
        (r'reddit\.com/', 'publication', 'Community discussions'),
        (r'quora\.com/', 'publication', 'Q&A platform'),
        
        # News/article content
        (r'rollingstone\.com/.*news/', 'publication', 'News articles'),
        (r'variety\.com/.*news/', 'publication', 'Industry news'),
        (r'musicrow\.com/\d{4}/', 'publication', 'Date-based news articles'),
        
        # Event/venue pages  
        (r'insomniac\.com/music/artists/', 'publication', 'Event artist pages'),
        (r'ticketmaster\.com/', 'publication', 'Event listings'),
        
        # Generic business directories
        (r'yelp\.com/', 'publication', 'Business directory'),
        (r'yellowpages\.com/', 'publication', 'Business directory'),
    ]
    
    # Analyze current classifications
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        print("📊 Current Roster Page Breakdown:")
        print("-" * 40)
        
        # Get domain breakdown
        cursor.execute("""
            SELECT 
                CASE 
                    WHEN url LIKE '%concord.com%' THEN 'concord.com'
                    WHEN url LIKE '%umusicpub.com%' THEN 'umusicpub.com' 
                    WHEN url LIKE '%spotify.com%' THEN 'spotify.com'
                    WHEN url LIKE '%reddit.com%' THEN 'reddit.com'
                    WHEN url LIKE '%aristake.com%' THEN 'aristake.com'
                    WHEN url LIKE '%berklee.edu%' THEN 'berklee.edu'
                    WHEN url LIKE '%artistpg.com%' THEN 'artistpg.com'
                    ELSE 'other'
                END as domain_group,
                COUNT(*) as count
            FROM producer_urls 
            WHERE url_category = 'roster_pages'
            GROUP BY domain_group
            ORDER BY count DESC
        """)
        
        results = cursor.fetchall()
        
        legitimate_count = 0
        misclassified_count = 0
        
        for domain, count in results:
            if domain in ['concord.com', 'umusicpub.com', 'artistpg.com']:
                print(f"   ✅ {domain}: {count} URLs (LEGITIMATE)")
                legitimate_count += count
            else:
                print(f"   ❌ {domain}: {count} URLs (LIKELY MISCLASSIFIED)")  
                misclassified_count += count
        
        total = legitimate_count + misclassified_count
        print(f"\n📈 Summary:")
        print(f"   ✅ Legitimate roster pages: {legitimate_count} ({legitimate_count/total*100:.1f}%)")
        print(f"   ❌ Likely misclassified: {misclassified_count} ({misclassified_count/total*100:.1f}%)")
        print(f"   📊 Total: {total}")
        
        return {
            'legitimate_patterns': legitimate_roster_patterns,
            'misclassified_patterns': misclassified_patterns,
            'stats': {
                'legitimate': legitimate_count,
                'misclassified': misclassified_count,
                'total': total
            }
        }

def fix_roster_classifications():
    """Fix misclassified roster pages by moving them to appropriate categories"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("\n🔧 Fixing Roster Page Classifications")
    print("=" * 60)
    
    # Patterns for reclassification
    reclassification_rules = [
        # Move to social_media
                        ("url LIKE '%artists.spotify.com/songwriter/%'", 'credit_source', 'Spotify songwriter credit pages'),
                ("url LIKE '%artists.spotify.com/c/%'", 'credit_source', 'Spotify songwriter credit pages'),
        
        # Move to credit_source  
        ("url LIKE '%soundbetter.com/%'", 'credit_source', 'Freelance services'),
        
        # Move to publication
        ("url LIKE '%reddit.com/%'", 'publication', 'Community discussions'),
        ("url LIKE '%aristake.com/%'", 'publication', 'Educational blog'),
        ("url LIKE '%berklee.edu/%'", 'publication', 'Educational content'),
        ("url LIKE '%blog.songtrust.com/%'", 'publication', 'Publishing blog'),
        ("url LIKE '%insomniac.com/music/artists/%'", 'publication', 'Event pages'),
        ("url LIKE '%rollingstone.com%news%'", 'publication', 'News articles'),
        ("url LIKE '%variety.com%news%'", 'publication', 'Industry news'),
        ("url LIKE '%quora.com/%'", 'publication', 'Q&A platform'),
    ]
    
    fixed_count = 0
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        for condition, new_category, description in reclassification_rules:
            # Update URLs matching this pattern
            cursor.execute(f"""
                UPDATE producer_urls 
                SET url_category = ?
                WHERE url_category = 'roster_pages' AND {condition}
            """, (new_category,))
            
            if cursor.rowcount > 0:
                print(f"   🔄 Moved {cursor.rowcount} URLs to {new_category}: {description}")
                fixed_count += cursor.rowcount
        
        conn.commit()
    
    print(f"\n✅ Reclassification Complete!")
    print(f"   📊 Total URLs reclassified: {fixed_count}")
    
    # Show updated breakdown
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT url_category, COUNT(*) FROM producer_urls GROUP BY url_category ORDER BY COUNT(*) DESC")
        updated_breakdown = cursor.fetchall()
        
        print(f"\n📊 Updated URL Category Breakdown:")
        for category, count in updated_breakdown:
            print(f"   {category}: {count}")

def identify_true_roster_pages():
    """Identify and catalog true company roster pages for future reference"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("\n🏢 Identifying True Company Roster Pages")
    print("=" * 60)
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Get remaining roster pages after cleanup
        cursor.execute("""
            SELECT url, title, snippet FROM producer_urls 
            WHERE url_category = 'roster_pages'
            ORDER BY url
            LIMIT 20
        """)
        
        remaining = cursor.fetchall()
        
        print(f"📋 Remaining Roster Pages (showing first 20):")
        for i, (url, title, snippet) in enumerate(remaining, 1):
            domain = urlparse(url).netloc
            print(f"   {i:2}. {domain}")
            print(f"       URL: {url[:70]}...")
            print(f"       Title: {title[:60]}...")
            print()
    
def main():
    """Main execution"""
    # Step 1: Analyze current state
    analysis = analyze_roster_classifications()
    
    # Step 2: Fix misclassifications
    fix_roster_classifications()
    
    # Step 3: Show remaining true roster pages
    identify_true_roster_pages()
    
    print("🎯 Roster Page Classification Fixed!")
    print("Now we have a much cleaner set of true company roster pages.")

if __name__ == "__main__":
    main() 