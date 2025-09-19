#!/usr/bin/env python3
"""
SQLite Database Handler for Roster Data
=======================================

Handles database operations for storing and querying roster information.
"""

import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional

def ensure_data_dir():
    """Ensure data directory exists"""
    data_dir = "data"
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    return data_dir

class RosterDatabase:
    """SQLite database handler for roster data"""
    
    def __init__(self, db_path: str = "data/roster.db"):
        """Initialize database connection"""
        self.db_path = db_path
        ensure_data_dir()
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Create companies table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS companies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create roster table with roster types
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS rosters (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    company_id INTEGER NOT NULL,
                    roster_type TEXT NOT NULL,  -- 'management', 'publishing', 'records'
                    artist_name TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (company_id) REFERENCES companies (id),
                    UNIQUE(company_id, roster_type, artist_name)
                )
            ''')
            
            # Create indexes for better performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_rosters_company ON rosters(company_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_rosters_type ON rosters(roster_type)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_rosters_artist ON rosters(artist_name)')
            
            conn.commit()
            print(f"✅ Database initialized: {self.db_path}")
    
    def insert_roster_data(self, roster_data: List[Dict[str, Any]]) -> int:
        """Insert roster data into database"""
        inserted_count = 0
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            for entry in roster_data:
                try:
                    # Insert or get company
                    company_name = entry['music_company']
                    cursor.execute(
                        'INSERT OR IGNORE INTO companies (name) VALUES (?)',
                        (company_name,)
                    )
                    
                    # Get company ID
                    cursor.execute('SELECT id FROM companies WHERE name = ?', (company_name,))
                    company_id = cursor.fetchone()[0]
                    
                    # Insert roster data for each roster type
                    roster_types = ['management_roster', 'publishing_roster', 'records_roster']
                    
                    for roster_type in roster_types:
                        if roster_type in entry and entry[roster_type]:
                            # Extract the base type name (remove '_roster' suffix)
                            type_name = roster_type.replace('_roster', '')
                            
                            for artist_name in entry[roster_type]:
                                cursor.execute('''
                                    INSERT OR IGNORE INTO rosters 
                                    (company_id, roster_type, artist_name)
                                    VALUES (?, ?, ?)
                                ''', (company_id, type_name, artist_name))
                                
                                if cursor.rowcount > 0:
                                    inserted_count += 1
                        
                except Exception as e:
                    print(f"⚠️  Error inserting entry {entry}: {str(e)}")
                    continue
            
            conn.commit()
        
        print(f"✅ Inserted {inserted_count} new roster entries into database")
        return inserted_count
    
    def get_all_rosters(self) -> List[Dict[str, Any]]:
        """Get all roster entries with company information"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row  # Enable column access by name
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    r.id,
                    comp.name as company_name,
                    r.roster_type,
                    r.artist_name,
                    r.created_at
                FROM rosters r
                JOIN companies comp ON r.company_id = comp.id
                ORDER BY comp.name, r.roster_type, r.artist_name
            ''')
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_rosters_by_company(self, company_name: str) -> List[Dict[str, Any]]:
        """Get all roster entries for a specific company"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    r.id,
                    comp.name as company_name,
                    r.roster_type,
                    r.artist_name,
                    r.created_at
                FROM rosters r
                JOIN companies comp ON r.company_id = comp.id
                WHERE comp.name = ?
                ORDER BY r.roster_type, r.artist_name
            ''', (company_name,))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_artists_by_roster_type(self, roster_type: str) -> List[Dict[str, Any]]:
        """Get all artists of a specific roster type"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    r.id,
                    comp.name as company_name,
                    r.roster_type,
                    r.artist_name,
                    r.created_at
                FROM rosters r
                JOIN companies comp ON r.company_id = comp.id
                WHERE r.roster_type = ?
                ORDER BY comp.name, r.artist_name
            ''', (roster_type,))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def search_artists(self, search_term: str) -> List[Dict[str, Any]]:
        """Search for artists by name"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    r.id,
                    comp.name as company_name,
                    r.roster_type,
                    r.artist_name,
                    r.created_at
                FROM rosters r
                JOIN companies comp ON r.company_id = comp.id
                WHERE r.artist_name LIKE ?
                ORDER BY comp.name, r.roster_type, r.artist_name
            ''', (f'%{search_term}%',))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Get total counts
            cursor.execute('SELECT COUNT(*) FROM companies')
            total_companies = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM rosters')
            total_rosters = cursor.fetchone()[0]
            
            # Get counts by roster type
            cursor.execute('''
                SELECT roster_type, COUNT(*) as count
                FROM rosters
                GROUP BY roster_type
                ORDER BY roster_type
            ''')
            roster_type_counts = dict(cursor.fetchall())
            
            # Get counts by company
            cursor.execute('''
                SELECT comp.name, COUNT(*) as count
                FROM rosters r
                JOIN companies comp ON r.company_id = comp.id
                GROUP BY comp.name
                ORDER BY comp.name
            ''')
            company_counts = dict(cursor.fetchall())
            
            return {
                'total_companies': total_companies,
                'total_rosters': total_rosters,
                'roster_type_counts': roster_type_counts,
                'company_counts': company_counts
            }
    
    def export_to_json(self, filename: str = "data/roster_export.json"):
        """Export database to JSON format matching the input structure"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Get all companies
            cursor.execute('SELECT id, name FROM companies ORDER BY name')
            companies = cursor.fetchall()
            
            export_data = []
            
            for company_id, company_name in companies:
                # Get roster data for this company
                cursor.execute('''
                    SELECT roster_type, artist_name
                    FROM rosters
                    WHERE company_id = ?
                    ORDER BY roster_type, artist_name
                ''', (company_id,))
                
                roster_entries = cursor.fetchall()
                
                # Organize by roster type
                company_data = {
                    'music_company': company_name,
                    'management_roster': [],
                    'publishing_roster': [],
                    'records_roster': []
                }
                
                for roster_type, artist_name in roster_entries:
                    roster_key = f"{roster_type}_roster"
                    if roster_key in company_data:
                        company_data[roster_key].append(artist_name)
                
                export_data.append(company_data)
        
        # Write to file
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Exported {len(export_data)} companies to {filename}")
        return export_data

def main():
    """Test database operations"""
    db = RosterDatabase()
    
    # Test with sample data
    sample_data = [
        {
            "music_company": "Test Company",
            "management_roster": ["Artist 1", "Artist 2"],
            "publishing_roster": ["Artist 3"],
            "records_roster": []
        }
    ]
    
    db.insert_roster_data(sample_data)
    
    # Show stats
    stats = db.get_database_stats()
    print("Database Stats:", json.dumps(stats, indent=2))

if __name__ == "__main__":
    main() 