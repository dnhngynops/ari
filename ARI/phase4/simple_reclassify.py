#!/usr/bin/env python3
"""
Simple URL Reclassification
============================

Simplified reclassification that only updates URL categories 
without adding publishers to avoid database lock issues.
"""

import sqlite3
import time
from datetime import datetime

def classify_url_simple(url: str, title: str = "", snippet: str = "") -> str:
    """Simplified classification focusing on social media detection"""
    
    url_lower = url.lower()
    title_lower = title.lower() if title else ""
    snippet_lower = snippet.lower() if snippet else ""
    
    # Exclusion patterns for junk URLs
    exclusion_patterns = [
        'justdial.com.*doctor', 'practo.com', '.*medical.*center',
        'dnb.com/business-directory', 'glassdoor.com/.*layoff', 
        'yellowpages.com', 'imdb.com/title/tt', 'reddit.com/r/musicindustry/.*how.*to.*get.*publishing'
    ]
    
    # Check exclusions first
    full_context = f"{url_lower} {title_lower} {snippet_lower}"
    for pattern in exclusion_patterns:
        if pattern in full_context.replace('.', '').replace('*', ''):
            return 'excluded'
    
    # Social media detection (highest priority) - Simple string matching
    if any(domain in url_lower for domain in ['hiphopdx.com', 'complexmedia.com', 'pitchfork.com']):
        pass  # Skip social media check for publication domains
    elif 'instagram.com' in url_lower:
        return 'social_media'
    elif 'youtube.com' in url_lower:
        return 'social_media'  
    elif 'tiktok.com' in url_lower:
        return 'social_media'
    elif 'facebook.com' in url_lower:
        return 'social_media'
    elif 'twitter.com' in url_lower or 'x.com' in url_lower:
        return 'social_media'
    
    # Wikipedia
    if 'en.wikipedia.org' in url_lower:
        return 'wikipedia'
    
    # Spotify/Apple Music
    if 'open.spotify.com' in url_lower or 'music.apple.com' in url_lower:
        return 'dsp_platform'
    
    # Credit sources
    if any(domain in url_lower for domain in ['genius.com', 'discogs.com', 'allmusic.com', 'credits.muso.ai']):
        return 'credit_source'
    
    # Default classification logic for others
    if any(keyword in full_context for keyword in ['roster', 'artists', 'writers', 'publishing']):
        return 'roster_pages'
    
    # Default to publication
    return 'publication'

def main():
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("🔄 Simple URL Reclassification")
    print("=" * 50)
    
    # Get current stats
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM producer_urls")
        total_urls = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) FROM producer_urls 
            WHERE url LIKE '%instagram.com%' OR url LIKE '%youtube.com%' 
            OR url LIKE '%facebook.com%' OR url LIKE '%tiktok.com%' 
            OR url LIKE '%twitter.com%' OR url LIKE '%x.com%'
        """)
        social_urls = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM producer_urls WHERE url_category = 'social_media'")
        classified_social = cursor.fetchone()[0]
    
    print(f"\n📊 Current state:")
    print(f"   Total URLs: {total_urls}")
    print(f"   Social media URLs (by domain): {social_urls}")
    print(f"   Classified as social_media: {classified_social}")
    print(f"   Misclassified: {social_urls - classified_social}")
    
    response = input(f"\n🚀 Reclassify {total_urls} URLs? (y/N): ")
    if response.lower() != 'y':
        return
    
    start_time = time.time()
    reclassified = 0
    social_fixed = 0
    
    print(f"\n🔄 Processing {total_urls} URLs...")
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Get all URLs
        cursor.execute("SELECT id, url, title, snippet, url_category FROM producer_urls ORDER BY id")
        urls = cursor.fetchall()
        
        for i, (url_id, url, title, snippet, old_category) in enumerate(urls, 1):
            try:
                new_category = classify_url_simple(url, title or "", snippet or "")
                
                if new_category != old_category:
                    cursor.execute("UPDATE producer_urls SET url_category = ? WHERE id = ?", 
                                 (new_category, url_id))
                    reclassified += 1
                    
                    if new_category == 'social_media' and old_category != 'social_media':
                        social_fixed += 1
                
                if i % 500 == 0:
                    print(f"   Progress: {i}/{len(urls)} ({i/len(urls)*100:.1f}%) - Fixed: {reclassified}")
                    
            except Exception as e:
                print(f"   Error with URL {url_id}: {e}")
        
        conn.commit()
    
    duration = time.time() - start_time
    
    # Get updated stats
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM producer_urls WHERE url_category = 'social_media'")
        new_social_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT url_category, COUNT(*) FROM producer_urls GROUP BY url_category ORDER BY COUNT(*) DESC")
        categories = cursor.fetchall()
    
    print(f"\n✅ Reclassification Complete!")
    print(f"   🔄 URLs reclassified: {reclassified}")
    print(f"   🎵 Social media URLs fixed: {social_fixed}")
    print(f"   📊 Social media total now: {new_social_count}")
    print(f"   ⏱️  Duration: {duration:.1f}s")
    
    print(f"\n📊 Updated category distribution:")
    for category, count in categories:
        print(f"   {category}: {count}")

if __name__ == "__main__":
    main() 