#!/usr/bin/env python3
"""
Database Artist Normalization Script

This script fixes the critical issue where collaborative tracks like:
"21 Savage, Lil Durk, Metro Boomin" are treated as single artists.

Creates proper normalized structure:
- artists table (unique artists)
- song_artists junction table (many-to-many relationship)
"""

import os
import sys
import sqlite3
import re
from typing import List, Set, Dict, Tuple
from datetime import datetime

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

class ArtistDataNormalizer:
    """
    Normalizes artist data in the music industry database
    """
    
    def __init__(self, db_path: str = None):
        # Import centralized database configuration
        from core.config.database_config import DATABASE_PATH, get_backup_path
        
        self.db_path = db_path or DATABASE_PATH
        self.backup_path = get_backup_path()
        
        # Common separators for artist names
        self.separators = [
            ', ',  # Most common
            ' & ',
            ' and ',
            ' feat. ',
            ' feat ',
            ' featuring ',
            ' ft. ',
            ' ft ',
            ' x ',
            ' X ',
            ' with ',
            ' vs. ',
            ' vs ',
        ]
        
        # Special cases that shouldn't be split
        self.special_cases = {
            'Outkast',
            'Twenty One Pilots',
            'Thirty Seconds to Mars',
            'Three Days Grace',
            'Five Finger Death Punch',
            'System of a Down',
            'Queens of the Stone Age',
            'Kings of Leon',
            'Rage Against the Machine',
            'Pearl Jam',
            'Stone Temple Pilots',
            'Alice in Chains',
            'Jane\'s Addiction',
            'Guns N\' Roses',
            'Blind Melon',
            'Mad Season',
            'Temple of the Dog',
            'Audioslave',
            'Velvet Revolver',
            'Foo Fighters',
            'Red Hot Chili Peppers',
            'Black Sabbath',
            'Led Zeppelin',
            'Pink Floyd',
            'The Beatles',
            'The Rolling Stones',
            'The Who',
            'The Doors',
            'The Eagles',
            'Fleetwood Mac',
            'Creedence Clearwater Revival',
            'Buffalo Springfield',
            'Crosby, Stills, Nash & Young',
            'Crosby, Stills & Nash',
            'Simon & Garfunkel',
            'Hall & Oates',
            'Sonny & Cher',
            'The Righteous Brothers',
            'Sam & Dave',
            'Peaches & Herb',
            'Ashford & Simpson',
            'Womack & Womack',
            'Ike & Tina Turner',
        }
    
    def backup_database(self):
        """Create a backup of the database before modifications"""
        
        print(f"📋 Creating database backup...")
        
        # Copy database file
        import shutil
        shutil.copy2(self.db_path, self.backup_path)
        
        print(f"✅ Backup created: {self.backup_path}")
        
        return self.backup_path
    
    def analyze_current_artist_data(self) -> Dict[str, any]:
        """Analyze current artist data to understand the scope of the problem"""
        
        print(f"🔍 Analyzing current artist data...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all unique artist names
        cursor.execute("SELECT DISTINCT artist_name FROM songs ORDER BY artist_name")
        all_artists = [row[0] for row in cursor.fetchall()]
        
        # Analyze patterns
        collaborative_tracks = []
        solo_artists = []
        potential_issues = []
        
        for artist_name in all_artists:
            # Check if it contains common separators
            has_separator = any(sep in artist_name for sep in self.separators)
            
            if has_separator and artist_name not in self.special_cases:
                collaborative_tracks.append(artist_name)
            else:
                solo_artists.append(artist_name)
            
            # Check for potential issues
            if ',' in artist_name and len(artist_name.split(',')) > 3:
                potential_issues.append(artist_name)
        
        analysis = {
            'total_artist_entries': len(all_artists),
            'collaborative_tracks': len(collaborative_tracks),
            'solo_artists': len(solo_artists),
            'potential_issues': len(potential_issues),
            'sample_collaborative': collaborative_tracks[:10],
            'sample_issues': potential_issues[:5],
            'separator_usage': {}
        }
        
        # Count separator usage
        for sep in self.separators:
            count = sum(1 for artist in all_artists if sep in artist)
            if count > 0:
                analysis['separator_usage'][sep] = count
        
        conn.close()
        
        return analysis
    
    def parse_artist_names(self, artist_name: str) -> List[str]:
        """Parse a potentially collaborative artist name into individual artists"""
        
        # Check if it's a special case that shouldn't be split
        if artist_name in self.special_cases:
            return [artist_name.strip()]
        
        # Start with the original name
        artists = [artist_name]
        
        # Apply separators in order of priority
        for separator in self.separators:
            new_artists = []
            for artist in artists:
                if separator in artist:
                    # Split by this separator
                    parts = artist.split(separator)
                    new_artists.extend([part.strip() for part in parts if part.strip()])
                else:
                    new_artists.append(artist)
            artists = new_artists
        
        # Clean up results
        cleaned_artists = []
        for artist in artists:
            # Remove common prefixes/suffixes
            artist = re.sub(r'^(feat\.|ft\.|featuring)\s+', '', artist, flags=re.IGNORECASE)
            artist = re.sub(r'\s+(feat\.|ft\.|featuring)$', '', artist, flags=re.IGNORECASE)
            artist = artist.strip()
            
            if artist and artist not in cleaned_artists:
                cleaned_artists.append(artist)
        
        return cleaned_artists
    
    def create_normalized_tables(self):
        """Create the normalized database structure"""
        
        print(f"🔧 Creating normalized database structure...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create artists table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS artists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                normalized_name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create song_artists junction table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS song_artists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                song_id INTEGER NOT NULL,
                artist_id INTEGER NOT NULL,
                is_primary_artist BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (song_id) REFERENCES songs (id),
                FOREIGN KEY (artist_id) REFERENCES artists (id),
                UNIQUE(song_id, artist_id)
            )
        """)
        
        # Create indexes for performance
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_artists_name ON artists(name)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_artists_normalized_name ON artists(normalized_name)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_song_artists_song_id ON song_artists(song_id)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_song_artists_artist_id ON song_artists(artist_id)
        """)
        
        conn.commit()
        conn.close()
        
        print(f"✅ Normalized tables created")
    
    def normalize_artist_name(self, name: str) -> str:
        """Create a normalized version of artist name for matching"""
        
        # Convert to lowercase
        normalized = name.lower()
        
        # Remove common prefixes/suffixes
        normalized = re.sub(r'^(the|a|an)\s+', '', normalized)
        normalized = re.sub(r'\s+(the|a|an)$', '', normalized)
        
        # Remove special characters
        normalized = re.sub(r'[^\w\s]', '', normalized)
        
        # Replace multiple spaces with single space
        normalized = re.sub(r'\s+', ' ', normalized)
        
        return normalized.strip()
    
    def populate_artists_table(self):
        """Populate the artists table with unique artists"""
        
        print(f"👥 Populating artists table...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all unique artist names from songs
        cursor.execute("SELECT DISTINCT artist_name FROM songs ORDER BY artist_name")
        all_artist_names = [row[0] for row in cursor.fetchall()]
        
        # Parse and collect unique artists
        unique_artists = set()
        artist_mapping = {}  # original_name -> list of parsed artists
        
        for original_name in all_artist_names:
            parsed_artists = self.parse_artist_names(original_name)
            artist_mapping[original_name] = parsed_artists
            unique_artists.update(parsed_artists)
        
        # Insert unique artists
        artists_inserted = 0
        for artist_name in sorted(unique_artists):
            normalized_name = self.normalize_artist_name(artist_name)
            
            try:
                cursor.execute("""
                    INSERT OR IGNORE INTO artists (name, normalized_name) 
                    VALUES (?, ?)
                """, (artist_name, normalized_name))
                
                if cursor.rowcount > 0:
                    artists_inserted += 1
                    
            except sqlite3.IntegrityError:
                # Artist already exists, skip
                pass
        
        conn.commit()
        
        print(f"✅ Inserted {artists_inserted} unique artists")
        print(f"📊 Total unique artists: {len(unique_artists)}")
        
        return artist_mapping
    
    def populate_song_artists_table(self, artist_mapping: Dict[str, List[str]]):
        """Populate the song_artists junction table"""
        
        print(f"🔗 Populating song_artists junction table...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all songs with their artist names
        cursor.execute("SELECT id, artist_name FROM songs")
        songs_data = cursor.fetchall()
        
        relationships_created = 0
        
        for song_id, original_artist_name in songs_data:
            parsed_artists = artist_mapping.get(original_artist_name, [original_artist_name])
            
            for i, artist_name in enumerate(parsed_artists):
                # Get artist ID
                cursor.execute("SELECT id FROM artists WHERE name = ?", (artist_name,))
                result = cursor.fetchone()
                
                if result:
                    artist_id = result[0]
                    is_primary = i == 0  # First artist is primary
                    
                    try:
                        cursor.execute("""
                            INSERT OR IGNORE INTO song_artists (song_id, artist_id, is_primary_artist)
                            VALUES (?, ?, ?)
                        """, (song_id, artist_id, is_primary))
                        
                        if cursor.rowcount > 0:
                            relationships_created += 1
                            
                    except sqlite3.IntegrityError:
                        # Relationship already exists, skip
                        pass
        
        conn.commit()
        conn.close()
        
        print(f"✅ Created {relationships_created} song-artist relationships")
        
        return relationships_created
    
    def validate_normalization(self) -> Dict[str, any]:
        """Validate the normalization process"""
        
        print(f"✅ Validating normalization...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Count original vs normalized data
        cursor.execute("SELECT COUNT(DISTINCT artist_name) FROM songs")
        original_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM artists")
        normalized_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM song_artists")
        relationships_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM songs")
        songs_count = cursor.fetchone()[0]
        
        # Check for any orphaned data
        cursor.execute("""
            SELECT COUNT(*) FROM songs s
            LEFT JOIN song_artists sa ON s.id = sa.song_id
            WHERE sa.song_id IS NULL
        """)
        orphaned_songs = cursor.fetchone()[0]
        
        # Sample the results
        cursor.execute("""
            SELECT s.title, s.artist_name, GROUP_CONCAT(a.name, ', ') as normalized_artists
            FROM songs s
            JOIN song_artists sa ON s.id = sa.song_id
            JOIN artists a ON sa.artist_id = a.id
            GROUP BY s.id
            LIMIT 10
        """)
        sample_results = cursor.fetchall()
        
        conn.close()
        
        validation = {
            'original_artist_entries': original_count,
            'normalized_unique_artists': normalized_count,
            'total_relationships': relationships_count,
            'total_songs': songs_count,
            'orphaned_songs': orphaned_songs,
            'reduction_ratio': (original_count - normalized_count) / original_count * 100,
            'sample_results': sample_results
        }
        
        return validation
    
    def generate_normalization_report(self, analysis: Dict, validation: Dict) -> str:
        """Generate a comprehensive normalization report"""
        
        report = f"""
🎵 ARTIST DATA NORMALIZATION REPORT
{'='*60}
📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
💾 Database: {self.db_path}
🔄 Backup: {self.backup_path}

📊 BEFORE NORMALIZATION:
   Total Artist Entries: {analysis['total_artist_entries']}
   Collaborative Tracks: {analysis['collaborative_tracks']}
   Solo Artists: {analysis['solo_artists']}
   Potential Issues: {analysis['potential_issues']}

📈 AFTER NORMALIZATION:
   Unique Artists: {validation['normalized_unique_artists']}
   Song-Artist Relationships: {validation['total_relationships']}
   Data Reduction: {validation['reduction_ratio']:.1f}%
   Orphaned Songs: {validation['orphaned_songs']}

🔍 SEPARATOR USAGE:
"""
        
        for sep, count in analysis['separator_usage'].items():
            report += f"   '{sep}': {count} occurrences\n"
        
        report += f"""
✅ SAMPLE RESULTS:
   Original → Normalized
"""
        
        for title, original, normalized in validation['sample_results']:
            report += f"   '{title}' by '{original}' → '{normalized}'\n"
        
        report += f"""
{'='*60}
🎯 NORMALIZATION COMPLETE!
   Ready for accurate genre analysis on {validation['normalized_unique_artists']} unique artists.
"""
        
        return report
    
    def run_complete_normalization(self):
        """Run the complete normalization process"""
        
        print(f"🚀 STARTING ARTIST DATA NORMALIZATION")
        print(f"{'='*60}")
        
        # Step 1: Backup database
        self.backup_database()
        
        # Step 2: Analyze current data
        analysis = self.analyze_current_artist_data()
        
        print(f"\n📊 CURRENT DATA ANALYSIS:")
        print(f"   Total Artist Entries: {analysis['total_artist_entries']}")
        print(f"   Collaborative Tracks: {analysis['collaborative_tracks']}")
        print(f"   Solo Artists: {analysis['solo_artists']}")
        print(f"   Potential Issues: {analysis['potential_issues']}")
        
        print(f"\n🔍 SAMPLE COLLABORATIVE TRACKS:")
        for track in analysis['sample_collaborative']:
            print(f"   '{track}'")
        
        # Step 3: Create normalized tables
        self.create_normalized_tables()
        
        # Step 4: Populate artists table
        artist_mapping = self.populate_artists_table()
        
        # Step 5: Populate song_artists table
        self.populate_song_artists_table(artist_mapping)
        
        # Step 6: Validate normalization
        validation = self.validate_normalization()
        
        # Step 7: Generate report
        report = self.generate_normalization_report(analysis, validation)
        
        print(report)
        
        # Save report to file
        report_file = os.path.join(os.path.dirname(self.db_path), f'normalization_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt')
        with open(report_file, 'w') as f:
            f.write(report)
        
        print(f"\n📋 Report saved: {report_file}")
        
        return validation

def main():
    """Main normalization function"""
    
    print("🎵 ARTIST DATA NORMALIZATION")
    print("=" * 60)
    print("This will fix the database structure to properly handle collaborative tracks.")
    print("⚠️  This is a significant database modification!")
    print("📋 A backup will be created automatically.")
    
    proceed = input("\nProceed with normalization? (y/N): ")
    if proceed.lower() != 'y':
        print("Normalization cancelled.")
        return
    
    normalizer = ArtistDataNormalizer()
    validation = normalizer.run_complete_normalization()
    
    print(f"\n🎉 NORMALIZATION COMPLETE!")
    print(f"✅ {validation['normalized_unique_artists']} unique artists ready for genre analysis!")

if __name__ == "__main__":
    main() 