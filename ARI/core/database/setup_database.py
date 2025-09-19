# File: setup_database.py
# Purpose: Create SQLite database structure for music industry data collection

import sqlite3
import os
from datetime import datetime

def create_database(db_path="music_industry.db"):
    """Create the music industry database with all necessary tables"""
    
    # Remove existing database if it exists (for fresh start)
    if os.path.exists(db_path):
        response = input(f"Database {db_path} already exists. Overwrite? (y/N): ")
        if response.lower() != 'y':
            print("Database setup cancelled.")
            return None
        os.remove(db_path)
    
    print(f"🗄️ Creating database: {db_path}")
    
    # Connect to database (creates it if doesn't exist)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Enable foreign key constraints
    cursor.execute("PRAGMA foreign_keys = ON")
    
    print("📋 Creating tables...")
    
    # 1. SONGS TABLE - Core song information
    cursor.execute("""
    CREATE TABLE songs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        spotify_id TEXT UNIQUE,
        title TEXT NOT NULL,
        artist_name TEXT NOT NULL,
        album_name TEXT,
        release_date DATE,
        duration_ms INTEGER,
        popularity INTEGER,
        spotify_url TEXT,
        preview_url TEXT,
        explicit BOOLEAN DEFAULT FALSE,
        energy REAL,
        danceability REAL,
        valence REAL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    print("✅ Created songs table")
    
    # 2. SONGWRITERS TABLE - Individual songwriter information
    cursor.execute("""
    CREATE TABLE songwriters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        normalized_name TEXT,  -- For matching variations
        genius_id TEXT,
        spotify_artist_id TEXT,
        birth_date DATE,
        nationality TEXT,
        genre TEXT,
        bio TEXT,
        image_url TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    print("✅ Created songwriters table")
    
    # 3. PUBLISHERS TABLE - Publishing companies
    cursor.execute("""
    CREATE TABLE publishers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        normalized_name TEXT,
        publisher_type TEXT,  -- 'major', 'independent', 'self-published'
        parent_company TEXT,
        website TEXT,
        description TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    print("✅ Created publishers table")
    
    # 4. SONG_CREDITS TABLE - Links songs to songwriters with roles
    cursor.execute("""
    CREATE TABLE song_credits (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        song_id INTEGER NOT NULL,
        songwriter_id INTEGER NOT NULL,
        credit_type TEXT NOT NULL,  -- 'writer', 'composer', 'lyricist', 'producer'
        percentage REAL,  -- Publishing percentage if known
        confirmed BOOLEAN DEFAULT FALSE,  -- Manual verification flag
        source TEXT,  -- 'genius', 'spotify', 'manual', etc.
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (song_id) REFERENCES songs (id) ON DELETE CASCADE,
        FOREIGN KEY (songwriter_id) REFERENCES songwriters (id) ON DELETE CASCADE,
        UNIQUE(song_id, songwriter_id, credit_type)
    )
    """)
    print("✅ Created song_credits table")
    
    # 5. SONGWRITER_PUBLISHERS TABLE - Links songwriters to publishers
    cursor.execute("""
    CREATE TABLE songwriter_publishers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        songwriter_id INTEGER NOT NULL,
        publisher_id INTEGER NOT NULL,
        start_date DATE,
        end_date DATE,  -- NULL if current
        deal_type TEXT,  -- 'exclusive', 'co-publishing', 'administration'
        confidence_score REAL,  -- From our publisher finder
        source TEXT,  -- 'google_search', 'manual', 'official'
        source_url TEXT,
        verified BOOLEAN DEFAULT FALSE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (songwriter_id) REFERENCES songwriters (id) ON DELETE CASCADE,
        FOREIGN KEY (publisher_id) REFERENCES publishers (id) ON DELETE CASCADE
    )
    """)
    print("✅ Created songwriter_publishers table")
    
    # 6. PLAYLISTS TABLE - Spotify playlists
    cursor.execute("""
    CREATE TABLE playlists (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        spotify_id TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        description TEXT,
        owner_id TEXT,
        owner_name TEXT,
        follower_count INTEGER,
        track_count INTEGER,
        public BOOLEAN DEFAULT TRUE,
        collaborative BOOLEAN DEFAULT FALSE,
        spotify_url TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    print("✅ Created playlists table")
    
    # 7. PLAYLIST_SONGS TABLE - Links playlists to songs
    cursor.execute("""
    CREATE TABLE playlist_songs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        playlist_id INTEGER NOT NULL,
        song_id INTEGER NOT NULL,
        position INTEGER,  -- Position in playlist
        added_at TIMESTAMP,
        added_by TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (playlist_id) REFERENCES playlists (id) ON DELETE CASCADE,
        FOREIGN KEY (song_id) REFERENCES songs (id) ON DELETE CASCADE,
        UNIQUE(playlist_id, song_id)
    )
    """)
    print("✅ Created playlist_songs table")
    
    # 8. DATA_SOURCES TABLE - Track where data came from
    cursor.execute("""
    CREATE TABLE data_sources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_name TEXT NOT NULL,  -- 'spotify', 'genius', 'google_search'
        api_key_used TEXT,
        last_accessed TIMESTAMP,
        rate_limit INTEGER,
        daily_quota INTEGER,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    print("✅ Created data_sources table")
    
    # 9. SEARCH_LOGS TABLE - Track our publisher searches
    cursor.execute("""
    CREATE TABLE search_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        songwriter_id INTEGER,
        search_query TEXT NOT NULL,
        results_found INTEGER,
        search_type TEXT,  -- 'publisher_search', 'credit_search'
        success BOOLEAN,
        error_message TEXT,
        execution_time REAL,  -- Seconds
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (songwriter_id) REFERENCES songwriters (id)
    )
    """)
    print("✅ Created search_logs table")
    
    # Create indexes for better performance
    print("📊 Creating indexes...")
    
    cursor.execute("CREATE INDEX idx_songs_spotify_id ON songs(spotify_id)")
    cursor.execute("CREATE INDEX idx_songs_artist ON songs(artist_name)")
    cursor.execute("CREATE INDEX idx_songwriters_name ON songwriters(normalized_name)")
    cursor.execute("CREATE INDEX idx_publishers_name ON publishers(normalized_name)")
    cursor.execute("CREATE INDEX idx_song_credits_song ON song_credits(song_id)")
    cursor.execute("CREATE INDEX idx_song_credits_songwriter ON song_credits(songwriter_id)")
    cursor.execute("CREATE INDEX idx_songwriter_publishers_songwriter ON songwriter_publishers(songwriter_id)")
    cursor.execute("CREATE INDEX idx_songwriter_publishers_publisher ON songwriter_publishers(publisher_id)")
    cursor.execute("CREATE INDEX idx_search_logs_songwriter ON search_logs(songwriter_id)")
    
    print("✅ Created performance indexes")
    
    # Insert initial data sources
    print("🌱 Inserting initial data...")
    
    initial_sources = [
        ('spotify', 'Spotify Web API', 100, 1000),
        ('genius', 'Genius Lyrics API', 50, 500),
        ('google_search', 'Google Search (Publisher Finder)', 100, 100),
        ('manual', 'Manual Entry', None, None)
    ]
    
    cursor.executemany("""
    INSERT INTO data_sources (source_name, api_key_used, rate_limit, daily_quota) 
    VALUES (?, ?, ?, ?)
    """, initial_sources)
    
    # Insert some common publishers from your existing data
    initial_publishers = [
        ('Universal Music Publishing Group', 'universal music publishing group', 'major'),
        ('Sony Music Publishing', 'sony music publishing', 'major'),
        ('Warner Chappell Music', 'warner chappell music', 'major'),
        ('BMG Rights Management', 'bmg rights management', 'major'),
        ('Kobalt Music Publishing', 'kobalt music publishing', 'independent'),
        ('Prescription Songs', 'prescription songs', 'independent')
    ]
    
    cursor.executemany("""
    INSERT INTO publishers (name, normalized_name, publisher_type) 
    VALUES (?, ?, ?)
    """, initial_publishers)
    
    print("✅ Inserted initial data")
    
    # Commit changes and close
    conn.commit()
    
    print(f"\n🎉 Database setup complete!")
    print(f"📁 Database file: {os.path.abspath(db_path)}")
    print(f"📊 Tables created: 9")
    print(f"🗂️ Indexes created: 9")
    print(f"🌱 Initial records: {len(initial_sources)} data sources, {len(initial_publishers)} publishers")
    
    return conn

def show_table_info(db_path="music_industry.db"):
    """Show information about all tables in the database"""
    
    if not os.path.exists(db_path):
        print(f"❌ Database {db_path} does not exist")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    print(f"\n📋 Database: {db_path}")
    print("=" * 60)
    
    for (table_name,) in tables:
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        
        print(f"\n🗂️ Table: {table_name} ({count} records)")
        print("-" * 40)
        
        for col in columns:
            col_id, name, type_name, not_null, default, pk = col
            pk_marker = " (PK)" if pk else ""
            null_marker = " NOT NULL" if not_null else ""
            default_marker = f" DEFAULT {default}" if default else ""
            print(f"  {name}: {type_name}{pk_marker}{null_marker}{default_marker}")
    
    conn.close()

def main():
    """Main function to set up the database"""
    
    print("🎯 Music Industry Database Setup")
    print("=" * 50)
    print("This will create a SQLite database for:")
    print("• Songs from Spotify")
    print("• Songwriter credits from Genius")
    print("• Publisher information from web searches")
    print("• Playlists and relationships")
    print("• Search logs and data tracking")
    
    # Create database
    conn = create_database()
    
    if conn:
        conn.close()
        
        # Show table information
        show_table_info()
        
        print(f"\n🚀 Next steps:")
        print(f"1. Set up Spotify API credentials")
        print(f"2. Set up Genius API credentials") 
        print(f"3. Create data collection scripts")
        print(f"4. Run publisher finder on collected songwriters")

if __name__ == "__main__":
    main() 