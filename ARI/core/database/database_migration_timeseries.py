#!/usr/bin/env python3
"""
Database Migration Script for Time-Series Playlist Tracking
Adds support for tracking playlist changes over time
"""

import sqlite3
import logging
from datetime import datetime
import os

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DB_NAME = "music_industry.db"

class TimeSeriesMigration:
    """Handle database migration to support time-series playlist tracking"""
    
    def __init__(self, db_name: str = DB_NAME):
        self.db_name = db_name
    
    def create_connection(self):
        """Create database connection"""
        try:
            conn = sqlite3.connect(self.db_name, timeout=20)
            conn.execute("PRAGMA foreign_keys = ON")
            return conn
        except sqlite3.Error as e:
            logger.error(f"Database connection failed: {e}")
            return None
    
    def backup_database(self):
        """Create a backup of the current database"""
        backup_name = f"{self.db_name}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        try:
            import shutil
            shutil.copy2(self.db_name, backup_name)
            logger.info(f"✅ Database backed up to: {backup_name}")
            return backup_name
        except Exception as e:
            logger.error(f"❌ Backup failed: {e}")
            return None
    
    def create_scrape_sessions_table(self, conn):
        """Create table to track each scraping session"""
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS scrape_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_name TEXT,  -- e.g., "Week 1", "Monthly Update"
                scrape_date DATE NOT NULL,
                scrape_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_playlists INTEGER,
                total_songs INTEGER,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        logger.info("✅ Created scrape_sessions table")
    
    def create_playlist_snapshots_table(self, conn):
        """Create table to track playlist state at different points in time"""
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS playlist_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                playlist_id INTEGER NOT NULL,
                scrape_session_id INTEGER NOT NULL,
                snapshot_date DATE NOT NULL,
                name TEXT NOT NULL,
                description TEXT,
                follower_count INTEGER,
                track_count INTEGER,
                owner_id TEXT,
                owner_name TEXT,
                public BOOLEAN DEFAULT TRUE,
                collaborative BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (playlist_id) REFERENCES playlists (id) ON DELETE CASCADE,
                FOREIGN KEY (scrape_session_id) REFERENCES scrape_sessions (id) ON DELETE CASCADE,
                UNIQUE(playlist_id, scrape_session_id)
            )
        """)
        logger.info("✅ Created playlist_snapshots table")
    
    def create_playlist_songs_history_table(self, conn):
        """Create table to track song positions in playlists over time"""
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS playlist_songs_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                playlist_snapshot_id INTEGER NOT NULL,
                song_id INTEGER NOT NULL,
                position INTEGER,
                added_at TIMESTAMP,
                added_by TEXT,
                scrape_date DATE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (playlist_snapshot_id) REFERENCES playlist_snapshots (id) ON DELETE CASCADE,
                FOREIGN KEY (song_id) REFERENCES songs (id) ON DELETE CASCADE,
                UNIQUE(playlist_snapshot_id, song_id)
            )
        """)
        logger.info("✅ Created playlist_songs_history table")
    
    def add_scrape_session_to_existing_data(self, conn):
        """Add a scrape session for existing data and link it"""
        cursor = conn.cursor()
        
        # Create initial scrape session for existing data
        cursor.execute("""
            INSERT INTO scrape_sessions (
                session_name, scrape_date, scrape_timestamp, 
                total_playlists, total_songs, notes
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (
            "Initial Scrape (Retroactive)",
            datetime.now().date(),
            datetime.now(),
            0,  # Will be updated
            0,  # Will be updated
            "Retroactively created session for existing data"
        ))
        
        initial_session_id = cursor.lastrowid
        
        # Count existing data
        cursor.execute("SELECT COUNT(*) FROM playlists")
        playlist_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM songs")
        song_count = cursor.fetchone()[0]
        
        # Update session with counts
        cursor.execute("""
            UPDATE scrape_sessions 
            SET total_playlists = ?, total_songs = ? 
            WHERE id = ?
        """, (playlist_count, song_count, initial_session_id))
        
        logger.info(f"✅ Created initial scrape session (ID: {initial_session_id})")
        return initial_session_id
    
    def migrate_existing_playlists(self, conn, initial_session_id):
        """Migrate existing playlist data to snapshot format"""
        cursor = conn.cursor()
        
        # Get all existing playlists
        cursor.execute("SELECT * FROM playlists")
        playlists = cursor.fetchall()
        
        # Get column names for playlists table
        cursor.execute("PRAGMA table_info(playlists)")
        playlist_cols = [col[1] for col in cursor.fetchall()]
        
        for playlist in playlists:
            playlist_dict = dict(zip(playlist_cols, playlist))
            
            # Create snapshot for each existing playlist
            cursor.execute("""
                INSERT INTO playlist_snapshots (
                    playlist_id, scrape_session_id, snapshot_date,
                    name, description, follower_count, track_count,
                    owner_id, owner_name, public, collaborative
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                playlist_dict['id'],
                initial_session_id,
                datetime.now().date(),
                playlist_dict['name'],
                playlist_dict['description'],
                playlist_dict['follower_count'],
                playlist_dict['track_count'],
                playlist_dict['owner_id'],
                playlist_dict['owner_name'],
                playlist_dict['public'],
                playlist_dict['collaborative']
            ))
            
            snapshot_id = cursor.lastrowid
            
            # Migrate existing playlist_songs to history
            cursor.execute("""
                SELECT ps.*, s.title, s.artist_name 
                FROM playlist_songs ps 
                JOIN songs s ON ps.song_id = s.id 
                WHERE ps.playlist_id = ?
                ORDER BY ps.position
            """, (playlist_dict['id'],))
            
            playlist_songs = cursor.fetchall()
            
            for song in playlist_songs:
                cursor.execute("""
                    INSERT INTO playlist_songs_history (
                        playlist_snapshot_id, song_id, position,
                        added_at, added_by, scrape_date
                    ) VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    snapshot_id,
                    song[2],  # song_id
                    song[3],  # position
                    song[4],  # added_at
                    song[5],  # added_by
                    datetime.now().date()
                ))
        
        conn.commit()
        logger.info(f"✅ Migrated {len(playlists)} existing playlists to snapshot format")
    
    def add_indexes(self, conn):
        """Add indexes for better performance on time-series queries"""
        cursor = conn.cursor()
        
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_scrape_sessions_date ON scrape_sessions(scrape_date)",
            "CREATE INDEX IF NOT EXISTS idx_playlist_snapshots_playlist ON playlist_snapshots(playlist_id)",
            "CREATE INDEX IF NOT EXISTS idx_playlist_snapshots_session ON playlist_snapshots(scrape_session_id)",
            "CREATE INDEX IF NOT EXISTS idx_playlist_snapshots_date ON playlist_snapshots(snapshot_date)",
            "CREATE INDEX IF NOT EXISTS idx_playlist_songs_history_snapshot ON playlist_songs_history(playlist_snapshot_id)",
            "CREATE INDEX IF NOT EXISTS idx_playlist_songs_history_song ON playlist_songs_history(song_id)",
            "CREATE INDEX IF NOT EXISTS idx_playlist_songs_history_date ON playlist_songs_history(scrape_date)"
        ]
        
        for index_sql in indexes:
            cursor.execute(index_sql)
        
        logger.info("✅ Added time-series indexes")
    
    def run_migration(self):
        """Execute the full migration"""
        logger.info("🚀 Starting time-series database migration...")
        
        # Create backup
        backup_file = self.backup_database()
        if not backup_file:
            logger.error("❌ Migration aborted - backup failed")
            return False
        
        conn = self.create_connection()
        if not conn:
            logger.error("❌ Migration aborted - database connection failed")
            return False
        
        try:
            # Create new tables
            self.create_scrape_sessions_table(conn)
            self.create_playlist_snapshots_table(conn)
            self.create_playlist_songs_history_table(conn)
            
            # Add initial scrape session for existing data
            initial_session_id = self.add_scrape_session_to_existing_data(conn)
            
            # Migrate existing data
            self.migrate_existing_playlists(conn, initial_session_id)
            
            # Add indexes
            self.add_indexes(conn)
            
            conn.commit()
            logger.info("🎉 Migration completed successfully!")
            logger.info(f"📁 Backup saved as: {backup_file}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Migration failed: {e}")
            conn.rollback()
            return False
        
        finally:
            conn.close()
    
    def verify_migration(self):
        """Verify the migration was successful"""
        conn = self.create_connection()
        if not conn:
            return False
        
        try:
            cursor = conn.cursor()
            
            # Check new tables exist
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name IN ('scrape_sessions', 'playlist_snapshots', 'playlist_songs_history')")
            tables = cursor.fetchall()
            
            if len(tables) != 3:
                logger.error("❌ Not all new tables were created")
                return False
            
            # Check data was migrated
            cursor.execute("SELECT COUNT(*) FROM playlist_snapshots")
            snapshot_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM playlists")
            playlist_count = cursor.fetchone()[0]
            
            if snapshot_count != playlist_count:
                logger.error(f"❌ Data migration incomplete: {snapshot_count} snapshots vs {playlist_count} playlists")
                return False
            
            logger.info("✅ Migration verification passed!")
            logger.info(f"📊 Migrated {playlist_count} playlists to time-series format")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Verification failed: {e}")
            return False
        
        finally:
            conn.close()

def main():
    """Run the migration"""
    migration = TimeSeriesMigration()
    
    print("🔄 Time-Series Database Migration")
    print("=" * 50)
    print("This will add support for tracking playlist changes over time.")
    print("A backup will be created before making any changes.")
    print()
    
    confirm = input("Proceed with migration? (y/N): ").strip().lower()
    if confirm != 'y':
        print("❌ Migration cancelled")
        return
    
    # Run migration
    if migration.run_migration():
        # Verify results
        if migration.verify_migration():
            print("\n🎉 Migration completed successfully!")
            print("Your database now supports time-series playlist tracking.")
        else:
            print("\n⚠️  Migration completed but verification failed.")
            print("Please check the logs for details.")
    else:
        print("\n❌ Migration failed!")
        print("Your original database was not modified.")

if __name__ == "__main__":
    main() 