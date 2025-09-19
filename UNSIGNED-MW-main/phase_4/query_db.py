#!/usr/bin/env python3
"""
SQLite Database Query Examples
==============================

Shows roster data grouped by music company in the same format as roster.json
"""

from database import RosterDatabase
import json
from collections import defaultdict

def main():
    """Show roster data grouped by company"""
    
    print("🔍 Roster Database - Company View")
    print("=" * 40)
    
    # Initialize database
    db = RosterDatabase()
    
    # Get all rosters
    all_rosters = db.get_all_rosters()
    
    # Group by company
    companies = defaultdict(lambda: {
        "management_roster": [],
        "publishing_roster": [], 
        "records_roster": []
    })
    
    for roster in all_rosters:
        company_name = roster['company_name']
        artist_name = roster['artist_name']
        roster_type = roster['roster_type']
        
        # Add to appropriate roster
        if roster_type == 'management':
            companies[company_name]["management_roster"].append(artist_name)
        elif roster_type == 'publishing':
            companies[company_name]["publishing_roster"].append(artist_name)
        elif roster_type == 'records':
            companies[company_name]["records_roster"].append(artist_name)
    
    # Display each company's roster
    for company_name, rosters in companies.items():
        print(f"\n🏢 {company_name}")
        print("-" * 30)
        print(f"Management: {len(rosters['management_roster'])} artists")
        print(f"Publishing: {len(rosters['publishing_roster'])} artists") 
        print(f"Records: {len(rosters['records_roster'])} artists")
        
        # Show sample artists
        if rosters['management_roster']:
            sample = rosters['management_roster'][:3]
            print(f"  Management sample: {', '.join(sample)}{'...' if len(rosters['management_roster']) > 3 else ''}")
        
        if rosters['publishing_roster']:
            sample = rosters['publishing_roster'][:3]
            print(f"  Publishing sample: {', '.join(sample)}{'...' if len(rosters['publishing_roster']) > 3 else ''}")
            
        if rosters['records_roster']:
            sample = rosters['records_roster'][:3]
            print(f"  Records sample: {', '.join(sample)}{'...' if len(rosters['records_roster']) > 3 else ''}")
    
    # Summary
    total_companies = len(companies)
    total_artists = sum(len(rosters['management_roster']) + len(rosters['publishing_roster']) + len(rosters['records_roster']) 
                       for rosters in companies.values())
    
    print(f"\n📊 Summary:")
    print(f"  Total Companies: {total_companies}")
    print(f"  Total Artists: {total_artists}")
    
    # Export to JSON in roster.json format
    export_data = []
    for company_name, rosters in companies.items():
        company_data = {
            "music_company": company_name,
            "management_roster": rosters['management_roster'],
            "publishing_roster": rosters['publishing_roster'],
            "records_roster": rosters['records_roster']
        }
        export_data.append(company_data)
    
    # Save to file
    with open("data/roster_export.json", 'w', encoding='utf-8') as f:
        json.dump(export_data, f, indent=2, ensure_ascii=False)
    
    print(f"💾 Exported to: data/roster_export.json")

if __name__ == "__main__":
    main() 