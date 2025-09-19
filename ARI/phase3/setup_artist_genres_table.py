#!/usr/bin/env python3
"""
Setup Artist Genres Table

Creates and populates the artist_genres table with results from our
previous complete artist genre classification analysis.
"""

import os
import sys
import json
import sqlite3
from datetime import datetime

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

def create_artist_genres_table():
    """Create the artist_genres table"""
    
    db_path = os.path.join(project_root, 'data', 'music_industry_production.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS artist_genres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            artist_id INTEGER NOT NULL,
            primary_genre TEXT NOT NULL,
            confidence_score REAL NOT NULL,
            secondary_genres TEXT,
            market_segment TEXT,
            classification_method TEXT,
            processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (artist_id) REFERENCES artists (id),
            UNIQUE(artist_id)
        )
    """)
    
    # Create indexes
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_artist_genres_artist_id ON artist_genres(artist_id)
    """)
    
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_artist_genres_primary_genre ON artist_genres(primary_genre)
    """)
    
    conn.commit()
    conn.close()
    
    print("✅ Artist genres table created")

def load_previous_artist_analysis():
    """Load our previous complete artist analysis results"""
    
    # Find the latest normalized analysis file
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    
    if not os.path.exists(data_dir):
        print("❌ No data directory found. Please run artist analysis first.")
        return None
    
    # Find the most recent normalized complete analysis file
    analysis_files = [f for f in os.listdir(data_dir) if f.startswith('normalized_complete_analysis_')]
    
    if not analysis_files:
        print("❌ No previous artist analysis found. Please run artist analysis first.")
        return None
    
    latest_file = sorted(analysis_files)[-1]
    file_path = os.path.join(data_dir, latest_file)
    
    print(f"📁 Loading previous analysis: {latest_file}")
    
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        return data.get('detailed_results', [])
    
    except Exception as e:
        print(f"❌ Error loading analysis file: {e}")
        return None

def populate_artist_genres_table(analysis_results):
    """Populate artist_genres table with previous analysis results"""
    
    if not analysis_results:
        print("❌ No analysis results to process")
        return
    
    db_path = os.path.join(project_root, 'data', 'music_industry_production.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get artist ID mapping
    cursor.execute("SELECT id, name FROM artists")
    artist_name_to_id = {name: id for id, name in cursor.fetchall()}
    
    inserted_count = 0
    skipped_count = 0
    
    for result in analysis_results:
        if not result.get('success', False):
            skipped_count += 1
            continue
        
        artist_name = result.get('artist_name')
        if not artist_name or artist_name not in artist_name_to_id:
            skipped_count += 1
            continue
        
        artist_id = artist_name_to_id[artist_name]
        summary = result.get('comprehensive_summary', {})
        
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO artist_genres 
                (artist_id, primary_genre, confidence_score, secondary_genres, 
                 market_segment, classification_method, processed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                artist_id,
                summary.get('primary_genre', 'unknown'),
                summary.get('confidence_score', 0.5),
                json.dumps(summary.get('secondary_tags', [])),
                summary.get('market_segment', 'Unknown'),
                'hierarchical_multi_source',
                result.get('processed_at', datetime.now().isoformat())
            ))
            
            inserted_count += 1
            
        except Exception as e:
            print(f"   ⚠️  Error inserting {artist_name}: {e}")
            skipped_count += 1
    
    conn.commit()
    conn.close()
    
    print(f"✅ Populated artist_genres table:")
    print(f"   📊 Inserted: {inserted_count} artists")
    print(f"   ⚠️  Skipped: {skipped_count} artists")
    
    return inserted_count

def validate_artist_genres_table():
    """Validate the artist_genres table"""
    
    db_path = os.path.join(project_root, 'data', 'music_industry_production.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Count total entries
    cursor.execute("SELECT COUNT(*) FROM artist_genres")
    total_count = cursor.fetchone()[0]
    
    # Count by genre
    cursor.execute("""
        SELECT primary_genre, COUNT(*) 
        FROM artist_genres 
        GROUP BY primary_genre 
        ORDER BY COUNT(*) DESC
    """)
    genre_counts = cursor.fetchall()
    
    # Sample entries
    cursor.execute("""
        SELECT a.name, ag.primary_genre, ag.confidence_score 
        FROM artist_genres ag
        JOIN artists a ON ag.artist_id = a.id
        ORDER BY ag.confidence_score DESC
        LIMIT 10
    """)
    sample_entries = cursor.fetchall()
    
    conn.close()
    
    print(f"\n📊 ARTIST GENRES TABLE VALIDATION:")
    print(f"   Total Artists: {total_count}")
    
    print(f"\n🎵 Genre Distribution:")
    for genre, count in genre_counts[:8]:
        percentage = (count / total_count) * 100 if total_count > 0 else 0
        print(f"   {genre.upper()}: {count} artists ({percentage:.1f}%)")
    
    print(f"\n🏆 Sample High-Confidence Classifications:")
    for name, genre, confidence in sample_entries:
        print(f"   {name}: {genre.upper()} ({confidence:.1%})")
    
    return total_count > 0

def main():
    """Main setup function"""
    
    print("🎤 SETTING UP ARTIST GENRES TABLE")
    print("=" * 50)
    print("This will create and populate the artist_genres table")
    print("using our previous comprehensive artist analysis.")
    
    # Step 1: Create table
    create_artist_genres_table()
    
    # Step 2: Load previous analysis
    analysis_results = load_previous_artist_analysis()
    
    if not analysis_results:
        print("\n❌ Cannot proceed without previous artist analysis.")
        print("   Please run the complete artist analysis first.")
        return False
    
    print(f"📊 Found {len(analysis_results)} artist analysis results")
    
    # Step 3: Populate table
    inserted_count = populate_artist_genres_table(analysis_results)
    
    if inserted_count == 0:
        print("\n❌ No artists were inserted. Check data compatibility.")
        return False
    
    # Step 4: Validate
    is_valid = validate_artist_genres_table()
    
    if is_valid:
        print(f"\n🎉 ARTIST GENRES TABLE SETUP COMPLETE!")
        print(f"✅ Ready for song genre classification!")
        return True
    else:
        print(f"\n❌ Table validation failed.")
        return False

if __name__ == "__main__":
    main() 