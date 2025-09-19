#!/usr/bin/env python3
"""
Roster Pages Review - Organized by Domain
========================================

Organizes all roster pages by domain for easy manual review and identification
of patterns that need fixing.
"""

import sqlite3
from urllib.parse import urlparse
from collections import defaultdict

def organize_roster_pages_by_domain():
    """Organize roster pages by domain for easy review"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("📋 COMPLETE ROSTER PAGES REVIEW - ORGANIZED BY DOMAIN")
    print("=" * 80)
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT url, title, snippet FROM producer_urls 
            WHERE url_category = 'roster_pages' 
            ORDER BY url
        """)
        
        all_pages = cursor.fetchall()
    
    # Group by domain
    domains = defaultdict(list)
    
    for url, title, snippet in all_pages:
        domain = urlparse(url).netloc.replace('www.', '')
        domains[domain].append((url, title, snippet))
    
    # Sort domains by number of pages
    sorted_domains = sorted(domains.items(), key=lambda x: len(x[1]), reverse=True)
    
    print(f"📊 FOUND {len(all_pages)} ROSTER PAGES ACROSS {len(domains)} DOMAINS")
    print(f"{'='*80}")
    
    for domain, pages in sorted_domains:
        count = len(pages)
        print(f"\n🌐 {domain.upper()} ({count} pages)")
        print("-" * 60)
        
        # Show first few examples for review
        for i, (url, title, snippet) in enumerate(pages[:5], 1):
            print(f"   {i:2}. {title[:50]}...")
            print(f"       URL: {url[:70]}...")
            if snippet:
                print(f"       Snippet: {snippet[:50]}...")
            print()
        
        if count > 5:
            print(f"       ... and {count-5} more pages from this domain")
            print()
    
    # Summary analysis
    print(f"\n📈 DOMAIN ANALYSIS SUMMARY:")
    print("="*80)
    
    # Categorize domains
    legitimate_music_companies = [
        'concord.com', 'umusicpub.com', 'sonymusicpub.com', 'capitolcmgpublishing.com',
        'artistpg.com', 'taperoom.com', 'electricfeelent.com', 'bigloud.com',
        'redlightmanagement.com', 'sotadtla.com', 'mutesong.com'
    ]
    
    questionable_domains = [
        'linkedin.com', 'grammy.com', 'rollingstone.com', 'image-line.com',
        'teamwass.com', 'caa.com', 'mn2s.com', 'bnmusic-artists.com',
        'spotify.com', 'creators.spotify.com', 'shazam.com'
    ]
    
    educational_content = [
        'mastering.com', 'songwriteruniverse.com', 'ascap.com', 'musiciansunion.org.uk',
        'help.songtrust.com', 'taxi.com', 'gearspace.com'
    ]
    
    print("✅ LEGITIMATE MUSIC COMPANY ROSTERS:")
    for domain, pages in sorted_domains:
        if domain in legitimate_music_companies:
            print(f"   • {domain}: {len(pages)} pages")
    
    print(f"\n❓ QUESTIONABLE CLASSIFICATIONS:")
    for domain, pages in sorted_domains:
        if domain in questionable_domains:
            print(f"   • {domain}: {len(pages)} pages (likely not true rosters)")
    
    print(f"\n📚 EDUCATIONAL/BLOG CONTENT:")
    for domain, pages in sorted_domains:
        if domain in educational_content:
            print(f"   • {domain}: {len(pages)} pages (educational content)")
    
    print(f"\n🔍 OTHER DOMAINS TO REVIEW:")
    other_count = 0
    for domain, pages in sorted_domains:
        if (domain not in legitimate_music_companies and 
            domain not in questionable_domains and 
            domain not in educational_content):
            other_count += len(pages)
            if len(pages) >= 2:  # Only show domains with multiple pages
                print(f"   • {domain}: {len(pages)} pages")
    
    print(f"\n📊 REVIEW SUMMARY:")
    print(f"   Total roster pages: {len(all_pages)}")
    print(f"   Legitimate music companies: ~{sum(len(pages) for domain, pages in sorted_domains if domain in legitimate_music_companies)}")
    print(f"   Questionable classifications: ~{sum(len(pages) for domain, pages in sorted_domains if domain in questionable_domains)}")
    print(f"   Educational content: ~{sum(len(pages) for domain, pages in sorted_domains if domain in educational_content)}")
    print(f"   Other domains: ~{other_count}")

if __name__ == "__main__":
    organize_roster_pages_by_domain() 