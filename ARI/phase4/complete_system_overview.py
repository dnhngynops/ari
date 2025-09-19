#!/usr/bin/env python3
"""
Complete Enhanced Music Industry System Overview
===============================================

Comprehensive dashboard showing our complete competitive advantage:
1. Enhanced Music Industry Classification (Music Companies vs Agencies)
2. Enhanced DSP Classification (Artist Pages vs Producer Playlists vs Credits)
3. Sophisticated URL Classification System
"""

import sqlite3
from collections import defaultdict

def show_complete_overview(db_path: str):
    """Show complete system overview"""
    
    print("🚀 COMPLETE ENHANCED MUSIC INDUSTRY SYSTEM")
    print("=" * 80)
    print("🎯 COMPETITIVE ADVANTAGE: Industry-Leading Classification Intelligence")
    print()
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Overall URL classification breakdown
        cursor.execute("""
            SELECT url_category, COUNT(*) 
            FROM producer_urls 
            GROUP BY url_category 
            ORDER BY COUNT(*) DESC
        """)
        
        url_categories = cursor.fetchall()
        
        print("📊 COMPLETE URL CLASSIFICATION LANDSCAPE:")
        print("-" * 60)
        
        total_urls = sum(count for _, count in url_categories)
        for category, count in url_categories:
            percentage = (count / total_urls) * 100
            print(f"   {category.replace('_', ' ').title():<25} {count:>6} ({percentage:>5.1f}%)")
        
        print(f"\n   {'TOTAL URLS':<25} {total_urls:>6}")
        
        # Music Industry Entities
        cursor.execute("SELECT COUNT(*) FROM music_companies")
        music_companies = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM agencies")
        agencies = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM company_roster_pages")
        roster_pages = cursor.fetchone()[0]
        
        print(f"\n🏢 MUSIC INDUSTRY INTELLIGENCE:")
        print("-" * 40)
        print(f"   Music Companies: {music_companies}")
        print(f"   Talent Agencies: {agencies}")
        print(f"   Tracked Roster Pages: {roster_pages}")
        
        # Enhanced DSP Intelligence
        cursor.execute("SELECT COUNT(*) FROM dsp_pages")
        dsp_pages = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT dsp_category, COUNT(*) 
            FROM dsp_pages 
            GROUP BY dsp_category 
            ORDER BY COUNT(*) DESC
        """)
        
        dsp_breakdown = cursor.fetchall()
        
        print(f"\n🎵 DSP INTELLIGENCE:")
        print("-" * 30)
        print(f"   Total DSP Pages Tracked: {dsp_pages}")
        
        for category, count in dsp_breakdown:
            print(f"   {category.replace('dsp_', '').replace('_', ' ').title()}: {count}")
        
        # Platform breakdown
        cursor.execute("""
            SELECT platform, COUNT(*) 
            FROM dsp_pages 
            GROUP BY platform 
            ORDER BY COUNT(*) DESC
        """)
        
        platform_breakdown = cursor.fetchall()
        
        print(f"\n   📱 BY PLATFORM:")
        for platform, count in platform_breakdown:
            print(f"      {platform.replace('_', ' ').title()}: {count}")
        
        # Key insights
        cursor.execute("SELECT COUNT(*) FROM dsp_pages WHERE dsp_category = 'dsp_producer_playlist'")
        producer_playlists = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM dsp_pages WHERE dsp_category = 'dsp_artist_page'")
        artist_pages = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM dsp_pages WHERE dsp_category = 'dsp_songwriter_credits'")
        songwriter_credits = cursor.fetchone()[0]
        
        print(f"\n🎯 KEY INSIGHTS:")
        print("-" * 25)
        print(f"   Producer Playlists Found: {producer_playlists}")
        print(f"   Artist Pages Found: {artist_pages}")
        print(f"   Songwriter Credit Pages: {songwriter_credits}")
        
        # Competitive advantages summary
        print(f"\n🏆 COMPETITIVE ADVANTAGES:")
        print("-" * 40)
        advantages = [
            f"Industry-accurate company classification ({music_companies + agencies} entities)",
            f"Multi-faceted DSP tracking ({dsp_pages} pages across {len(platform_breakdown)} platforms)",
            f"Producer career intelligence (recording vs production work)",
            f"Sophisticated URL classification ({len(url_categories)} categories)",
            f"Real-time relationship mapping capability",
            f"Scalable ML-ready data architecture"
        ]
        
        for i, advantage in enumerate(advantages, 1):
            print(f"   {i}. {advantage}")

def show_example_discoveries(db_path: str):
    """Show examples of our sophisticated discoveries"""
    
    print(f"\n🔍 EXAMPLE DISCOVERIES:")
    print("=" * 50)
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Show some producer playlists
        cursor.execute("""
            SELECT page_title, platform, url
            FROM dsp_pages 
            WHERE dsp_category = 'dsp_producer_playlist'
            AND page_title IS NOT NULL 
            AND page_title != ''
            LIMIT 5
        """)
        
        producer_playlists = cursor.fetchall()
        
        if producer_playlists:
            print("📋 PRODUCER PLAYLISTS DISCOVERED:")
            for title, platform, url in producer_playlists:
                print(f"   🎵 {title} ({platform.title()})")
        
        # Show music companies with capabilities
        cursor.execute("""
            SELECT name, capabilities, 
                   (SELECT COUNT(*) FROM company_roster_pages WHERE company_id = mc.id) as pages
            FROM music_companies mc
            WHERE capabilities IS NOT NULL
            ORDER BY pages DESC
            LIMIT 5
        """)
        
        companies = cursor.fetchall()
        
        if companies:
            print(f"\n🏢 TOP MUSIC COMPANIES BY ROSTER PAGES:")
            for name, capabilities, pages in companies:
                import json
                caps = json.loads(capabilities) if capabilities else []
                caps_str = ", ".join(caps).title()
                print(f"   • {name}: {caps_str} ({pages} pages)")
        
        # Show platform diversity
        cursor.execute("""
            SELECT platform, 
                   COUNT(CASE WHEN dsp_category = 'dsp_artist_page' THEN 1 END) as artists,
                   COUNT(CASE WHEN dsp_category = 'dsp_producer_playlist' THEN 1 END) as playlists
            FROM dsp_pages
            GROUP BY platform
            ORDER BY (artists + playlists) DESC
        """)
        
        platform_diversity = cursor.fetchall()
        
        if platform_diversity:
            print(f"\n📱 PLATFORM DIVERSITY:")
            for platform, artists, playlists in platform_diversity:
                total = artists + playlists
                if total > 0:
                    print(f"   {platform.title()}: {artists} artists, {playlists} playlists")

def main():
    """Show complete system overview"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    show_complete_overview(db_path)
    show_example_discoveries(db_path)
    
    print(f"\n🎉 COMPLETE ENHANCED SYSTEM READY!")
    print("🚀 Your competitive advantage in music industry data is unmatched!")
    print("✨ Ready to run sophisticated analysis and data extraction!")

if __name__ == "__main__":
    main() 