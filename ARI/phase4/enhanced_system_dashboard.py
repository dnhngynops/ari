#!/usr/bin/env python3
"""
Enhanced Music Industry System Dashboard
========================================

Showcases the power of our sophisticated music industry classification system
that provides competitive advantage over traditional approaches.
"""

import sqlite3
import json
from typing import Dict, List, Optional
from collections import defaultdict

class EnhancedSystemDashboard:
    """Dashboard for the enhanced music industry classification system"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
    
    def show_system_overview(self):
        """Display comprehensive system overview"""
        print("🎯 ENHANCED MUSIC INDUSTRY SYSTEM - DASHBOARD")
        print("=" * 80)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # System statistics
            cursor.execute("SELECT COUNT(*) FROM music_companies")
            music_companies = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM agencies") 
            agencies = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM company_roster_pages")
            roster_pages = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM creator_company_relationships")
            creator_company_rels = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM creator_agency_relationships")
            creator_agency_rels = cursor.fetchone()[0]
            
            # URL category breakdown after migration
            cursor.execute("""
                SELECT url_category, COUNT(*) 
                FROM producer_urls 
                GROUP BY url_category 
                ORDER BY COUNT(*) DESC
            """)
            url_categories = cursor.fetchall()
            
            print(f"📊 SYSTEM STATISTICS:")
            print(f"   🏢 Music Companies: {music_companies}")
            print(f"   🎭 Agencies: {agencies}")
            print(f"   📋 Roster Pages Tracked: {roster_pages}")
            print(f"   🔗 Creator-Company Relationships: {creator_company_rels}")
            print(f"   🔗 Creator-Agency Relationships: {creator_agency_rels}")
            
            print(f"\n📊 URL CLASSIFICATION (POST-MIGRATION):")
            for category, count in url_categories:
                print(f"   {category}: {count}")
    
    def show_music_companies(self):
        """Display all music companies with their capabilities"""
        print(f"\n🏢 MUSIC COMPANIES (Industry Players)")
        print("=" * 80)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT name, company_type, capabilities, website, verified,
                       (SELECT COUNT(*) FROM company_roster_pages WHERE company_id = mc.id) as roster_pages
                FROM music_companies mc
                ORDER BY 
                    CASE company_type 
                        WHEN 'major_publisher' THEN 1
                        WHEN 'independent' THEN 2 
                        WHEN 'management' THEN 3
                        WHEN 'label' THEN 4
                        ELSE 5
                    END,
                    name
            """)
            
            companies = cursor.fetchall()
            
            # Group by type
            companies_by_type = defaultdict(list)
            for company in companies:
                companies_by_type[company[1]].append(company)
            
            for company_type, type_companies in companies_by_type.items():
                print(f"\n📝 {company_type.upper().replace('_', ' ')} ({len(type_companies)} companies):")
                print("-" * 50)
                
                for name, _, capabilities, website, verified, roster_count in type_companies:
                    caps = json.loads(capabilities) if capabilities else []
                    caps_str = ", ".join(caps).title()
                    verify_icon = "✅" if verified else "❓"
                    
                    print(f"   {verify_icon} {name}")
                    print(f"      Capabilities: {caps_str}")
                    print(f"      Roster Pages: {roster_count}")
                    print(f"      Website: {website}")
                    print()
    
    def show_agencies(self):
        """Display all agencies with their specializations"""
        print(f"\n🎭 AGENCIES (Talent Representatives)")
        print("=" * 80)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT name, agency_type, specialization, tier, website, verified,
                       (SELECT COUNT(*) FROM company_roster_pages WHERE agency_id = a.id) as roster_pages
                FROM agencies a
                ORDER BY 
                    CASE tier
                        WHEN 'major' THEN 1
                        WHEN 'boutique' THEN 2
                        WHEN 'regional' THEN 3
                        ELSE 4
                    END,
                    name
            """)
            
            agencies = cursor.fetchall()
            
            # Group by tier
            agencies_by_tier = defaultdict(list)
            for agency in agencies:
                agencies_by_tier[agency[3]].append(agency)
            
            for tier, tier_agencies in agencies_by_tier.items():
                print(f"\n🏆 {tier.upper()} TIER ({len(tier_agencies)} agencies):")
                print("-" * 40)
                
                for name, agency_type, specialization, _, website, verified, roster_count in tier_agencies:
                    verify_icon = "✅" if verified else "❓"
                    
                    print(f"   {verify_icon} {name}")
                    print(f"      Type: {agency_type.title()}")
                    print(f"      Specialization: {specialization.title() if specialization else 'General'}")
                    print(f"      Client Pages: {roster_count}")
                    print(f"      Website: {website}")
                    print()
    
    def show_roster_pages_analysis(self):
        """Show analysis of tracked roster pages"""
        print(f"\n📋 ROSTER PAGES ANALYSIS")
        print("=" * 80)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Pages by type
            cursor.execute("""
                SELECT page_type, COUNT(*) as count
                FROM company_roster_pages
                GROUP BY page_type
                ORDER BY count DESC
            """)
            
            page_types = cursor.fetchall()
            
            print(f"📊 ROSTER PAGES BY TYPE:")
            for page_type, count in page_types:
                print(f"   {page_type.replace('_', ' ').title()}: {count}")
            
            # Top companies by roster pages
            cursor.execute("""
                SELECT mc.name, COUNT(*) as page_count,
                       GROUP_CONCAT(DISTINCT crp.page_type) as page_types
                FROM company_roster_pages crp
                LEFT JOIN music_companies mc ON crp.company_id = mc.id
                WHERE mc.name IS NOT NULL
                GROUP BY mc.name
                ORDER BY page_count DESC
                LIMIT 10
            """)
            
            top_companies = cursor.fetchall()
            
            print(f"\n🏆 TOP COMPANIES BY ROSTER PAGES:")
            print("-" * 50)
            for name, page_count, page_types in top_companies:
                types = page_types.replace('_roster', '').replace('_', ' ').title() if page_types else ''
                print(f"   {name}: {page_count} pages ({types})")
            
            # Agency client pages
            cursor.execute("""
                SELECT a.name, COUNT(*) as page_count, a.agency_type
                FROM company_roster_pages crp
                LEFT JOIN agencies a ON crp.agency_id = a.id
                WHERE a.name IS NOT NULL
                GROUP BY a.name
                ORDER BY page_count DESC
            """)
            
            agency_pages = cursor.fetchall()
            
            if agency_pages:
                print(f"\n🎭 AGENCY CLIENT PAGES:")
                print("-" * 30)
                for name, page_count, agency_type in agency_pages:
                    print(f"   {name}: {page_count} pages ({agency_type.title()})")
    
    def show_competitive_advantages(self):
        """Highlight competitive advantages of the enhanced system"""
        print(f"\n🚀 COMPETITIVE ADVANTAGES")
        print("=" * 80)
        
        advantages = [
            ("🎯 Industry-Accurate Classification", 
             "Separates music companies from agencies - reflects real industry structure"),
            ("🔄 Multi-Relationship Support", 
             "One creator can have publishing, management, and booking relationships simultaneously"),
            ("📊 Sophisticated Company Profiles", 
             "Tracks multi-vertical capabilities (publishing + management + label)"),
            ("🏢 Corporate Hierarchy Support", 
             "Links subsidiaries to parent companies (Warner Records → Warner Music Group)"),
            ("📋 Intelligent Roster Tracking", 
             "Distinguishes publishing rosters from management rosters from booking clients"),
            ("🔍 Enhanced Discovery Intelligence", 
             "Learns industry patterns and relationships from real roster data"),
            ("⚡ Query Flexibility", 
             "Complex queries: 'Show all Metro Boomin's publishers' vs 'Show his booking agent'"),
            ("📈 Scalable Architecture", 
             "Easy to add new relationship types as industry evolves")
        ]
        
        for title, description in advantages:
            print(f"\n{title}")
            print(f"   {description}")
        
        print(f"\n💡 BUSINESS IMPACT:")
        print("   • More accurate creator-company relationship mapping")
        print("   • Better understanding of industry power structures")
        print("   • Enhanced deal-making intelligence")
        print("   • Superior data quality for ML/AI applications")
        print("   • Competitive differentiation in music industry data")
    
    def show_system_comparison(self):
        """Compare old vs new system"""
        print(f"\n📊 SYSTEM COMPARISON: OLD VS NEW")
        print("=" * 80)
        
        comparison = [
            ("Classification Approach", "Generic 'roster_pages'", "Industry-specific: Music Companies vs Agencies"),
            ("Company Relationships", "Single association", "Multi-relationship tracking per creator"),
            ("Company Capabilities", "Not tracked", "Publishing, Management, Label capabilities"),
            ("Data Quality", "Mixed content types", "Precise industry categorization"),
            ("Query Capability", "Basic category filtering", "Complex relationship queries"),
            ("Industry Understanding", "Generic", "Deep music industry knowledge"),
            ("Competitive Value", "Standard", "Significant advantage")
        ]
        
        print(f"{'ASPECT':<25} {'OLD SYSTEM':<25} {'NEW ENHANCED SYSTEM'}")
        print("-" * 80)
        
        for aspect, old, new in comparison:
            print(f"{aspect:<25} {old:<25} {new}")

def main():
    """Run enhanced system dashboard"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    dashboard = EnhancedSystemDashboard(db_path)
    
    # Show complete dashboard
    dashboard.show_system_overview()
    dashboard.show_music_companies()
    dashboard.show_agencies()
    dashboard.show_roster_pages_analysis()
    dashboard.show_competitive_advantages()
    dashboard.show_system_comparison()
    
    print(f"\n🎉 ENHANCED MUSIC INDUSTRY SYSTEM READY!")
    print("🚀 Your competitive advantage in music industry data is now live!")

if __name__ == "__main__":
    main() 