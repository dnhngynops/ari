#!/usr/bin/env python3
"""
URL Classification Report Generator
==================================

Generates a comprehensive report of all URLs in the database
showing their classifications for review before proceeding.
"""

import sqlite3
import json
from collections import defaultdict, Counter
from datetime import datetime
from urllib.parse import urlparse

def generate_comprehensive_report(db_path: str):
    """Generate comprehensive URL classification report"""
    
    print("📊 GENERATING COMPREHENSIVE URL CLASSIFICATION REPORT...")
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Get all URLs with their classifications
        cursor.execute("""
            SELECT url_category, url, title, snippet, producer_name, capture_date
            FROM producer_urls
            ORDER BY url_category, url
        """)
        
        all_urls = cursor.fetchall()
    
    # Organize data by category
    urls_by_category = defaultdict(list)
    category_counts = Counter()
    
    for category, url, title, snippet, producer_name, capture_date in all_urls:
        urls_by_category[category].append({
            'url': url,
            'title': title or 'No Title',
            'snippet': snippet or 'No Snippet', 
            'producer_name': producer_name,
            'capture_date': capture_date,
            'domain': urlparse(url).netloc
        })
        category_counts[category] += 1
    
    # Generate timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Create JSON report (comprehensive data)
    json_report = {
        'report_metadata': {
            'generated_at': datetime.now().isoformat(),
            'total_urls': len(all_urls),
            'categories_count': len(urls_by_category),
            'database_path': db_path
        },
        'category_summary': dict(category_counts),
        'detailed_urls': dict(urls_by_category)
    }
    
    json_filename = f"url_classification_report_{timestamp}.json"
    with open(json_filename, 'w', encoding='utf-8') as f:
        json.dump(json_report, f, indent=2, ensure_ascii=False)
    
    # Create human-readable text report
    txt_filename = f"url_classification_summary_{timestamp}.txt"
    with open(txt_filename, 'w', encoding='utf-8') as f:
        f.write("🚀 ENHANCED MUSIC INDUSTRY URL CLASSIFICATION REPORT\n")
        f.write("=" * 80 + "\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total URLs: {len(all_urls):,}\n")
        f.write(f"Categories: {len(urls_by_category)}\n\n")
        
        # Category overview
        f.write("📊 CATEGORY OVERVIEW:\n")
        f.write("-" * 50 + "\n")
        
        total_urls = sum(category_counts.values())
        for category, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / total_urls) * 100
            category_name = category.replace('_', ' ').title()
            f.write(f"{category_name:<30} {count:>6} ({percentage:>5.1f}%)\n")
        
        f.write(f"\n{'TOTAL':<30} {total_urls:>6}\n\n")
        
        # Detailed breakdown by category
        for category, urls in sorted(urls_by_category.items()):
            f.write(f"\n🔍 {category.replace('_', ' ').upper()} ({len(urls)} URLs):\n")
            f.write("=" * 70 + "\n")
            
            # Show domain distribution
            domain_counts = Counter(url_data['domain'] for url_data in urls)
            top_domains = domain_counts.most_common(10)
            
            f.write("📈 Top Domains:\n")
            for domain, count in top_domains:
                f.write(f"   {domain}: {count}\n")
            
            f.write("\n📋 Sample URLs:\n")
            # Show up to 10 sample URLs per category
            for i, url_data in enumerate(urls[:10]):
                f.write(f"\n   {i+1}. {url_data['url']}\n")
                f.write(f"      Title: {url_data['title']}\n")
                f.write(f"      Producer: {url_data['producer_name']}\n")
                if url_data['snippet'] and len(url_data['snippet']) > 0:
                    snippet_preview = url_data['snippet'][:100] + "..." if len(url_data['snippet']) > 100 else url_data['snippet']
                    f.write(f"      Snippet: {snippet_preview}\n")
            
            if len(urls) > 10:
                f.write(f"\n   ... and {len(urls) - 10} more URLs in this category\n")
    
    return json_filename, txt_filename, len(all_urls), len(urls_by_category)

def generate_category_analysis(db_path: str):
    """Generate detailed category analysis"""
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    analysis_filename = f"category_analysis_{timestamp}.txt"
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Get enhanced DSP breakdown
        cursor.execute("""
            SELECT dsp_category, platform, COUNT(*) 
            FROM dsp_pages 
            GROUP BY dsp_category, platform 
            ORDER BY COUNT(*) DESC
        """)
        dsp_breakdown = cursor.fetchall()
        
        # Get music industry breakdown
        cursor.execute("""
            SELECT 
                'Music Companies' as type,
                COUNT(*) as count
            FROM music_companies
            UNION ALL
            SELECT 
                'Agencies' as type,
                COUNT(*) as count
            FROM agencies
            UNION ALL
            SELECT 
                'Roster Pages' as type,
                COUNT(*) as count
            FROM company_roster_pages
        """)
        industry_breakdown = cursor.fetchall()
        
        # Get publication domains
        cursor.execute("""
            SELECT domain, times_seen, confidence_score
            FROM discovered_publications
            ORDER BY times_seen DESC
            LIMIT 20
        """)
        top_publications = cursor.fetchall()
    
    with open(analysis_filename, 'w', encoding='utf-8') as f:
        f.write("🎯 ADVANCED CLASSIFICATION ANALYSIS\n")
        f.write("=" * 60 + "\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        # DSP Intelligence
        if dsp_breakdown:
            f.write("🎵 DSP CLASSIFICATION INTELLIGENCE:\n")
            f.write("-" * 40 + "\n")
            current_category = None
            for category, platform, count in dsp_breakdown:
                if category != current_category:
                    if current_category:
                        f.write("\n")
                    f.write(f"{category.replace('dsp_', '').replace('_', ' ').title()}:\n")
                    current_category = category
                f.write(f"   {platform.title()}: {count}\n")
            f.write("\n")
        
        # Music Industry Intelligence  
        if industry_breakdown:
            f.write("🏢 MUSIC INDUSTRY INTELLIGENCE:\n")
            f.write("-" * 40 + "\n")
            for entity_type, count in industry_breakdown:
                f.write(f"{entity_type}: {count}\n")
            f.write("\n")
        
        # Publication Intelligence
        if top_publications:
            f.write("📰 TOP DISCOVERED PUBLICATIONS:\n")
            f.write("-" * 40 + "\n")
            for domain, times_seen, confidence in top_publications:
                f.write(f"{domain}: {times_seen} mentions (confidence: {confidence:.2f})\n")
    
    return analysis_filename

def main():
    """Generate comprehensive URL classification report"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("📊 GENERATING COMPREHENSIVE URL CLASSIFICATION REPORTS")
    print("=" * 70)
    
    # Generate main reports
    json_file, txt_file, total_urls, total_categories = generate_comprehensive_report(db_path)
    
    # Generate analysis report
    analysis_file = generate_category_analysis(db_path)
    
    print(f"\n✅ REPORTS GENERATED:")
    print(f"   📋 Comprehensive Data: {json_file}")
    print(f"   📄 Human-Readable Summary: {txt_file}")
    print(f"   🔍 Advanced Analysis: {analysis_file}")
    print(f"\n📊 SUMMARY:")
    print(f"   Total URLs: {total_urls:,}")
    print(f"   Categories: {total_categories}")
    print(f"   Ready for review!")

if __name__ == "__main__":
    main() 