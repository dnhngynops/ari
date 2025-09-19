#!/usr/bin/env python3
"""
Enhanced Discovery System
=========================

Improves the dynamic discovery of publications and publishers with:
1. Better publisher name extraction
2. Known roster pages tracking  
3. Publication confidence validation
4. Organized growth of knowledge base
"""

import sqlite3
import re
import logging
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse

class EnhancedDiscoverySystem:
    """Enhanced discovery system for publications and publishers"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.setup_logging()
        self.setup_enhanced_tables()
        
    def setup_logging(self):
        """Setup logging"""
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
    def setup_enhanced_tables(self):
        """Create enhanced discovery tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Enhanced roster pages tracking
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS known_roster_pages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    domain TEXT NOT NULL,
                    url_pattern TEXT NOT NULL,
                    publisher_name TEXT NOT NULL,
                    publisher_type TEXT, -- 'publishing', 'management', 'label'
                    confidence_score REAL NOT NULL,
                    discovery_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_verified TIMESTAMP,
                    times_seen INTEGER DEFAULT 1,
                    verified BOOLEAN DEFAULT FALSE,
                    active BOOLEAN DEFAULT TRUE,
                    metadata TEXT,
                    UNIQUE(domain, publisher_name)
                )
            """)
            
            # Enhanced publication tracking
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS publication_categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    publication_domain TEXT NOT NULL,
                    category TEXT NOT NULL, -- 'music_industry', 'general_entertainment', 'blog', etc.
                    subcategory TEXT,
                    authority_score REAL DEFAULT 0.5,
                    specialization TEXT, -- 'hip-hop', 'country', 'electronic', etc.
                    verified BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(publication_domain, category)
                )
            """)
            
            # Create indexes
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_known_roster_pages_domain ON known_roster_pages(domain)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_known_roster_pages_publisher ON known_roster_pages(publisher_name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_publication_categories_domain ON publication_categories(publication_domain)")
            
            conn.commit()
            self.logger.info("✅ Enhanced discovery tables created/updated")
    
    def extract_publisher_name_enhanced(self, url: str, title: str, snippet: str) -> Optional[Dict]:
        """Enhanced publisher name extraction with better patterns"""
        combined_text = f"{title} {snippet}".lower()
        url_lower = url.lower()
        
        # Enhanced patterns for publisher extraction
        publisher_patterns = [
            # Standard music publishers
            r'\b([A-Z][a-zA-Z\s]{2,25}(?:Music Publishing|Publishing))\b',
            r'\b([A-Z][a-zA-Z\s]{2,25}Music Group)\b', 
            r'\b([A-Z][a-zA-Z\s]{2,25}Entertainment)\b',
            r'\b([A-Z][a-zA-Z\s]{2,25}Records)\b',
            
            # Deal/signing announcements  
            r'signs? with ([A-Z][a-zA-Z\s]{2,25}(?:Publishing|Music|Entertainment|Records))',
            r'joins ([A-Z][a-zA-Z\s]{2,25}(?:Publishing|Music|Entertainment|Records))',
            r'([A-Z][a-zA-Z\s]{2,25}(?:Publishing|Music)) signs?',
            
            # Roster page titles
            r'([A-Z][a-zA-Z\s]{2,25}(?:Publishing|Music)) - (?:Artist|Writer|Producer)',
            r'(?:Artist|Writer|Producer) - ([A-Z][a-zA-Z\s]{2,25}(?:Publishing|Music))',
        ]
        
        # Extract publisher names
        extracted_publishers = set()
        
        for pattern in publisher_patterns:
            matches = re.findall(pattern, f"{title} {snippet}", re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                
                # Clean and validate
                publisher_name = self._clean_publisher_name(match)
                if self._validate_publisher_name(publisher_name):
                    extracted_publishers.add(publisher_name)
        
        if extracted_publishers:
            # Return the most likely publisher (shortest, most specific name)
            best_publisher = min(extracted_publishers, key=len)
            
            return {
                'name': best_publisher,
                'confidence': self._calculate_publisher_confidence(best_publisher, combined_text, url_lower),
                'type': self._detect_publisher_type(best_publisher, combined_text),
                'all_candidates': list(extracted_publishers)
            }
        
        return None
    
    def _clean_publisher_name(self, name: str) -> str:
        """Clean extracted publisher name"""
        # Remove common prefixes/suffixes
        name = re.sub(r'^(Signs?|Joins?|With)\s+', '', name, flags=re.IGNORECASE)
        name = re.sub(r'\s+(Signs?|Joins?|With)$', '', name, flags=re.IGNORECASE)
        
        # Remove duplicated words
        words = name.split()
        seen = set()
        unique_words = []
        for word in words:
            if word.lower() not in seen:
                unique_words.append(word)
                seen.add(word.lower())
        
        return ' '.join(unique_words).strip()
    
    def _validate_publisher_name(self, name: str) -> bool:
        """Validate if extracted publisher name is reasonable"""
        if not name or len(name) < 3 or len(name) > 50:
            return False
            
        # Must contain at least one music industry keyword
        music_keywords = ['music', 'publishing', 'entertainment', 'records', 'group']
        if not any(keyword in name.lower() for keyword in music_keywords):
            return False
            
        # Reject obvious non-publishers
        reject_patterns = [
            r'\b(?:Producer|Artist|Singer|Songwriter|Writer)\b',
            r'\b(?:Interview|Article|News|Report)\b',
            r'\b(?:How|What|When|Where|Why)\b'
        ]
        
        for pattern in reject_patterns:
            if re.search(pattern, name, re.IGNORECASE):
                return False
                
        return True
    
    def _calculate_publisher_confidence(self, publisher_name: str, text: str, url: str) -> float:
        """Calculate confidence score for publisher detection"""
        confidence = 0.5  # Base confidence
        
        # Boost for music industry domains
        if any(domain in url for domain in ['musicrow.com', 'variety.com', 'billboard.com']):
            confidence += 0.2
            
        # Boost for publishing-specific terms
        if 'publishing' in publisher_name.lower():
            confidence += 0.1
        if 'music' in publisher_name.lower():  
            confidence += 0.1
            
        # Boost for deal/signing context
        if any(term in text for term in ['signs', 'deal', 'agreement', 'contract']):
            confidence += 0.1
            
        return min(confidence, 0.95)  # Cap at 0.95
    
    def _detect_publisher_type(self, publisher_name: str, text: str) -> str:
        """Detect publisher type from name and context"""
        name_lower = publisher_name.lower()
        text_lower = text.lower()
        
        if 'publishing' in name_lower or 'publishing' in text_lower:
            return 'publishing'
        elif 'management' in name_lower or 'management' in text_lower:
            return 'management' 
        elif 'records' in name_lower or 'label' in text_lower:
            return 'label'
        else:
            return 'unknown'
    
    def add_known_roster_page(self, url: str, publisher_data: Dict) -> None:
        """Add a known roster page to our tracking system"""
        try:
            domain = urlparse(url).netloc.replace('www.', '')
            
            # Generate URL pattern for future recognition
            url_pattern = self._generate_url_pattern(url)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Check if already exists
                cursor.execute("""
                    SELECT id, times_seen FROM known_roster_pages 
                    WHERE domain = ? AND publisher_name = ?
                """, (domain, publisher_data['name']))
                
                existing = cursor.fetchone()
                
                if existing:
                    # Update existing record
                    cursor.execute("""
                        UPDATE known_roster_pages 
                        SET times_seen = times_seen + 1, 
                            confidence_score = MAX(confidence_score, ?),
                            last_verified = CURRENT_TIMESTAMP
                        WHERE id = ?
                    """, (publisher_data['confidence'], existing[0]))
                    
                    self.logger.info(f"📈 Updated roster page: {publisher_data['name']} at {domain}")
                else:
                    # Add new roster page
                    cursor.execute("""
                        INSERT INTO known_roster_pages 
                        (domain, url_pattern, publisher_name, publisher_type, 
                         confidence_score, metadata)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        domain, url_pattern, publisher_data['name'], 
                        publisher_data['type'], publisher_data['confidence'],
                        f"Discovered from: {url}"
                    ))
                    
                    self.logger.info(f"🆕 Added new roster page: {publisher_data['name']} at {domain}")
                
                conn.commit()
                
        except Exception as e:
            self.logger.error(f"Error adding roster page {url}: {e}")
    
    def _generate_url_pattern(self, url: str) -> str:
        """Generate a pattern to match similar roster URLs"""
        # Extract meaningful parts for pattern matching
        parsed = urlparse(url)
        path = parsed.path.lower()
        
        # Common roster page patterns
        if 'roster' in path:
            return f"{parsed.netloc}/roster/*"
        elif 'artists' in path:
            return f"{parsed.netloc}/artists/*"
        elif 'writers' in path:
            return f"{parsed.netloc}/writers/*"
        elif 'publishing' in path:
            return f"{parsed.netloc}/publishing/*"
        else:
            return f"{parsed.netloc}/*"
    
    def categorize_publication(self, domain: str, title: str, snippet: str) -> Dict:
        """Categorize publication by specialization and authority"""
        combined_text = f"{title} {snippet}".lower()
        
        # Detect music specialization
        specializations = {
            'hip-hop': ['hip-hop', 'rap', 'trap', 'drill'],
            'country': ['country', 'nashville', 'bluegrass'],
            'electronic': ['electronic', 'edm', 'house', 'techno'],
            'rock': ['rock', 'metal', 'punk', 'alternative'],
            'pop': ['pop', 'mainstream', 'chart'],
            'r&b': ['r&b', 'soul', 'funk'],
            'general': []
        }
        
        detected_specialization = 'general'
        for spec, keywords in specializations.items():
            if any(keyword in combined_text for keyword in keywords):
                detected_specialization = spec
                break
        
        # Calculate authority score
        authority_score = self._calculate_authority_score(domain, combined_text)
        
        # Determine category
        if any(term in combined_text for term in ['interview', 'exclusive', 'feature']):
            category = 'interview'
        elif any(term in combined_text for term in ['news', 'announces', 'signs']):
            category = 'news'
        elif any(term in combined_text for term in ['review', 'album', 'single']):
            category = 'review'
        else:
            category = 'article'
        
        return {
            'category': category,
            'specialization': detected_specialization,
            'authority_score': authority_score,
            'verified': authority_score > 0.7
        }
    
    def _calculate_authority_score(self, domain: str, text: str) -> float:
        """Calculate publication authority score"""
        score = 0.5  # Base score
        
        # Major publications
        major_pubs = ['billboard.com', 'variety.com', 'rollingstone.com', 'pitchfork.com']
        if any(major in domain for major in major_pubs):
            score += 0.3
        
        # Industry-specific publications  
        industry_pubs = ['musicrow.com', 'musicweek.com', 'musicbusinessworldwide.com']
        if any(industry in domain for industry in industry_pubs):
            score += 0.2
            
        # Professional indicators
        if any(term in text for term in ['exclusive', 'interview', 'feature']):
            score += 0.1
            
        return min(score, 1.0)
    
    def get_discovery_stats(self) -> Dict:
        """Get comprehensive discovery system stats"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Publication stats
            cursor.execute("SELECT COUNT(*) FROM discovered_publications")
            total_publications = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM discovered_publications WHERE verified = TRUE")
            verified_publications = cursor.fetchone()[0]
            
            # Publisher stats  
            cursor.execute("SELECT COUNT(*) FROM publishers WHERE created_at > ?", 
                         (datetime.now().strftime('%Y-%m-01'),))
            monthly_publishers = cursor.fetchone()[0]
            
            # Roster page stats
            cursor.execute("SELECT COUNT(*) FROM known_roster_pages")
            roster_pages = cursor.fetchone()[0]
            
            return {
                'publications': {
                    'total': total_publications,
                    'verified': verified_publications,
                    'verification_rate': verified_publications / max(total_publications, 1) * 100
                },
                'publishers': {
                    'discovered_this_month': monthly_publishers
                },
                'roster_pages': {
                    'known_pages': roster_pages
                }
            }

def main():
    """Demonstrate enhanced discovery system"""
    db_path = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"
    discovery = EnhancedDiscoverySystem(db_path)
    
    print("🔍 Enhanced Discovery System")
    print("=" * 50)
    
    # Show current stats
    stats = discovery.get_discovery_stats()
    print(f"\n📊 Discovery Statistics:")
    print(f"   📰 Publications: {stats['publications']['total']} total, {stats['publications']['verified']} verified")
    print(f"   🏢 Publishers: {stats['publishers']['discovered_this_month']} discovered this month")  
    print(f"   📋 Roster Pages: {stats['roster_pages']['known_pages']} tracked")

if __name__ == "__main__":
    main() 