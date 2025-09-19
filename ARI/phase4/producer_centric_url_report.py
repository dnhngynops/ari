#!/usr/bin/env python3
"""
Producer-Centric URL Report
===========================

Generates a comprehensive report showing all URLs organized by producer,
with each producer's URLs grouped by category. This producer-focused view
helps assess digital footprint completeness and URL quality distribution.

Format:
Producer Name
├── Social Media URLs: X found
│   ├── Instagram: url1, url2...
│   ├── Twitter: url1, url2...
│   └── YouTube: url1, url2...
├── Credit Sources: X found
│   ├── Genius: url1, url2...
│   └── AllMusic: url1, url2...
├── Publications: X found
└── Other Categories...
"""

import sqlite3
from collections import defaultdict
from urllib.parse import urlparse
from datetime import datetime

def get_producer_url_data(db_path: str, limit_producers: int = 20):
    """Get URL data organized by producer"""
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Get top producers by URL count
        cursor.execute("""
            SELECT producer_name, COUNT(*) as url_count
            FROM producer_urls
            GROUP BY producer_name
            ORDER BY url_count DESC
            LIMIT ?
        """, (limit_producers,))
        
        top_producers = cursor.fetchall()
        
        # Get all URLs for these producers
        producer_data = {}
        
        for producer_name, total_count in top_producers:
            cursor.execute("""
                SELECT url, url_category, title, snippet
                FROM producer_urls
                WHERE producer_name = ?
                ORDER BY url_category, url
            """, (producer_name,))
            
            urls = cursor.fetchall()
            producer_data[producer_name] = {
                'total_count': total_count,
                'urls': urls
            }
        
        return producer_data

def categorize_urls_by_domain(urls_data):
    """Further categorize URLs by domain within each category"""
    
    categorized = defaultdict(lambda: defaultdict(list))
    
    for url, category, title, snippet in urls_data:
        domain = urlparse(url).netloc.lower()
        
        # Clean up domain names for better readability
        clean_domain = domain.replace('www.', '').replace('m.', '')
        
        # Special handling for social media to show platform names
        if category == 'social_media':
            if 'instagram.com' in domain:
                platform = 'Instagram'
            elif 'twitter.com' in domain or 'x.com' in domain:
                platform = 'Twitter/X'
            elif 'youtube.com' in domain:
                platform = 'YouTube'
            elif 'facebook.com' in domain:
                platform = 'Facebook'
            elif 'tiktok.com' in domain:
                platform = 'TikTok'
            elif 'linkedin.com' in domain:
                platform = 'LinkedIn'
            elif 'soundcloud.com' in domain:
                platform = 'SoundCloud'
            else:
                platform = clean_domain.title()
            
            categorized[category][platform].append({
                'url': url,
                'title': title or 'No Title',
                'domain': clean_domain
            })
        
        # Special handling for credit sources
        elif category == 'credit_source':
            if 'genius.com' in domain:
                source = 'Genius'
            elif 'allmusic.com' in domain:
                source = 'AllMusic'
            elif 'discogs.com' in domain:
                source = 'Discogs'
            elif 'spotify.com' in domain:
                source = 'Spotify Credits'
            elif 'muso.ai' in domain:
                source = 'Muso.ai'
            elif 'ascap.com' in domain:
                source = 'ASCAP'
            elif 'bmi.com' in domain:
                source = 'BMI'
            else:
                source = clean_domain.title()
            
            categorized[category][source].append({
                'url': url,
                'title': title or 'No Title',
                'domain': clean_domain
            })
        
        # Special handling for DSP categories
        elif category.startswith('dsp_'):
            if 'spotify.com' in domain:
                platform = 'Spotify'
            elif 'music.apple.com' in domain:
                platform = 'Apple Music'
            elif 'music.amazon.com' in domain:
                platform = 'Amazon Music'
            elif 'tidal.com' in domain:
                platform = 'Tidal'
            else:
                platform = clean_domain.title()
            
            categorized[category][platform].append({
                'url': url,
                'title': title or 'No Title',
                'domain': clean_domain
            })
        
        # For other categories, group by domain
        else:
            categorized[category][clean_domain.title()].append({
                'url': url,
                'title': title or 'No Title',
                'domain': clean_domain
            })
    
    return categorized

def format_category_name(category):
    """Format category names for display"""
    category_names = {
        'social_media': 'Social Media URLs',
        'credit_source': 'Credit Sources',
        'publication': 'Publications',
        'wikipedia': 'Wikipedia Pages',
        'dsp_artist_page': 'DSP Artist Pages',
        'dsp_producer_playlist': 'DSP Producer Playlists',
        'dsp_generic': 'DSP Generic Pages',
        'dsp_track': 'DSP Track Pages',
        'dsp_album': 'DSP Album Pages',
        'dsp_playlist': 'DSP Playlist Pages',
        'roster_pages': 'Music Company Rosters',
        'other': 'Other/Marketplace URLs'
    }
    return category_names.get(category, category.replace('_', ' ').title())

def generate_producer_report(db_path: str, limit_producers: int = 20):
    """Generate the complete producer-centric report"""
    
    print("🎵 PRODUCER-CENTRIC URL ANALYSIS REPORT")
    print("=" * 80)
    print(f"📊 Showing top {limit_producers} producers by URL count")
    print(f"📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Get data
    producer_data = get_producer_url_data(db_path, limit_producers)
    
    total_producers = len(producer_data)
    total_urls = sum(data['total_count'] for data in producer_data.values())
    
    print(f"📈 SUMMARY STATISTICS:")
    print(f"   Producers Analyzed: {total_producers}")
    print(f"   Total URLs: {total_urls}")
    print(f"   Average URLs per Producer: {total_urls / total_producers:.1f}")
    print()
    
    # Generate report for each producer
    for i, (producer_name, data) in enumerate(producer_data.items(), 1):
        print(f"{i}. 🎤 {producer_name.upper()}")
        print(f"{'='*len(producer_name) + '='*6}")
        print(f"📊 Total URLs Found: {data['total_count']}")
        print()
        
        # Categorize URLs
        categorized_urls = categorize_urls_by_domain(data['urls'])
        
        # Show each category
        for category in sorted(categorized_urls.keys()):
            category_display = format_category_name(category)
            category_total = sum(len(urls) for urls in categorized_urls[category].values())
            
            print(f"   📁 {category_display}: {category_total} found")
            
            # Show subcategories (domains/platforms)
            for subcategory, urls in sorted(categorized_urls[category].items()):
                if len(urls) == 1:
                    url_data = urls[0]
                    print(f"      ├── {subcategory}: {url_data['url']}")
                    if url_data['title'] != 'No Title' and len(url_data['title']) > 0:
                        print(f"          └── \"{url_data['title'][:60]}{'...' if len(url_data['title']) > 60 else ''}\"")
                else:
                    print(f"      ├── {subcategory}: {len(urls)} URLs")
                    for j, url_data in enumerate(urls[:3]):  # Show first 3
                        prefix = "          ├──" if j < min(len(urls), 3) - 1 else "          └──"
                        print(f"{prefix} {url_data['url']}")
                        if url_data['title'] != 'No Title' and len(url_data['title']) > 0:
                            print(f"              \"{url_data['title'][:50]}{'...' if len(url_data['title']) > 50 else ''}\"")
                    
                    if len(urls) > 3:
                        print(f"          └── ... and {len(urls) - 3} more")
            
            print()
        
        print("-" * 80)
        print()
    
    return producer_data

def save_detailed_report(db_path: str, producer_data: dict):
    """Save a detailed text report to file"""
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"producer_centric_report_{timestamp}.txt"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("🎵 DETAILED PRODUCER-CENTRIC URL REPORT\n")
        f.write("=" * 60 + "\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for producer_name, data in producer_data.items():
            f.write(f"🎤 {producer_name.upper()}\n")
            f.write("=" * (len(producer_name) + 4) + "\n")
            f.write(f"Total URLs: {data['total_count']}\n\n")
            
            categorized_urls = categorize_urls_by_domain(data['urls'])
            
            for category in sorted(categorized_urls.keys()):
                category_display = format_category_name(category)
                category_total = sum(len(urls) for urls in categorized_urls[category].values())
                
                f.write(f"{category_display}: {category_total}\n")
                
                for subcategory, urls in sorted(categorized_urls[category].items()):
                    f.write(f"  {subcategory}:\n")
                    for url_data in urls:
                        f.write(f"    - {url_data['url']}\n")
                        if url_data['title'] != 'No Title':
                            f.write(f"      \"{url_data['title']}\"\n")
                    f.write("\n")
                
                f.write("\n")
            
            f.write("-" * 60 + "\n\n")
    
    return filename

def main():
    """Generate producer-centric URL report"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    # Generate the report
    producer_data = generate_producer_report(db_path, limit_producers=15)
    
    # Save detailed report
    report_file = save_detailed_report(db_path, producer_data)
    
    print(f"📋 DETAILED REPORT SAVED: {report_file}")
    print(f"🎯 Review this producer-centric view before proceeding to next 100!")

if __name__ == "__main__":
    main() 