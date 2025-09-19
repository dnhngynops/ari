#!/usr/bin/env python3
"""
Save Phase 3 Genre Analysis Results to Database
==============================================

This script reads the genre analysis JSON results and saves them to the database.
"""

import json
import sqlite3
import os
from datetime import datetime
from pathlib import Path

def save_genres_to_database(json_file_path: str, db_path: str):
    """Save genre classifications from JSON analysis to database"""
    
    # Load the analysis results
    print(f"📊 Loading analysis results from {json_file_path}...")
    with open(json_file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    results = data.get('results', [])
    print(f"   Found {len(results)} artist classifications")
    
    # Connect to database
    print(f"🗄️  Connecting to database at {db_path}...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Clear existing genre data (optional - comment out to keep existing)
    print("🗑️  Clearing existing genre data...")
    cursor.execute("DELETE FROM artist_genres")
    
    # Insert new genre classifications
    successful_inserts = 0
    failed_inserts = 0
    
    print("💾 Saving genre classifications to database...")
    
    for result in results:
        artist_name = result.get('artist_name')
        genre = result.get('genre')
        confidence = result.get('confidence', 0.0)
        secondary_genres = result.get('secondary_genres', [])
        market_segment = result.get('market_segment', 'Unknown')
        
        if not artist_name:
            continue
            
        # Find artist_id from artists table
        cursor.execute("SELECT id FROM artists WHERE name = ?", (artist_name,))
        artist_row = cursor.fetchone()
        
        if not artist_row:
            print(f"   ⚠️  Artist not found in database: {artist_name}")
            failed_inserts += 1
            continue
            
        artist_id = artist_row[0]
        
        # Prepare secondary genres as JSON string
        secondary_genres_json = json.dumps(secondary_genres) if secondary_genres else None
        
        # Skip UNKNOWN genres
        if genre == 'UNKNOWN':
            failed_inserts += 1
            continue
        
        try:
            # Insert genre classification
            cursor.execute("""
                INSERT INTO artist_genres (
                    artist_id, 
                    primary_genre, 
                    confidence_score, 
                    secondary_genres, 
                    market_segment, 
                    classification_method, 
                    processed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                artist_id,
                genre,
                confidence,
                secondary_genres_json,
                market_segment,
                'multi_source_phase3',
                datetime.now().isoformat()
            ))
            
            successful_inserts += 1
            
            if successful_inserts % 100 == 0:
                print(f"   📊 Processed {successful_inserts} artists...")
                
        except Exception as e:
            print(f"   ❌ Error inserting {artist_name}: {e}")
            failed_inserts += 1
    
    # Commit changes
    conn.commit()
    print(f"✅ Database updated!")
    print(f"   💾 Successful inserts: {successful_inserts}")
    print(f"   ❌ Failed inserts: {failed_inserts}")
    
    # Verify results
    cursor.execute("SELECT COUNT(*) FROM artist_genres")
    total_in_db = cursor.fetchone()[0]
    
    cursor.execute("""
        SELECT primary_genre, COUNT(*) as count 
        FROM artist_genres 
        GROUP BY primary_genre 
        ORDER BY count DESC
        LIMIT 10
    """)
    top_genres = cursor.fetchall()
    
    print(f"\n📈 DATABASE VERIFICATION:")
    print(f"   Total genres in database: {total_in_db}")
    print(f"   Top genres:")
    for genre, count in top_genres:
        print(f"     - {genre}: {count} artists")
    
    conn.close()

def main():
    # Find the latest analysis file
    data_dir = Path(__file__).parent / "data"
    analysis_files = list(data_dir.glob("normalized_complete_analysis_*.json"))
    
    if not analysis_files:
        print("❌ No analysis files found in phase3/data/")
        return
    
    # Get the most recent file
    latest_file = max(analysis_files, key=lambda f: f.stat().st_mtime)
    print(f"📁 Using latest analysis file: {latest_file.name}")
    
    # Database path (using memory from previous conversations)
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Database not found at {db_path}")
        return
    
    # Save to database
    save_genres_to_database(str(latest_file), db_path)
    print("\n🎉 Genre classifications successfully saved to database!")

if __name__ == "__main__":
    main() 