#!/usr/bin/env python3
"""
Analyze Top Producers URLs for Classification Quality
====================================================

Examines the top 5 producers by URL count to identify potential
misclassifications, especially URLs that should be in "other" 
category but were forced into other categories before "other" existed.

This quality assurance approach helps catch systematic classification
issues that might have been missed.
"""

import sqlite3
from collections import defaultdict, Counter
from urllib.parse import urlparse

def get_top_producers_by_url_count(db_path: str, limit: int = 5):
    """Get top producers by URL count"""
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT producer_name, COUNT(*) as url_count
            FROM producer_urls
            GROUP BY producer_name
            ORDER BY url_count DESC
            LIMIT ?
        """, (limit,))
        
        return cursor.fetchall()

def analyze_producer_urls(db_path: str, producer_name: str):
    """Analyze all URLs for a specific producer"""
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT url, url_category, title, snippet, capture_date
            FROM producer_urls
            WHERE producer_name = ?
            ORDER BY url_category, url
        """, (producer_name,))
        
        urls = cursor.fetchall()
    
    # Organize by category
    urls_by_category = defaultdict(list)
    category_counts = Counter()
    
    for url, category, title, snippet, capture_date in urls:
        domain = urlparse(url).netloc
        urls_by_category[category].append({
            'url': url,
            'title': title or 'No Title',
            'snippet': snippet or 'No Snippet',
            'domain': domain,
            'capture_date': capture_date
        })
        category_counts[category] += 1
    
    return urls_by_category, category_counts, len(urls)

def identify_potential_misclassifications(urls_by_category):
    """Identify URLs that might be misclassified and should be in 'other'"""
    
    potential_issues = []
    
    # Domains/patterns that might belong in "other"
    other_indicators = [
        # Marketplace/Service platforms
        'fiverr.com', 'upwork.com', 'freelancer.com', 'guru.com',
        'soundgraphics.com', 'mixbook.com', 'cd baby', 'tunecore.com',
        'distrokid.com', 'landr.com', 'masterhood.com', 'izotope.com',
        
        # Educational/Course platforms  
        'coursera.org', 'udemy.com', 'skillshare.com', 'masterclass.com',
        'lynda.com', 'pluralsight.com', 'edx.org',
        
        # E-commerce/Shopping
        'amazon.com', 'ebay.com', 'reverb.com', 'sweetwater.com',
        'guitarcenter.com', 'musician s friend', 'sam ash',
        
        # General business/corporate sites (not music-specific)
        'apple.com/jobs', 'google.com/jobs', 'indeed.com', 'glassdoor.com',
        'ziprecruiter.com', 'monster.com',
        
        # Random/Personal sites
        'wordpress.com', 'wix.com', 'squarespace.com', 'blogspot.com',
        'tumblr.com/tagged', 'pinterest.com'
    ]
    
    publication_indicators = [
        # URLs that might be misclassified as publications but are actually services
        'booking', 'hire', 'contact', 'services', 'pricing', 'packages',
        'portfolio', 'beats for sale', 'custom', 'freelance'
    ]
    
    # Check each category for potential misclassifications
    for category, urls in urls_by_category.items():
        for url_data in urls:
            url_lower = url_data['url'].lower()
            title_lower = url_data['title'].lower()
            domain_lower = url_data['domain'].lower()
            
            # Check for "other" category indicators
            other_match = any(indicator in url_lower or indicator in domain_lower 
                             for indicator in other_indicators)
            
            # Check for service-related content in publications
            if category == 'publication':
                service_match = any(indicator in url_lower or indicator in title_lower 
                                  for indicator in publication_indicators)
                if service_match:
                    other_match = True
            
            # Check for obviously non-music content
            non_music_patterns = [
                'job', 'career', 'hiring', 'employment', 'resume', 'cv',
                'real estate', 'insurance', 'finance', 'crypto', 'bitcoin',
                'gaming', 'sports', 'food', 'travel', 'fashion', 'health'
            ]
            
            non_music_match = any(pattern in url_lower or pattern in title_lower 
                                for pattern in non_music_patterns)
            
            if other_match or non_music_match:
                potential_issues.append({
                    'url': url_data['url'],
                    'current_category': category,
                    'title': url_data['title'],
                    'domain': url_data['domain'],
                    'issue_type': 'should_be_other' if other_match else 'non_music_content',
                    'confidence': 'high' if other_match else 'medium'
                })
    
    return potential_issues

def analyze_all_top_producers(db_path: str):
    """Analyze all top producers for classification quality"""
    
    print("🔍 ANALYZING TOP PRODUCERS FOR CLASSIFICATION QUALITY")
    print("=" * 80)
    
    # Get top producers
    top_producers = get_top_producers_by_url_count(db_path, 5)
    
    print(f"📊 TOP 5 PRODUCERS BY URL COUNT:")
    for i, (producer, count) in enumerate(top_producers, 1):
        print(f"   {i}. {producer}: {count} URLs")
    
    print(f"\n🔍 DETAILED ANALYSIS:")
    print("=" * 80)
    
    all_potential_issues = []
    total_urls_analyzed = 0
    
    for i, (producer_name, total_count) in enumerate(top_producers, 1):
        print(f"\n{i}. ANALYZING: {producer_name} ({total_count} URLs)")
        print("-" * 60)
        
        # Analyze this producer's URLs
        urls_by_category, category_counts, url_count = analyze_producer_urls(db_path, producer_name)
        total_urls_analyzed += url_count
        
        # Show category breakdown
        print(f"📊 CATEGORY BREAKDOWN:")
        for category, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / url_count) * 100
            print(f"   {category.replace('_', ' ').title()}: {count} ({percentage:.1f}%)")
        
        # Identify potential issues
        potential_issues = identify_potential_misclassifications(urls_by_category)
        
        if potential_issues:
            print(f"\n⚠️  POTENTIAL MISCLASSIFICATIONS FOUND: {len(potential_issues)}")
            for issue in potential_issues[:10]:  # Show top 10 issues
                print(f"   🔍 {issue['url']}")
                print(f"      Current: {issue['current_category']} → Suggested: other")
                print(f"      Title: {issue['title']}")
                print(f"      Issue: {issue['issue_type']} (confidence: {issue['confidence']})")
                print()
            
            if len(potential_issues) > 10:
                print(f"   ... and {len(potential_issues) - 10} more potential issues")
            
            all_potential_issues.extend(potential_issues)
        else:
            print(f"✅ No obvious misclassifications found")
        
        # Show interesting domain patterns
        all_domains = []
        for category_urls in urls_by_category.values():
            all_domains.extend([url_data['domain'] for url_data in category_urls])
        
        domain_counts = Counter(all_domains)
        top_domains = domain_counts.most_common(8)
        
        print(f"\n📈 TOP DOMAINS FOR {producer_name}:")
        for domain, count in top_domains:
            print(f"   {domain}: {count}")
    
    # Summary
    print(f"\n📊 OVERALL ANALYSIS SUMMARY:")
    print("=" * 60)
    print(f"   Total URLs Analyzed: {total_urls_analyzed}")
    print(f"   Total Potential Issues: {len(all_potential_issues)}")
    
    if all_potential_issues:
        print(f"   Issue Types:")
        issue_type_counts = Counter(issue['issue_type'] for issue in all_potential_issues)
        for issue_type, count in issue_type_counts.items():
            print(f"      {issue_type.replace('_', ' ').title()}: {count}")
        
        # Show most problematic categories
        category_issues = Counter(issue['current_category'] for issue in all_potential_issues)
        print(f"   Most Problematic Current Categories:")
        for category, count in category_issues.most_common(5):
            print(f"      {category}: {count} potential issues")
    
    return all_potential_issues

def generate_misclassification_report(db_path: str, potential_issues: list):
    """Generate a detailed report of potential misclassifications"""
    
    from datetime import datetime
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"potential_misclassifications_{timestamp}.txt"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("🔍 POTENTIAL MISCLASSIFICATIONS REPORT\n")
        f.write("=" * 60 + "\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total Potential Issues: {len(potential_issues)}\n\n")
        
        f.write("📋 DETAILED ISSUES:\n")
        f.write("-" * 40 + "\n")
        
        for i, issue in enumerate(potential_issues, 1):
            f.write(f"\n{i}. {issue['url']}\n")
            f.write(f"   Current Category: {issue['current_category']}\n")
            f.write(f"   Suggested Category: other\n")
            f.write(f"   Title: {issue['title']}\n")
            f.write(f"   Domain: {issue['domain']}\n")
            f.write(f"   Issue Type: {issue['issue_type']}\n")
            f.write(f"   Confidence: {issue['confidence']}\n")
    
    return filename

def main():
    """Main analysis function"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    # Run the analysis
    potential_issues = analyze_all_top_producers(db_path)
    
    # Generate detailed report if issues found
    if potential_issues:
        report_file = generate_misclassification_report(db_path, potential_issues)
        print(f"\n📋 DETAILED REPORT GENERATED: {report_file}")
        print(f"🎯 Review this report to identify URLs that should be reclassified!")
    else:
        print(f"\n✅ No significant misclassifications detected in top producers!")
        print(f"🎯 Classification system appears to be working well!")

if __name__ == "__main__":
    main() 