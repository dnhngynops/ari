#!/usr/bin/env python3
"""
Update URL Category Constraints
===============================

Updates the producer_urls table CHECK constraint to include
enhanced DSP classification categories.
"""

import sqlite3
import logging

def update_url_constraints(db_path: str):
    """Update producer_urls table to support enhanced DSP categories"""
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    logger.info("🔧 Updating producer_urls table constraints")
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Create new table with updated constraints
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS producer_urls_new (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producer_name TEXT NOT NULL,
                producer_id INTEGER,
                url TEXT NOT NULL,
                url_category TEXT NOT NULL CHECK(url_category IN (
                    'social_media', 'wikipedia', 'credit_source', 'publication', 
                    'dsp_platform', 'official_website', 'google_ai_summary', 'roster_pages',
                    'dsp_artist_page', 'dsp_producer_playlist', 'dsp_songwriter_credits',
                    'dsp_playlist', 'dsp_album', 'dsp_track', 'dsp_generic'
                )),
                title TEXT,
                snippet TEXT,
                search_query TEXT,
                capture_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                active BOOLEAN DEFAULT TRUE,
                processed BOOLEAN DEFAULT FALSE,
                FOREIGN KEY (producer_id) REFERENCES producers(id),
                UNIQUE(url, producer_name)
            )
        """)
        
        # Copy all data from old table
        cursor.execute("""
            INSERT INTO producer_urls_new 
            SELECT * FROM producer_urls
        """)
        
        # Drop old table
        cursor.execute("DROP TABLE producer_urls")
        
        # Rename new table
        cursor.execute("ALTER TABLE producer_urls_new RENAME TO producer_urls")
        
        # Recreate indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_urls_category ON producer_urls(url_category)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_urls_producer ON producer_urls(producer_name)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_urls_url ON producer_urls(url)")
        
        conn.commit()
        
        logger.info("✅ Updated producer_urls constraints successfully")

def main():
    """Update URL constraints"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    print("🔧 UPDATING URL CATEGORY CONSTRAINTS")
    print("=" * 50)
    
    update_url_constraints(db_path)
    
    print("✅ CONSTRAINTS UPDATED - Ready for enhanced DSP classification!")

if __name__ == "__main__":
    main() 