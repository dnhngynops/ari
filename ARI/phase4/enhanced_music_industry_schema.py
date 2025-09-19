#!/usr/bin/env python3
"""
Enhanced Music Industry Database Schema
=======================================

Creates sophisticated music industry classification system:
1. Music Companies (with multi-vertical capabilities)
2. Agencies (booking, talent representation)  
3. Creator-Company Relationships
4. Creator-Agency Relationships

This gives us competitive advantage with industry-accurate mapping.
"""

import sqlite3
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional

class EnhancedMusicIndustrySchema:
    """Enhanced database schema for sophisticated music industry classification"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
    def create_enhanced_schema(self):
        """Create the enhanced music industry database schema"""
        self.logger.info("🚀 Creating Enhanced Music Industry Schema")
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 1. MUSIC COMPANIES TABLE
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS music_companies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    normalized_name TEXT NOT NULL,
                    website TEXT,
                    company_type TEXT NOT NULL, -- 'independent', 'major_label_group', 'indie_publisher', etc.
                    capabilities TEXT NOT NULL, -- JSON array: ['management', 'publishing', 'label']
                    parent_company_id INTEGER,
                    parent_company_name TEXT,
                    established_year INTEGER,
                    headquarters TEXT,
                    description TEXT,
                    verified BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT, -- JSON for additional info
                    FOREIGN KEY (parent_company_id) REFERENCES music_companies(id)
                )
            """)
            
            # 2. AGENCIES TABLE  
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS agencies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    normalized_name TEXT NOT NULL,
                    website TEXT,
                    agency_type TEXT NOT NULL, -- 'booking', 'talent', 'literary', 'brand'
                    specialization TEXT, -- 'live_performance', 'brand_deals', 'sync', 'multi_service'
                    tier TEXT, -- 'major', 'boutique', 'regional'
                    established_year INTEGER,
                    headquarters TEXT,
                    description TEXT,
                    verified BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT,
                    UNIQUE(name)
                )
            """)
            
            # 3. CREATOR-COMPANY RELATIONSHIPS
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS creator_company_relationships (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    creator_name TEXT NOT NULL,
                    creator_type TEXT, -- 'producer', 'songwriter', 'artist'
                    company_id INTEGER NOT NULL,
                    company_name TEXT NOT NULL, -- Denormalized for easier queries
                    relationship_type TEXT NOT NULL, -- 'management', 'publishing', 'label', 'distribution'
                    relationship_status TEXT DEFAULT 'active', -- 'active', 'inactive', 'rumored'
                    start_date DATE,
                    end_date DATE,
                    is_active BOOLEAN DEFAULT TRUE,
                    source_url TEXT, -- Where we discovered this relationship
                    confidence_score REAL DEFAULT 0.5,
                    verified BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    notes TEXT,
                    FOREIGN KEY (company_id) REFERENCES music_companies(id)
                )
            """)
            
            # 4. CREATOR-AGENCY RELATIONSHIPS
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS creator_agency_relationships (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    creator_name TEXT NOT NULL,
                    creator_type TEXT, -- 'producer', 'songwriter', 'artist'
                    agency_id INTEGER NOT NULL,
                    agency_name TEXT NOT NULL, -- Denormalized for easier queries
                    representation_type TEXT NOT NULL, -- 'booking', 'brand', 'sync', 'general_talent'
                    relationship_status TEXT DEFAULT 'active',
                    start_date DATE,
                    end_date DATE,
                    is_active BOOLEAN DEFAULT TRUE,
                    source_url TEXT,
                    confidence_score REAL DEFAULT 0.5,
                    verified BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    notes TEXT,
                    FOREIGN KEY (agency_id) REFERENCES agencies(id)
                )
            """)
            
            # 5. COMPANY ROSTER PAGES (Enhanced tracking)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS company_roster_pages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    company_id INTEGER,
                    agency_id INTEGER,
                    url TEXT NOT NULL UNIQUE,
                    page_type TEXT NOT NULL, -- 'management_roster', 'publishing_roster', 'label_roster', 'booking_roster'
                    page_title TEXT,
                    last_scraped TIMESTAMP,
                    last_updated TIMESTAMP, -- When the page content was last changed
                    creators_found INTEGER DEFAULT 0,
                    active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT,
                    CHECK ((company_id IS NOT NULL AND agency_id IS NULL) OR 
                           (company_id IS NULL AND agency_id IS NOT NULL)),
                    FOREIGN KEY (company_id) REFERENCES music_companies(id),
                    FOREIGN KEY (agency_id) REFERENCES agencies(id)
                )
            """)
            
            # Create indexes for performance
            self._create_indexes(cursor)
            
            conn.commit()
            self.logger.info("✅ Enhanced music industry schema created successfully")
            
    def _create_indexes(self, cursor):
        """Create performance indexes"""
        indexes = [
            # Music Companies
            "CREATE INDEX IF NOT EXISTS idx_music_companies_normalized_name ON music_companies(normalized_name)",
            "CREATE INDEX IF NOT EXISTS idx_music_companies_type ON music_companies(company_type)",
            "CREATE INDEX IF NOT EXISTS idx_music_companies_parent ON music_companies(parent_company_id)",
            
            # Agencies  
            "CREATE INDEX IF NOT EXISTS idx_agencies_normalized_name ON agencies(normalized_name)",
            "CREATE INDEX IF NOT EXISTS idx_agencies_type ON agencies(agency_type)",
            
            # Creator-Company Relationships
            "CREATE INDEX IF NOT EXISTS idx_creator_company_creator ON creator_company_relationships(creator_name)",
            "CREATE INDEX IF NOT EXISTS idx_creator_company_company ON creator_company_relationships(company_id)",
            "CREATE INDEX IF NOT EXISTS idx_creator_company_type ON creator_company_relationships(relationship_type)",
            "CREATE INDEX IF NOT EXISTS idx_creator_company_active ON creator_company_relationships(is_active)",
            
            # Creator-Agency Relationships
            "CREATE INDEX IF NOT EXISTS idx_creator_agency_creator ON creator_agency_relationships(creator_name)",
            "CREATE INDEX IF NOT EXISTS idx_creator_agency_agency ON creator_agency_relationships(agency_id)",
            "CREATE INDEX IF NOT EXISTS idx_creator_agency_type ON creator_agency_relationships(representation_type)",
            
            # Roster Pages
            "CREATE INDEX IF NOT EXISTS idx_roster_pages_company ON company_roster_pages(company_id)",
            "CREATE INDEX IF NOT EXISTS idx_roster_pages_agency ON company_roster_pages(agency_id)",
            "CREATE INDEX IF NOT EXISTS idx_roster_pages_type ON company_roster_pages(page_type)",
        ]
        
        for index_sql in indexes:
            cursor.execute(index_sql)
    
    def seed_known_companies(self):
        """Seed database with known major music companies and agencies"""
        self.logger.info("🌱 Seeding known music companies and agencies")
        
        # Major music companies
        major_companies = [
            {
                'name': 'Universal Music Publishing Group',
                'normalized_name': 'universal music publishing group',
                'website': 'https://www.umusicpub.com',
                'company_type': 'major_publisher',
                'capabilities': ['publishing'],
                'parent_company_name': 'Universal Music Group',
                'headquarters': 'Santa Monica, CA',
                'description': 'World\'s largest music publisher'
            },
            {
                'name': 'Sony Music Publishing',
                'normalized_name': 'sony music publishing', 
                'website': 'https://www.sonymusicpub.com',
                'company_type': 'major_publisher',
                'capabilities': ['publishing'],
                'parent_company_name': 'Sony Music Entertainment',
                'headquarters': 'New York, NY',
                'description': 'Major music publisher'
            },
            {
                'name': 'Warner Chappell Music',
                'normalized_name': 'warner chappell music',
                'website': 'https://www.warnerchappell.com',
                'company_type': 'major_publisher', 
                'capabilities': ['publishing'],
                'parent_company_name': 'Warner Music Group',
                'headquarters': 'Los Angeles, CA',
                'description': 'Major music publisher'
            },
            {
                'name': 'Concord Music Publishing',
                'normalized_name': 'concord music publishing',
                'website': 'https://concord.com',
                'company_type': 'independent',
                'capabilities': ['publishing', 'label'],
                'headquarters': 'Nashville, TN',
                'description': 'Independent music company'
            },
            {
                'name': 'Artist Publishing Group',
                'normalized_name': 'artist publishing group',
                'website': 'https://www.artistpg.com',
                'company_type': 'independent',
                'capabilities': ['management', 'publishing'],
                'headquarters': 'Los Angeles, CA',
                'description': 'Management and publishing company'
            },
            {
                'name': 'Electric Feel Entertainment',
                'normalized_name': 'electric feel entertainment',
                'website': 'https://www.electricfeelent.com',
                'company_type': 'independent',
                'capabilities': ['management', 'publishing', 'label'],
                'headquarters': 'Los Angeles, CA',
                'description': 'Multi-service music company'
            },
            {
                'name': 'Red Light Management',
                'normalized_name': 'red light management',
                'website': 'https://www.redlightmanagement.com',
                'company_type': 'management',
                'capabilities': ['management'],
                'headquarters': 'Charlottesville, VA',
                'description': 'Artist management company'
            }
        ]
        
        # Major agencies
        major_agencies = [
            {
                'name': 'Wasserman Music',
                'normalized_name': 'wasserman music',
                'website': 'https://www.teamwass.com',
                'agency_type': 'booking',
                'specialization': 'live_performance',
                'tier': 'major',
                'headquarters': 'Los Angeles, CA',
                'description': 'Major booking agency'
            },
            {
                'name': 'Creative Artists Agency',
                'normalized_name': 'creative artists agency',
                'website': 'https://www.caa.com',
                'agency_type': 'talent',
                'specialization': 'multi_service',
                'tier': 'major',
                'headquarters': 'Los Angeles, CA',
                'description': 'Major talent agency'
            },
            {
                'name': 'MN2S',
                'normalized_name': 'mn2s',
                'website': 'https://mn2s.com',
                'agency_type': 'booking',
                'specialization': 'live_performance',
                'tier': 'boutique',
                'headquarters': 'London, UK',
                'description': 'International booking agency'
            },
            {
                'name': 'BnMusic Artists',
                'normalized_name': 'bnmusic artists',
                'website': 'https://bnmusic-artists.com',
                'agency_type': 'booking',
                'specialization': 'live_performance',
                'tier': 'boutique',
                'description': 'Booking services'
            }
        ]
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Insert companies
            for company in major_companies:
                cursor.execute("""
                    INSERT OR IGNORE INTO music_companies 
                    (name, normalized_name, website, company_type, capabilities, 
                     parent_company_name, headquarters, description, verified)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    company['name'], company['normalized_name'], company['website'],
                    company['company_type'], json.dumps(company['capabilities']),
                    company.get('parent_company_name'), company.get('headquarters'),
                    company['description'], True
                ))
            
            # Insert agencies
            for agency in major_agencies:
                cursor.execute("""
                    INSERT OR IGNORE INTO agencies
                    (name, normalized_name, website, agency_type, specialization,
                     tier, headquarters, description, verified)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    agency['name'], agency['normalized_name'], agency['website'],
                    agency['agency_type'], agency['specialization'],
                    agency['tier'], agency.get('headquarters'),
                    agency['description'], True
                ))
            
            conn.commit()
            
        self.logger.info(f"✅ Seeded {len(major_companies)} music companies and {len(major_agencies)} agencies")
    
    def get_schema_stats(self) -> Dict:
        """Get statistics about the new schema"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            stats = {}
            
            # Count music companies
            cursor.execute("SELECT COUNT(*) FROM music_companies")
            stats['music_companies'] = cursor.fetchone()[0]
            
            # Count agencies
            cursor.execute("SELECT COUNT(*) FROM agencies")
            stats['agencies'] = cursor.fetchone()[0]
            
            # Count relationships
            cursor.execute("SELECT COUNT(*) FROM creator_company_relationships")
            stats['creator_company_relationships'] = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM creator_agency_relationships")
            stats['creator_agency_relationships'] = cursor.fetchone()[0]
            
            # Count roster pages
            cursor.execute("SELECT COUNT(*) FROM company_roster_pages")
            stats['roster_pages'] = cursor.fetchone()[0]
            
            return stats

def main():
    """Initialize enhanced music industry schema"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("🚀 ENHANCED MUSIC INDUSTRY DATABASE SCHEMA")
    print("=" * 60)
    
    schema = EnhancedMusicIndustrySchema(db_path)
    
    # Create schema
    schema.create_enhanced_schema()
    
    # Seed with known companies
    schema.seed_known_companies()
    
    # Show stats
    stats = schema.get_schema_stats()
    
    print(f"\n📊 ENHANCED SCHEMA STATISTICS:")
    print(f"   🏢 Music Companies: {stats['music_companies']}")
    print(f"   🎭 Agencies: {stats['agencies']}")
    print(f"   🔗 Creator-Company Relationships: {stats['creator_company_relationships']}")  
    print(f"   🔗 Creator-Agency Relationships: {stats['creator_agency_relationships']}")
    print(f"   📋 Company Roster Pages: {stats['roster_pages']}")
    
    print(f"\n✅ ENHANCED MUSIC INDUSTRY SCHEMA READY!")
    print("🎯 Competitive advantage: Sophisticated industry-accurate classification")

if __name__ == "__main__":
    main() 