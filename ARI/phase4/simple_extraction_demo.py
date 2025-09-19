"""
Simple Extraction Demo - Step-by-step walkthrough for real name and Instagram extraction

This script demonstrates how the data extraction system works by focusing on
just two data points: real name and Instagram handle/link.

We'll use Joey Moi as our example since he has URLs in the database.
"""

import sqlite3
import json
import re
from typing import Dict, List, Optional
from urllib.parse import urlparse
from bs4 import BeautifulSoup
import requests

# Database configuration
DATABASE_PATH = "../data/music_industry_production.db"

class SimpleExtractionDemo:
    """Simple demo of data extraction for real name and Instagram"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.setup_patterns()
        
    def setup_patterns(self):
        """Setup regex patterns for real name and Instagram extraction"""
        
        # Real name patterns
        self.real_name_patterns = [
            r'(?:real name|born|birth name)\s+(?:is\s+)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+),?\s+(?:better\s+)?known as',
            r'(?:whose\s+real\s+name\s+is|born\s+as)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            r'(?:born|birth name:)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\s+\(born'
        ]
        
        # Instagram patterns
        self.instagram_patterns = [
            r'instagram\.com/([a-zA-Z0-9_.]+)',
            r'@([a-zA-Z0-9_.]+)\s+on\s+Instagram',
            r'Instagram:\s*@?([a-zA-Z0-9_.]+)',
            r'IG:\s*@?([a-zA-Z0-9_.]+)'
        ]
        
        print("✅ Extraction patterns initialized")
        print(f"   • Real name patterns: {len(self.real_name_patterns)}")
        print(f"   • Instagram patterns: {len(self.instagram_patterns)}")
    
    def get_joey_moi_urls(self) -> List[Dict]:
        """Get URLs for Joey Moi from the database"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT url, url_category, title, snippet
                FROM producer_urls
                WHERE producer_name = 'Joey Moi' AND active = TRUE
                ORDER BY url_category
            """, )
            
            urls = [dict(row) for row in cursor.fetchall()]
            
        print(f"\n🎯 Joey Moi URLs in Database:")
        for i, url_data in enumerate(urls, 1):
            print(f"   {i}. {url_data['url_category']}: {url_data['url']}")
            if url_data['title']:
                print(f"      Title: {url_data['title']}")
        
        return urls
    
    def extract_content_with_requests(self, url: str) -> Optional[Dict]:
        """Extract content using requests (simpler than browser)"""
        try:
            print(f"\n🔍 Extracting content from: {url}")
            
            # Use requests for simple content extraction
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            # Parse with BeautifulSoup
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get cleaned text
            cleaned_text = soup.get_text()
            cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()
            
            print(f"   ✅ Content extracted: {len(cleaned_text)} characters")
            
            return {
                'raw_html': response.text,
                'cleaned_text': cleaned_text,
                'page_title': soup.title.string if soup.title else "",
                'url': url
            }
            
        except Exception as e:
            print(f"   ❌ Error extracting content: {e}")
            return None
    
    def extract_real_name(self, content: Dict) -> List[Dict]:
        """Extract real name using pattern matching"""
        print(f"\n🔍 Searching for real name patterns...")
        
        text = content['cleaned_text']
        real_names = []
        
        for i, pattern in enumerate(self.real_name_patterns, 1):
            matches = re.finditer(pattern, text, re.IGNORECASE)
            
            for match in matches:
                real_name = match.group(1).strip()
                
                # Basic validation
                if len(real_name) > 3 and real_name.lower() != 'joey moi':
                    context = text[max(0, match.start()-100):match.end()+100]
                    
                    result = {
                        'data_type': 'real_name',
                        'data_value': real_name,
                        'pattern_used': f"Pattern {i}",
                        'matched_text': match.group(0),
                        'context': context,
                        'confidence': 0.8
                    }
                    
                    real_names.append(result)
                    print(f"   ✅ Found real name: '{real_name}'")
                    print(f"      Pattern: {pattern}")
                    print(f"      Context: ...{context[:100]}...")
        
        return real_names
    
    def extract_instagram(self, content: Dict) -> List[Dict]:
        """Extract Instagram handles using pattern matching"""
        print(f"\n🔍 Searching for Instagram patterns...")
        
        text = content['cleaned_text']
        instagram_handles = []
        
        for i, pattern in enumerate(self.instagram_patterns, 1):
            matches = re.finditer(pattern, text, re.IGNORECASE)
            
            for match in matches:
                handle = match.group(1).strip()
                
                # Basic validation
                if len(handle) > 1 and not handle.startswith('http'):
                    context = text[max(0, match.start()-50):match.end()+50]
                    
                    result = {
                        'data_type': 'instagram_handle',
                        'data_value': handle,
                        'pattern_used': f"Pattern {i}",
                        'matched_text': match.group(0),
                        'context': context,
                        'confidence': 0.9,
                        'instagram_url': f"https://instagram.com/{handle}"
                    }
                    
                    instagram_handles.append(result)
                    print(f"   ✅ Found Instagram handle: '@{handle}'")
                    print(f"      Pattern: {pattern}")
                    print(f"      Full URL: https://instagram.com/{handle}")
                    print(f"      Context: ...{context}...")
        
        return instagram_handles
    
    def demo_single_url(self, url: str):
        """Demonstrate extraction process for a single URL"""
        print(f"\n{'='*60}")
        print(f"🎯 DEMO: Extracting Real Name & Instagram from Single URL")
        print(f"{'='*60}")
        
        print(f"URL: {url}")
        
        # Step 1: Extract content
        content = self.extract_content_with_requests(url)
        if not content:
            print("❌ Failed to extract content")
            return
        
        # Step 2: Extract real name
        real_names = self.extract_real_name(content)
        
        # Step 3: Extract Instagram
        instagram_handles = self.extract_instagram(content)
        
        # Step 4: Show results
        print(f"\n📊 EXTRACTION RESULTS:")
        print(f"   • Real names found: {len(real_names)}")
        print(f"   • Instagram handles found: {len(instagram_handles)}")
        
        if real_names:
            print(f"\n👤 Real Names:")
            for rn in real_names:
                print(f"   • {rn['data_value']} (confidence: {rn['confidence']})")
        
        if instagram_handles:
            print(f"\n📱 Instagram Handles:")
            for ig in instagram_handles:
                print(f"   • @{ig['data_value']} → {ig['instagram_url']}")
        
        return {
            'real_names': real_names,
            'instagram_handles': instagram_handles,
            'url': url
        }
    
    def demo_all_joey_moi_urls(self):
        """Demonstrate extraction across all Joey Moi URLs"""
        print(f"\n{'='*60}")
        print(f"🎯 DEMO: Extracting Real Name & Instagram from ALL Joey Moi URLs")
        print(f"{'='*60}")
        
        urls = self.get_joey_moi_urls()
        
        all_results = {
            'real_names': [],
            'instagram_handles': [],
            'processed_urls': 0,
            'failed_urls': 0
        }
        
        for url_data in urls:
            try:
                url = url_data['url']
                print(f"\n🔍 Processing: {url_data['url_category']} URL")
                
                # Extract content
                content = self.extract_content_with_requests(url)
                if not content:
                    all_results['failed_urls'] += 1
                    continue
                
                # Extract data
                real_names = self.extract_real_name(content)
                instagram_handles = self.extract_instagram(content)
                
                # Add to results
                all_results['real_names'].extend(real_names)
                all_results['instagram_handles'].extend(instagram_handles)
                all_results['processed_urls'] += 1
                
            except Exception as e:
                print(f"   ❌ Error processing {url}: {e}")
                all_results['failed_urls'] += 1
        
        # Show final results
        print(f"\n{'='*60}")
        print(f"📊 FINAL RESULTS FOR JOEY MOI")
        print(f"{'='*60}")
        
        print(f"📈 Processing Summary:")
        print(f"   • URLs processed: {all_results['processed_urls']}")
        print(f"   • URLs failed: {all_results['failed_urls']}")
        print(f"   • Real names found: {len(all_results['real_names'])}")
        print(f"   • Instagram handles found: {len(all_results['instagram_handles'])}")
        
        if all_results['real_names']:
            print(f"\n👤 All Real Names Found:")
            for rn in all_results['real_names']:
                print(f"   • {rn['data_value']} (Pattern: {rn['pattern_used']})")
        
        if all_results['instagram_handles']:
            print(f"\n📱 All Instagram Handles Found:")
            for ig in all_results['instagram_handles']:
                print(f"   • @{ig['data_value']} → {ig['instagram_url']}")
        
        return all_results

def main():
    """Main demo function"""
    demo = SimpleExtractionDemo()
    
    # Show available URLs
    urls = demo.get_joey_moi_urls()
    
    if not urls:
        print("❌ No URLs found for Joey Moi")
        return
    
    print(f"\n🎯 Choose demo mode:")
    print(f"   1. Process single URL (fastest)")
    print(f"   2. Process all URLs (comprehensive)")
    
    # For this demo, let's process all URLs to show the full capability
    print(f"\n🚀 Running comprehensive demo...")
    results = demo.demo_all_joey_moi_urls()
    
    print(f"\n✅ Demo completed!")

if __name__ == "__main__":
    main() 