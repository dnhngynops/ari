"""
Targeted Real Name Extractor - Extract real names using multiple sources

This follows the exact manual process:
1. Check known mappings first (highest confidence)
2. Check Wikipedia (high confidence - best for established producers)
3. Check Grammy database (high confidence - official industry source)
4. Check Genius pages (medium confidence - good for newer producers)
5. Fallback to original name (low confidence)

Sources prioritized by reliability:
- Wikipedia infobox "Birth name" field (gold standard)
- Grammy Awards database (official industry records)
- Genius artist pages (crowdsourced but often accurate)
- Opening paragraphs and biographical sections
"""

import sqlite3
import re
from typing import Dict, List, Optional
from bs4 import BeautifulSoup
import requests

# Database configuration
DATABASE_PATH = "../data/music_industry_production.db"

class TargetedRealNameExtractor:
    """Extract real names using multiple targeted sources"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.setup_known_names()
        self.setup_extraction_patterns()
        
    def setup_known_names(self):
        """Setup known stage names and real names"""
        
        # Known stage names with real names (verified from Wikipedia)
        self.known_stage_names = {
            'Metro Boomin': 'Leland Tyler Wayne',
            'Charlie Handsome': 'Ryan Vojtesak',  # From Wikipedia
            'MIKE DEAN': 'Mike Dean',  # Sometimes stylized differently
            'twisco': 'Jarrod Morgan',  # From Grammy database
            # Add more as we verify them
        }
        
        # Producers where we've confirmed the name is their real name
        self.verified_real_names = {
            'Joey Moi': 'Joey Moi',
            'Julian Bunetta': 'Julian Bunetta',
            'Dann Huff': 'Dann Huff',
            # Add more as we verify them through Wikipedia
        }
        
    def setup_extraction_patterns(self):
        """Setup extraction patterns for different sources"""
        
        # Wikipedia infobox patterns
        self.wikipedia_infobox_patterns = [
            r'birth_name\s*=\s*([^|\n]+)',
            r'real_name\s*=\s*([^|\n]+)',
            r'given_name\s*=\s*([^|\n]+)',
        ]
        
        # Wikipedia opening paragraph patterns
        self.wikipedia_opening_patterns = [
            # "Leland Tyler Wayne (born...), known professionally as Metro Boomin"
            r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\s*\([^)]*born[^)]*\)[^,]*,?\s*(?:known|better known|professionally known)\s+(?:as|by the stage name)\s+([^,.\n]+)',
            
            # "Leland Tyler Wayne, known as Metro Boomin"
            r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)[^,]*,\s*(?:known|better known)\s+(?:as|by the name)\s+([^,.\n]+)',
            
            # "Ryan Vojtesak, known professionally as Charlie Handsome"
            r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)[^,]*,\s*(?:known|better known|professionally known)\s+(?:as|by the name|under the name)\s+([^,.\n]+)',
            
            # Alternative patterns
            r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\s*\([^)]*\)[^,]*,?\s*is an? [^,]*(?:known|performing|recording)\s+(?:as|under the name)\s+([^,.\n]+)',
        ]
        
        # Grammy database patterns
        self.grammy_patterns = [
            # "Jarrod "Twisco" Morgan"
            r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\s*["""]([^"""]+)["""]',
            
            # "Jarrod Morgan, known as Twisco"
            r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)[^,]*,\s*(?:known|professionally known)\s+(?:as|by)\s+([^,.\n]+)',
            
            # Artist page format variations
            r'(?:Name|Real Name|Birth Name):\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
        ]
        
        # Genius page patterns
        self.genius_patterns = [
            # Bio section patterns
            r'(?:Real name|Birth name|Born as):\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            
            # Opening paragraph patterns
            r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\s*\([^)]*\)[^,]*,?\s*(?:known|better known|professionally known)\s+(?:as|by the stage name)\s+([^,.\n]+)',
            
            # Artist description patterns
            r'(?:whose real name is|born as|birth name)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
        ]
        
    def get_url_for_producer(self, producer_name: str, url_category: str, url_subcategory: str = None) -> Optional[str]:
        """Get specific URL for a producer from collected URLs"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            if url_subcategory:
                cursor.execute("""
                    SELECT url 
                    FROM producer_urls 
                    WHERE producer_name = ? 
                    AND url_category = ?
                    AND url_subcategory = ?
                    AND active = TRUE
                    LIMIT 1
                """, (producer_name, url_category, url_subcategory))
            else:
                cursor.execute("""
                    SELECT url 
                    FROM producer_urls 
                    WHERE producer_name = ? 
                    AND url_category = ?
                    AND active = TRUE
                    LIMIT 1
                """, (producer_name, url_category))
            
            result = cursor.fetchone()
            return result['url'] if result else None
    
    def extract_from_wikipedia_infobox(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract real name from Wikipedia infobox"""
        
        # Find infobox
        infobox = soup.find('table', {'class': 'infobox'})
        if not infobox:
            return None
            
        # Look for birth name rows
        rows = infobox.find_all('tr')
        for row in rows:
            header = row.find('th')
            data = row.find('td')
            
            if header and data:
                header_text = header.get_text().strip().lower()
                
                # Check for birth name indicators
                if any(indicator in header_text for indicator in ['birth', 'real', 'given']):
                    real_name = data.get_text().strip()
                    
                    # Clean up common Wikipedia formatting
                    real_name = re.sub(r'\[.*?\]', '', real_name)  # Remove references
                    real_name = real_name.strip()
                    
                    if real_name and len(real_name) > 3:
                        return real_name
                        
        return None
    
    def extract_from_wikipedia_opening(self, soup: BeautifulSoup, producer_name: str) -> Optional[str]:
        """Extract real name from Wikipedia opening paragraph"""
        
        # Get first paragraph
        paragraphs = soup.find_all('p')
        if not paragraphs:
            return None
            
        first_para = paragraphs[0].get_text()
        
        # Try each pattern
        for pattern in self.wikipedia_opening_patterns:
            match = re.search(pattern, first_para, re.IGNORECASE)
            if match:
                potential_real_name = match.group(1).strip()
                mentioned_stage_name = match.group(2).strip()
                
                # Verify the stage name matches what we're looking for
                if producer_name.lower() in mentioned_stage_name.lower():
                    return potential_real_name
                    
        return None
    
    def extract_real_name_from_wikipedia(self, producer_name: str) -> Optional[Dict]:
        """Extract real name from Wikipedia using targeted approach"""
        
        # Get Wikipedia URL
        wikipedia_url = self.get_url_for_producer(producer_name, 'wikipedia')
        if not wikipedia_url:
            return {
                'real_name': None,
                'method': 'no_wikipedia_url',
                'confidence': 0.0,
                'source': 'wikipedia_not_found'
            }
        
        try:
            # Fetch Wikipedia content
            headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'}
            response = requests.get(wikipedia_url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Try infobox first (most reliable)
            real_name = self.extract_from_wikipedia_infobox(soup)
            if real_name:
                return {
                    'real_name': real_name,
                    'method': 'wikipedia_infobox',
                    'confidence': 0.95,
                    'source': wikipedia_url
                }
            
            # Try opening paragraph
            real_name = self.extract_from_wikipedia_opening(soup, producer_name)
            if real_name:
                return {
                    'real_name': real_name,
                    'method': 'wikipedia_opening',
                    'confidence': 0.90,
                    'source': wikipedia_url
                }
            
            return {
                'real_name': None,
                'method': 'wikipedia_no_match',
                'confidence': 0.0,
                'source': wikipedia_url
            }
            
        except Exception as e:
            return {
                'real_name': None,
                'method': 'wikipedia_error',
                'confidence': 0.0,
                'source': wikipedia_url,
                'error': str(e)
            }
    
    def extract_from_grammy_page(self, soup: BeautifulSoup, producer_name: str) -> Optional[str]:
        """Extract real name from Grammy Awards database page"""
        
        # Get page text
        page_text = soup.get_text()
        
        # Try each Grammy pattern
        for pattern in self.grammy_patterns:
            match = re.search(pattern, page_text, re.IGNORECASE)
            if match:
                potential_real_name = match.group(1).strip()
                
                # Clean up common formatting
                potential_real_name = re.sub(r'\s+', ' ', potential_real_name)
                potential_real_name = potential_real_name.strip()
                
                if potential_real_name and len(potential_real_name) > 3:
                    return potential_real_name
        
        # Also check for title or heading with real name
        title_elements = soup.find_all(['title', 'h1', 'h2', 'h3'])
        for element in title_elements:
            text = element.get_text()
            # Look for "Real Name" pattern in titles
            if '"' in text and producer_name.lower() in text.lower():
                # Extract quoted name
                quote_match = re.search(r'"([^"]+)"', text)
                if quote_match:
                    stage_name = quote_match.group(1)
                    if stage_name.lower() == producer_name.lower():
                        # Extract the name before the quote
                        before_quote = text.split('"')[0].strip()
                        words = before_quote.split()
                        if len(words) >= 2:
                            return ' '.join(words)
        
        return None
    
    def extract_real_name_from_grammy(self, producer_name: str) -> Optional[Dict]:
        """Extract real name from Grammy database using title/snippet we already collected"""
        
        # Look for Grammy URLs with their titles/snippets
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT url, title, snippet
                FROM producer_urls 
                WHERE producer_name = ? 
                AND url LIKE '%grammy.com%'
                AND active = TRUE
                LIMIT 1
            """, (producer_name,))
            
            result = cursor.fetchone()
        
        if not result:
            return {
                'real_name': None,
                'method': 'no_grammy_url',
                'confidence': 0.0,
                'source': 'grammy_not_found'
            }
        
        grammy_url = result['url']
        title = result['title'] or ''
        snippet = result['snippet'] or ''
        
        # Extract real name from title or snippet
        # Format: "Jarrod "Twisco" Morgan | Artist"
        real_name = None
        
        # Try title first (check for both regular and smart quotes)
        if title and ('"' in title or '"' in title or '"' in title) and producer_name.lower() in title.lower():
            real_name = self.extract_name_from_grammy_text(title, producer_name)
        
        # Try snippet if title didn't work
        if not real_name and snippet and ('"' in snippet or '"' in snippet or '"' in snippet) and producer_name.lower() in snippet.lower():
            real_name = self.extract_name_from_grammy_text(snippet, producer_name)
        
        if real_name:
            return {
                'real_name': real_name,
                'method': 'grammy_title_snippet',
                'confidence': 0.90,
                'source': grammy_url
            }
        
        return {
            'real_name': None,
            'method': 'grammy_no_match',
            'confidence': 0.0,
            'source': grammy_url
        }
    
    def extract_name_from_grammy_text(self, text: str, producer_name: str) -> Optional[str]:
        """Extract real name from Grammy title/snippet text"""
        
        # Look for pattern: "Real Name "Stage Name" Surname"
        # Example: Jarrod "Twisco" Morgan | Artist (with smart quotes)
        
        # Check for any type of quotes (regular or smart)
        has_quotes = '"' in text or '"' in text or '"' in text
        if has_quotes and producer_name.lower() in text.lower():
            
            # Try smart quotes first (most common in Grammy titles)
            quote_patterns = [
                r'"([^"]+)"',  # Smart quotes
                r'"([^"]+)"',  # Regular quotes
                r'"([^"]+)"'   # Mixed quotes
            ]
            
            for pattern in quote_patterns:
                quote_match = re.search(pattern, text)
                if quote_match:
                    stage_name = quote_match.group(1).strip()
                    if stage_name.lower() == producer_name.lower():
                        # Find the quote characters used
                        if '"' in text and '"' in text:
                            # Smart quotes
                            parts = text.split('"')
                            if len(parts) >= 2:
                                # Try splitting by closing quote
                                parts = text.split('"')
                        elif '"' in text:
                            # Regular quotes
                            parts = text.split('"')
                        else:
                            continue
                        
                        if len(parts) >= 3:
                            before_quote = parts[0].strip()
                            after_quote = parts[2].split('|')[0].strip()  # Remove "| Artist" part
                            
                            # Combine first name + last name
                            full_name_parts = []
                            if before_quote:
                                full_name_parts.append(before_quote)
                            if after_quote:
                                full_name_parts.append(after_quote)
                            
                            if full_name_parts:
                                full_name = ' '.join(full_name_parts).strip()
                                # Clean up and validate
                                full_name = re.sub(r'\s+', ' ', full_name)
                                
                                # Make sure it looks like a real name (at least 2 words)
                                words = full_name.split()
                                if len(words) >= 2 and all(word.isalpha() for word in words):
                                    return full_name
        
        return None
    
    def extract_from_genius_page(self, soup: BeautifulSoup, producer_name: str) -> Optional[str]:
        """Extract real name from Genius artist page"""
        
        # Get page text
        page_text = soup.get_text()
        
        # Try each Genius pattern
        for pattern in self.genius_patterns:
            match = re.search(pattern, page_text, re.IGNORECASE)
            if match:
                potential_real_name = match.group(1).strip()
                
                # Clean up common formatting
                potential_real_name = re.sub(r'\s+', ' ', potential_real_name)
                potential_real_name = potential_real_name.strip()
                
                if potential_real_name and len(potential_real_name) > 3:
                    return potential_real_name
        
        # Look for bio or description sections
        bio_sections = soup.find_all(['div', 'section', 'p'], class_=re.compile(r'bio|description|about', re.I))
        for section in bio_sections:
            text = section.get_text()
            # Look for real name mentions
            real_name_indicators = ['real name', 'birth name', 'born as', 'whose name']
            for indicator in real_name_indicators:
                if indicator in text.lower():
                    # Extract text around the indicator
                    sentences = text.split('.')
                    for sentence in sentences:
                        if indicator in sentence.lower():
                            # Look for capitalized name pattern
                            name_match = re.search(r'([A-Z][a-z]+\s+[A-Z][a-z]+)', sentence)
                            if name_match:
                                return name_match.group(1).strip()
        
        return None
    
    def extract_real_name_from_genius(self, producer_name: str) -> Optional[Dict]:
        """Extract real name from Genius artist page"""
        
        # Get Genius URL
        genius_url = self.get_url_for_producer(producer_name, 'credit_urls', 'genius')
        if not genius_url:
            return {
                'real_name': None,
                'method': 'no_genius_url',
                'confidence': 0.0,
                'source': 'genius_not_found'
            }
        
        try:
            # Fetch Genius content
            headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'}
            response = requests.get(genius_url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract real name
            real_name = self.extract_from_genius_page(soup, producer_name)
            if real_name:
                return {
                    'real_name': real_name,
                    'method': 'genius_page',
                    'confidence': 0.75,
                    'source': genius_url
                }
            
            return {
                'real_name': None,
                'method': 'genius_no_match',
                'confidence': 0.0,
                'source': genius_url
            }
            
        except Exception as e:
            return {
                'real_name': None,
                'method': 'genius_error',
                'confidence': 0.0,
                'source': genius_url,
                'error': str(e)
            }
    
    def extract_real_name(self, producer_name: str) -> Dict:
        """Extract real name using multiple sources - prioritized by reliability"""
        
        print(f"\n🎯 Extracting real name for: {producer_name}")
        
        # Step 1: Check known stage names first (verified from multiple sources)
        if producer_name in self.known_stage_names:
            real_name = self.known_stage_names[producer_name]
            print(f"   ✅ Found in known stage names: {real_name}")
            return {
                'producer_name': producer_name,
                'real_name': real_name,
                'method': 'known_stage_name',
                'confidence': 1.0,
                'source': 'manual_database'
            }
        
        # Step 2: Check verified real names
        if producer_name in self.verified_real_names:
            real_name = self.verified_real_names[producer_name]
            print(f"   ✅ Found in verified real names: {real_name}")
            return {
                'producer_name': producer_name,
                'real_name': real_name,
                'method': 'verified_real_name',
                'confidence': 1.0,
                'source': 'manual_database'
            }
        
        # Step 3: Check Wikipedia (high confidence for established producers)
        print(f"   🔍 Checking Wikipedia...")
        wikipedia_result = self.extract_real_name_from_wikipedia(producer_name)
        if wikipedia_result['real_name']:
            print(f"   ✅ Found real name on Wikipedia: {wikipedia_result['real_name']}")
            return {
                'producer_name': producer_name,
                'real_name': wikipedia_result['real_name'],
                'method': wikipedia_result['method'],
                'confidence': wikipedia_result['confidence'],
                'source': wikipedia_result['source']
            }
        
        # Step 4: Check Grammy database (high confidence for industry professionals)
        print(f"   🔍 Checking Grammy Awards database...")
        grammy_result = self.extract_real_name_from_grammy(producer_name)
        if grammy_result['real_name']:
            print(f"   ✅ Found real name in Grammy database: {grammy_result['real_name']}")
            return {
                'producer_name': producer_name,
                'real_name': grammy_result['real_name'],
                'method': grammy_result['method'],
                'confidence': grammy_result['confidence'],
                'source': grammy_result['source']
            }
        
        # Step 5: Check Genius page (medium confidence for newer producers)
        print(f"   🔍 Checking Genius page...")
        genius_result = self.extract_real_name_from_genius(producer_name)
        if genius_result['real_name']:
            print(f"   ✅ Found real name on Genius: {genius_result['real_name']}")
            return {
                'producer_name': producer_name,
                'real_name': genius_result['real_name'],
                'method': genius_result['method'],
                'confidence': genius_result['confidence'],
                'source': genius_result['source']
            }
        
        # Step 6: Fallback to original name
        print(f"   ❌ Could not find real name from any source")
        print(f"   📋 Fallback: Using original name as real name")
        return {
            'producer_name': producer_name,
            'real_name': producer_name,
            'method': 'fallback_original',
            'confidence': 0.3,
            'source': 'fallback_assumption'
        }

def test_real_name_extraction():
    """Test the real name extraction on our producers"""
    extractor = TargetedRealNameExtractor()
    
    test_producers = [
        "Joey Moi",        # Real name (verified)
        "Julian Bunetta",  # Real name (verified)
        "Metro Boomin",    # Stage name → Leland Tyler Wayne
        "Charlie Handsome", # Stage name → Ryan Vojtesak
        "Sounwave",        # Stage name (need to check Wikipedia)
        "twisco"           # Stage name → Jarrod Morgan (from Grammy)
    ]
    
    print("🧪 Testing Enhanced Real Name Extraction")
    print("=" * 60)
    
    results = []
    for producer in test_producers:
        result = extractor.extract_real_name(producer)
        results.append(result)
        
        print(f"\n📊 Result: {result['producer_name']}")
        print(f"   Real Name: {result['real_name']}")
        print(f"   Method: {result['method']}")
        print(f"   Confidence: {result['confidence']}")
        print(f"   Source: {result['source']}")
    
    return results

if __name__ == "__main__":
    results = test_real_name_extraction() 