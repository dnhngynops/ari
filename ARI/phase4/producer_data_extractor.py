"""
Producer Data Extractor - Comprehensive data extraction from collected URLs

This system extracts specific data points from URLs collected by the URL collector,
using both structured DOM extraction and text-based pattern matching.

Architecture:
1. Raw Content Collection - Store all page content for ML training
2. Structured Extraction - Extract specific data points immediately  
3. Text Pattern Mining - Find mentions in articles/interviews
4. ML Feature Preparation - Prepare data for future ML training

Data Points Extracted:
- Publisher information (structured + text patterns)
- Real names (Wikipedia, interviews)
- Social media handles and follower counts
- Manager/management company information
- Record label affiliations
- Collaborator networks
- Biographical information
"""

import sqlite3
import json
import logging
import time
import re
from datetime import datetime
from typing import Dict, List, Optional, Set, Tuple
import sys
import os
from urllib.parse import urlparse
from bs4 import BeautifulSoup
import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from enhanced_browser_with_profile import EnhancedBrowserWithProfile

# Database configuration
DATABASE_PATH = "../data/music_industry_production.db"

class ProducerDataExtractor:
    """Extract comprehensive producer data from collected URLs"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.setup_logging()
        self.setup_database()
        self.setup_extraction_patterns()
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/producer_data_extraction.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def setup_database(self):
        """Setup database tables for data extraction"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Raw content storage (for ML training)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS producer_raw_content (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_name TEXT NOT NULL,
                    url TEXT NOT NULL,
                    source_type TEXT NOT NULL,
                    raw_html TEXT,
                    cleaned_text TEXT,
                    page_title TEXT,
                    page_meta TEXT, -- JSON metadata
                    extracted_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    processing_status TEXT DEFAULT 'pending',
                    content_hash TEXT, -- To avoid duplicates
                    UNIQUE(url, content_hash)
                )
            """)
            
            # Structured data storage (immediate results)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS producer_structured_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_name TEXT NOT NULL,
                    data_type TEXT NOT NULL,
                    data_value TEXT NOT NULL,
                    confidence_score REAL DEFAULT 0.0,
                    source_url TEXT,
                    source_type TEXT,
                    extraction_method TEXT,
                    extraction_context TEXT, -- JSON with additional context
                    verified BOOLEAN DEFAULT FALSE,
                    extracted_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(producer_name, data_type, data_value, source_url)
                )
            """)
            
            # ML training examples (future use)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS producer_training_examples (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_name TEXT NOT NULL,
                    raw_text TEXT NOT NULL,
                    target_labels TEXT, -- JSON: {"publisher": "Universal", "manager": "XYZ"}
                    feature_vector TEXT, -- JSON: ML features
                    source_urls TEXT, -- JSON: array of source URLs
                    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Extraction session tracking
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS extraction_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producer_name TEXT NOT NULL,
                    urls_processed INTEGER DEFAULT 0,
                    data_points_extracted INTEGER DEFAULT 0,
                    session_duration_seconds REAL DEFAULT 0.0,
                    extraction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    session_metadata TEXT -- JSON
                )
            """)
            
            # Create indexes for performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_raw_content_name ON producer_raw_content(producer_name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_structured_data_name ON producer_structured_data(producer_name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_producer_structured_data_type ON producer_structured_data(data_type)")
            
            conn.commit()
            self.logger.info("✅ Database schema created/updated for data extraction")
    
    def setup_extraction_patterns(self):
        """Setup text patterns for extracting data from articles"""
        
        # Publisher patterns
        self.publisher_patterns = [
            r'(?:published by|publishing deal with|signed to|publisher)\s+([A-Z][A-Za-z\s&]+(?:Publishing|Music|Entertainment))',
            r'([A-Z][A-Za-z\s&]+(?:Publishing|Music))\s+(?:publishes|signed|represents)',
            r'publishing deal with\s+([A-Z][A-Za-z\s&]+)',
            r'signed to\s+([A-Z][A-Za-z\s&]+(?:Publishing|Music))',
            r'([A-Z][A-Za-z\s&]+(?:Publishing|Music))\s+songwriter',
        ]
        
        # Manager patterns
        self.manager_patterns = [
            r'(?:managed by|manager|management)\s+([A-Z][A-Za-z\s&]+(?:Management|Entertainment))',
            r'([A-Z][A-Za-z\s&]+(?:Management|Entertainment))\s+(?:manages|represents)',
            r'management company\s+([A-Z][A-Za-z\s&]+)',
            r'manager\s+([A-Z][A-Za-z\s&]+)',
        ]
        
        # Real name patterns
        self.real_name_patterns = [
            r'(?:real name|born|birth name)\s+(?:is\s+)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+),?\s+(?:better\s+)?known as',
            r'(?:whose\s+real\s+name\s+is|born\s+as)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
        ]
        
        # Label patterns
        self.label_patterns = [
            r'(?:record label|signed to|label)\s+([A-Z][A-Za-z\s&]+(?:Records|Music|Entertainment))',
            r'([A-Z][A-Za-z\s&]+(?:Records|Music))\s+(?:artist|signed|recording)',
            r'recording contract with\s+([A-Z][A-Za-z\s&]+)',
        ]
        
        # Social media patterns
        self.social_patterns = {
            'instagram': r'instagram\.com/([a-zA-Z0-9_.]+)',
            'twitter': r'twitter\.com/([a-zA-Z0-9_]+)',
            'youtube': r'youtube\.com/(?:c/|channel/|user/)?([a-zA-Z0-9_-]+)',
        }
        
        self.logger.info("✅ Text extraction patterns initialized")
    
    def get_urls_to_process(self, producer_name: str) -> List[Dict]:
        """Get URLs collected for a producer that need data extraction"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get URLs that haven't been processed for raw content
            cursor.execute("""
                SELECT pu.url, pu.url_category, pu.title, pu.snippet
                FROM producer_urls pu
                LEFT JOIN producer_raw_content prc ON pu.url = prc.url
                WHERE pu.producer_name = ? 
                AND prc.url IS NULL
                AND pu.active = TRUE
                ORDER BY pu.url_category, pu.capture_date
            """, (producer_name,))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def extract_raw_content(self, url: str, source_type: str) -> Optional[Dict]:
        """Extract raw HTML and cleaned text from a URL"""
        try:
            # Initialize browser
            with EnhancedBrowserWithProfile() as browser:
                browser.driver.get(url)
                time.sleep(2)  # Let page load
                
                # Get raw HTML
                raw_html = browser.driver.page_source
                
                # Get page title
                try:
                    page_title = browser.driver.title
                except:
                    page_title = ""
                
                # Get meta description
                try:
                    meta_desc = browser.driver.find_element(By.CSS_SELECTOR, "meta[name='description']").get_attribute("content")
                except:
                    meta_desc = ""
                
                # Parse with BeautifulSoup for cleaned text
                soup = BeautifulSoup(raw_html, 'html.parser')
                
                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()
                
                # Get cleaned text
                cleaned_text = soup.get_text()
                
                # Clean up whitespace
                cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()
                
                return {
                    'raw_html': raw_html,
                    'cleaned_text': cleaned_text,
                    'page_title': page_title,
                    'meta_description': meta_desc,
                    'page_meta': json.dumps({
                        'title': page_title,
                        'meta_description': meta_desc,
                        'url': url,
                        'source_type': source_type
                    })
                }
                
        except Exception as e:
            self.logger.error(f"Error extracting raw content from {url}: {e}")
            return None
    
    def extract_structured_data_spotify(self, url: str, content: Dict) -> List[Dict]:
        """Extract structured data from Spotify songwriter pages"""
        data_points = []
        
        try:
            # Parse HTML for publisher information
            soup = BeautifulSoup(content['raw_html'], 'html.parser')
            
            # Look for publisher info in the specific location shown in screenshot
            publisher_elements = soup.find_all(text=re.compile(r'This page is managed by'))
            
            for element in publisher_elements:
                # Extract publisher names from the text
                publisher_text = element.strip()
                # Pattern: "This page is managed by X, Y, and Z."
                publishers = re.findall(r'This page is managed by ([^.]+)', publisher_text)
                
                if publishers:
                    publisher_list = publishers[0].split(', and ')
                    publisher_list = [p.strip() for sublist in publisher_list for p in sublist.split(', ')]
                    
                    for publisher in publisher_list:
                        if publisher and len(publisher) > 3:
                            data_points.append({
                                'data_type': 'publisher',
                                'data_value': publisher,
                                'confidence_score': 0.95,  # High confidence for Spotify
                                'extraction_method': 'dom_structured',
                                'extraction_context': json.dumps({
                                    'source_element': 'spotify_managed_by',
                                    'full_text': publisher_text
                                })
                            })
            
            # Extract collaborators from the page
            collaborator_elements = soup.find_all(text=re.compile(r'Top artist collaborators'))
            # Implementation would continue here...
            
        except Exception as e:
            self.logger.error(f"Error extracting structured data from Spotify: {e}")
        
        return data_points
    
    def extract_structured_data_wikipedia(self, url: str, content: Dict) -> List[Dict]:
        """Extract structured data from Wikipedia pages"""
        data_points = []
        
        try:
            soup = BeautifulSoup(content['raw_html'], 'html.parser')
            
            # Look for infobox
            infobox = soup.find('table', {'class': 'infobox'})
            if infobox:
                rows = infobox.find_all('tr')
                for row in rows:
                    header = row.find('th')
                    data = row.find('td')
                    
                    if header and data:
                        header_text = header.get_text().strip().lower()
                        data_text = data.get_text().strip()
                        
                        # Birth name
                        if 'birth' in header_text and 'name' in header_text:
                            data_points.append({
                                'data_type': 'real_name',
                                'data_value': data_text,
                                'confidence_score': 0.9,
                                'extraction_method': 'dom_structured',
                                'extraction_context': json.dumps({
                                    'source_element': 'wikipedia_infobox',
                                    'field_name': header_text
                                })
                            })
                        
                        # Labels
                        elif 'label' in header_text:
                            labels = data_text.split(',')
                            for label in labels:
                                label = label.strip()
                                if label:
                                    data_points.append({
                                        'data_type': 'record_label',
                                        'data_value': label,
                                        'confidence_score': 0.85,
                                        'extraction_method': 'dom_structured',
                                        'extraction_context': json.dumps({
                                            'source_element': 'wikipedia_infobox',
                                            'field_name': header_text
                                        })
                                    })
            
        except Exception as e:
            self.logger.error(f"Error extracting structured data from Wikipedia: {e}")
        
        return data_points
    
    def extract_text_patterns(self, producer_name: str, content: Dict) -> List[Dict]:
        """Extract data using text pattern matching"""
        data_points = []
        text = content['cleaned_text']
        
        # Publisher patterns
        for pattern in self.publisher_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                publisher = match.group(1).strip()
                if len(publisher) > 3:
                    data_points.append({
                        'data_type': 'publisher',
                        'data_value': publisher,
                        'confidence_score': 0.7,
                        'extraction_method': 'text_pattern',
                        'extraction_context': json.dumps({
                            'pattern': pattern,
                            'matched_text': match.group(0),
                            'context': text[max(0, match.start()-50):match.end()+50]
                        })
                    })
        
        # Manager patterns
        for pattern in self.manager_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                manager = match.group(1).strip()
                if len(manager) > 3:
                    data_points.append({
                        'data_type': 'manager',
                        'data_value': manager,
                        'confidence_score': 0.7,
                        'extraction_method': 'text_pattern',
                        'extraction_context': json.dumps({
                            'pattern': pattern,
                            'matched_text': match.group(0),
                            'context': text[max(0, match.start()-50):match.end()+50]
                        })
                    })
        
        # Real name patterns
        for pattern in self.real_name_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                real_name = match.group(1).strip()
                if len(real_name) > 3 and real_name.lower() != producer_name.lower():
                    data_points.append({
                        'data_type': 'real_name',
                        'data_value': real_name,
                        'confidence_score': 0.8,
                        'extraction_method': 'text_pattern',
                        'extraction_context': json.dumps({
                            'pattern': pattern,
                            'matched_text': match.group(0),
                            'context': text[max(0, match.start()-50):match.end()+50]
                        })
                    })
        
        # Social media patterns
        for platform, pattern in self.social_patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                username = match.group(1).strip()
                if len(username) > 1:
                    data_points.append({
                        'data_type': f'social_media_{platform}',
                        'data_value': username,
                        'confidence_score': 0.9,
                        'extraction_method': 'text_pattern',
                        'extraction_context': json.dumps({
                            'pattern': pattern,
                            'matched_text': match.group(0),
                            'full_url': match.group(0)
                        })
                    })
        
        return data_points
    
    def store_raw_content(self, producer_name: str, url: str, source_type: str, content: Dict):
        """Store raw content in database"""
        try:
            # Create content hash to avoid duplicates
            content_hash = hash(content['cleaned_text'])
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT OR IGNORE INTO producer_raw_content
                    (producer_name, url, source_type, raw_html, cleaned_text, 
                     page_title, page_meta, content_hash, processing_status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    producer_name,
                    url,
                    source_type,
                    content['raw_html'],
                    content['cleaned_text'],
                    content['page_title'],
                    content['page_meta'],
                    str(content_hash),
                    'processed'
                ))
                
                conn.commit()
                
        except Exception as e:
            self.logger.error(f"Error storing raw content: {e}")
    
    def store_structured_data(self, producer_name: str, url: str, source_type: str, data_points: List[Dict]):
        """Store extracted structured data points"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                for data_point in data_points:
                    cursor.execute("""
                        INSERT OR IGNORE INTO producer_structured_data
                        (producer_name, data_type, data_value, confidence_score, 
                         source_url, source_type, extraction_method, extraction_context)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        producer_name,
                        data_point['data_type'],
                        data_point['data_value'],
                        data_point['confidence_score'],
                        url,
                        source_type,
                        data_point['extraction_method'],
                        data_point['extraction_context']
                    ))
                
                conn.commit()
                self.logger.info(f"Stored {len(data_points)} data points for {producer_name}")
                
        except Exception as e:
            self.logger.error(f"Error storing structured data: {e}")
    
    def process_producer_urls(self, producer_name: str) -> Dict:
        """Process all URLs for a producer and extract data"""
        session_start = time.time()
        
        self.logger.info(f"🎯 Starting data extraction for: {producer_name}")
        
        # Get URLs to process
        urls_to_process = self.get_urls_to_process(producer_name)
        
        if not urls_to_process:
            self.logger.info(f"No URLs to process for {producer_name}")
            return {"status": "no_urls", "producer_name": producer_name}
        
        session_data = {
            'producer_name': producer_name,
            'urls_processed': 0,
            'data_points_extracted': 0,
            'errors': [],
            'session_duration': 0
        }
        
        for url_data in urls_to_process:
            try:
                url = url_data['url']
                source_type = url_data['url_category']
                
                self.logger.info(f"Processing: {url}")
                
                # Extract raw content
                content = self.extract_raw_content(url, source_type)
                if not content:
                    session_data['errors'].append(f"Failed to extract content: {url}")
                    continue
                
                # Store raw content
                self.store_raw_content(producer_name, url, source_type, content)
                
                # Extract structured data based on source type
                data_points = []
                
                if source_type == 'spotify_songwriter':
                    data_points.extend(self.extract_structured_data_spotify(url, content))
                elif source_type == 'wikipedia':
                    data_points.extend(self.extract_structured_data_wikipedia(url, content))
                
                # Always run text pattern extraction
                data_points.extend(self.extract_text_patterns(producer_name, content))
                
                # Store structured data
                if data_points:
                    self.store_structured_data(producer_name, url, source_type, data_points)
                    session_data['data_points_extracted'] += len(data_points)
                
                session_data['urls_processed'] += 1
                
                # Brief pause between URLs
                time.sleep(1)
                
            except Exception as e:
                error_msg = f"Error processing {url}: {e}"
                self.logger.error(error_msg)
                session_data['errors'].append(error_msg)
        
        session_data['session_duration'] = time.time() - session_start
        
        # Store session summary
        self.store_extraction_session(session_data)
        
        self.logger.info(f"✅ Completed {producer_name}: {session_data['urls_processed']} URLs, {session_data['data_points_extracted']} data points")
        
        return session_data
    
    def store_extraction_session(self, session_data: Dict):
        """Store extraction session summary"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT INTO extraction_sessions
                    (producer_name, urls_processed, data_points_extracted, 
                     session_duration_seconds, session_metadata)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    session_data['producer_name'],
                    session_data['urls_processed'],
                    session_data['data_points_extracted'],
                    session_data['session_duration'],
                    json.dumps({
                        'errors': session_data['errors'],
                        'error_count': len(session_data['errors'])
                    })
                ))
                
                conn.commit()
                
        except Exception as e:
            self.logger.error(f"Error storing extraction session: {e}")
    
    def get_producer_extracted_data(self, producer_name: str) -> Dict:
        """Get all extracted data for a producer"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get structured data
            cursor.execute("""
                SELECT data_type, data_value, confidence_score, source_url, 
                       extraction_method, extracted_date
                FROM producer_structured_data
                WHERE producer_name = ?
                ORDER BY data_type, confidence_score DESC
            """, (producer_name,))
            
            structured_data = {}
            for row in cursor.fetchall():
                data_type = row['data_type']
                if data_type not in structured_data:
                    structured_data[data_type] = []
                structured_data[data_type].append(dict(row))
            
            return {
                'producer_name': producer_name,
                'structured_data': structured_data,
                'data_types_found': list(structured_data.keys()),
                'total_data_points': sum(len(points) for points in structured_data.values())
            }
    
    def display_extraction_results(self, producer_name: str):
        """Display formatted extraction results"""
        results = self.get_producer_extracted_data(producer_name)
        
        print(f"\n🎯 Extraction Results for: {producer_name}")
        print(f"📊 Total Data Points: {results['total_data_points']}")
        print(f"🏷️  Data Types Found: {len(results['data_types_found'])}")
        
        for data_type, points in results['structured_data'].items():
            print(f"\n📋 {data_type.upper()}:")
            for point in points[:3]:  # Show top 3 results
                print(f"   • {point['data_value']} (confidence: {point['confidence_score']:.2f})")
                print(f"     Source: {point['source_url']}")
                print(f"     Method: {point['extraction_method']}")

# Example usage
if __name__ == "__main__":
    extractor = ProducerDataExtractor()
    
    # Process a specific producer
    producer_name = "Joey Moi"
    results = extractor.process_producer_urls(producer_name)
    
    print(f"\nProcessing results: {results}")
    
    # Display extracted data
    extractor.display_extraction_results(producer_name) 