"""
Producer Data Model - Handle Individual Producers vs Producer Groups/Duos

This model handles the complex relationships between:
1. Individual producers (most common)
2. Producer groups/duos (rare but complex)
3. Real names vs stage names
4. Producer-songwriter relationships
"""

import sqlite3
from datetime import datetime
from typing import List, Dict, Optional, Union

class ProducerDataModel:
    """Handle complex producer data relationships"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.init_producer_tables()
    
    def init_producer_tables(self):
        """Initialize enhanced producer tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Enhanced producer profiles table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS producer_profiles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    normalized_name TEXT NOT NULL,
                    real_name TEXT,
                    producer_type TEXT CHECK(producer_type IN ('individual', 'group', 'duo')) DEFAULT 'individual',
                    stage_name TEXT,
                    wikipedia_url TEXT,
                    official_website TEXT,
                    spotify_songwriter_url TEXT,
                    publisher TEXT,
                    publisher_confidence REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(normalized_name)
                )
            """)
            
            # Producer group members (for duos/groups)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS producer_group_members (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    group_producer_id INTEGER NOT NULL,
                    member_name TEXT NOT NULL,
                    member_real_name TEXT,
                    member_songwriter_id INTEGER,
                    spotify_songwriter_url TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (group_producer_id) REFERENCES producer_profiles(id),
                    FOREIGN KEY (member_songwriter_id) REFERENCES songwriters(id)
                )
            """)
            
            # Captured URLs from searches
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS producer_captured_urls (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_id INTEGER NOT NULL,
                    url TEXT NOT NULL,
                    url_type TEXT CHECK(url_type IN ('wikipedia', 'official_website', 'roster_page', 'spotify_songwriter', 'instagram', 'genius', 'industry_publication')) NOT NULL,
                    title TEXT,
                    snippet TEXT,
                    captured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    processed BOOLEAN DEFAULT FALSE,
                    FOREIGN KEY (producer_id) REFERENCES producer_profiles(id)
                )
            """)
            
            conn.commit()
    
    def classify_producer_type(self, captured_urls: Dict) -> str:
        """Determine if producer is individual or group based on captured URLs"""
        spotify_songwriter_urls = captured_urls.get('spotify_songwriter', [])
        
        if len(spotify_songwriter_urls) > 1:
            return 'group'  # Multiple "is a songwriter" pages = group/duo
        elif len(spotify_songwriter_urls) == 1:
            return 'individual'  # Single "is a songwriter" page = individual
        else:
            return 'individual'  # Default to individual
    
    def extract_member_names(self, spotify_songwriter_urls: List[Dict]) -> List[Dict]:
        """Extract member names from Spotify songwriter URLs"""
        members = []
        
        for url_info in spotify_songwriter_urls:
            title = url_info.get('title', '')
            url = url_info.get('url', '')
            
            # Extract name from title like "Mark Williams (of Ojivolta) is a songwriter"
            if ' is a songwriter' in title:
                name_part = title.replace(' is a songwriter', '')
                
                # Handle "(of GroupName)" pattern
                if '(' in name_part and ')' in name_part:
                    member_name = name_part.split('(')[0].strip()
                    group_name = name_part.split('(of ')[1].split(')')[0].strip() if '(of ' in name_part else None
                else:
                    member_name = name_part.strip()
                    group_name = None
                
                members.append({
                    'name': member_name,
                    'group_name': group_name,
                    'spotify_url': url,
                    'title': title
                })
        
        return members
    
    def store_producer_search_results(self, producer_name: str, search_results: Dict) -> Dict:
        """Store complex producer search results in database"""
        
        publishers = search_results.get('publishers', [])
        captured_urls = search_results.get('captured_urls', {})
        
        # Classify producer type
        producer_type = self.classify_producer_type(captured_urls)
        
        # Extract member information for groups
        members = []
        if producer_type == 'group':
            members = self.extract_member_names(captured_urls.get('spotify_songwriter', []))
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Get or create producer profile
            cursor.execute("""
                SELECT id FROM producer_profiles WHERE normalized_name = ?
            """, (producer_name.lower(),))
            
            result = cursor.fetchone()
            
            if result:
                producer_id = result[0]
                # Update existing profile
                cursor.execute("""
                    UPDATE producer_profiles 
                    SET producer_type = ?, 
                        publisher = ?, 
                        publisher_confidence = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (
                    producer_type,
                    publishers[0]['publisher'] if publishers else None,
                    publishers[0]['confidence'] if publishers else None,
                    producer_id
                ))
            else:
                # Create new profile
                cursor.execute("""
                    INSERT INTO producer_profiles (name, normalized_name, producer_type, publisher, publisher_confidence)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    producer_name,
                    producer_name.lower(),
                    producer_type,
                    publishers[0]['publisher'] if publishers else None,
                    publishers[0]['confidence'] if publishers else None
                ))
                producer_id = cursor.lastrowid
            
            # Store captured URLs
            for url_type, urls in captured_urls.items():
                for url_info in urls:
                    cursor.execute("""
                        INSERT OR IGNORE INTO producer_captured_urls 
                        (producer_id, url, url_type, title, snippet)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        producer_id,
                        url_info['url'],
                        url_type,
                        url_info.get('title', ''),
                        url_info.get('snippet', '')
                    ))
            
            # Store group members if applicable
            if producer_type == 'group' and members:
                for member in members:
                    cursor.execute("""
                        INSERT OR IGNORE INTO producer_group_members
                        (group_producer_id, member_name, member_real_name, spotify_songwriter_url)
                        VALUES (?, ?, ?, ?)
                    """, (
                        producer_id,
                        member['name'],
                        member['name'],  # For now, assuming name is real name
                        member['spotify_url']
                    ))
            
            conn.commit()
        
        return {
            'producer_id': producer_id,
            'producer_type': producer_type,
            'members': members,
            'classification': 'group' if len(members) > 1 else 'individual'
        }
    
    def get_producer_profile(self, producer_name: str) -> Optional[Dict]:
        """Get complete producer profile including members if group"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get producer profile
            cursor.execute("""
                SELECT * FROM producer_profiles 
                WHERE normalized_name = ?
            """, (producer_name.lower(),))
            
            producer = cursor.fetchone()
            if not producer:
                return None
            
            producer_dict = dict(producer)
            
            # Get captured URLs
            cursor.execute("""
                SELECT url_type, url, title, snippet, captured_at
                FROM producer_captured_urls
                WHERE producer_id = ?
                ORDER BY url_type, captured_at DESC
            """, (producer['id'],))
            
            captured_urls = {}
            for row in cursor.fetchall():
                url_type = row['url_type']
                if url_type not in captured_urls:
                    captured_urls[url_type] = []
                captured_urls[url_type].append(dict(row))
            
            producer_dict['captured_urls'] = captured_urls
            
            # Get group members if applicable
            if producer['producer_type'] == 'group':
                cursor.execute("""
                    SELECT member_name, member_real_name, spotify_songwriter_url
                    FROM producer_group_members
                    WHERE group_producer_id = ?
                """, (producer['id'],))
                
                members = [dict(row) for row in cursor.fetchall()]
                producer_dict['members'] = members
            
            return producer_dict
    
    def get_producer_statistics(self) -> Dict:
        """Get statistics about producer data"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Count by type
            cursor.execute("""
                SELECT producer_type, COUNT(*) as count
                FROM producer_profiles
                GROUP BY producer_type
            """)
            
            type_counts = {row[0]: row[1] for row in cursor.fetchall()}
            
            # Count URLs by type
            cursor.execute("""
                SELECT url_type, COUNT(*) as count
                FROM producer_captured_urls
                GROUP BY url_type
            """)
            
            url_counts = {row[0]: row[1] for row in cursor.fetchall()}
            
            return {
                'producer_types': type_counts,
                'captured_urls': url_counts,
                'total_producers': sum(type_counts.values()),
                'total_captured_urls': sum(url_counts.values())
            }

# Example usage and testing
if __name__ == "__main__":
    # Example of how this would work with Ojivolta
    model = ProducerDataModel("../data/music_industry_production.db")
    
    # Simulate search results for Ojivolta
    example_results = {
        'publishers': [
            {'publisher': 'Superreal Publishing', 'confidence': 1.50, 'source': 'General page'}
        ],
        'captured_urls': {
            'wikipedia': [
                {'url': 'https://en.wikipedia.org/wiki/Ojivolta', 'title': 'Ojivolta', 'snippet': 'Producer duo'}
            ],
            'spotify_songwriter': [
                {'url': 'https://artists.spotify.com/c/mark-williams', 'title': 'Mark Williams (of Ojivolta) is a songwriter', 'snippet': ''},
                {'url': 'https://artists.spotify.com/c/raul-cubina', 'title': 'Raul Cubina (of Ojivolta) is a songwriter', 'snippet': ''}
            ]
        }
    }
    
    # Store the results
    result = model.store_producer_search_results("Ojivolta", example_results)
    print(f"Stored Ojivolta as: {result}")
    
    # Retrieve the profile
    profile = model.get_producer_profile("Ojivolta")
    print(f"Retrieved profile: {profile}")
    
    # Get statistics
    stats = model.get_producer_statistics()
    print(f"Database statistics: {stats}") 