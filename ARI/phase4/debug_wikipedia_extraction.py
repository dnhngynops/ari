#!/usr/bin/env python3

import requests
from bs4 import BeautifulSoup
import re
import logging
import sys
import os

# Setup paths
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from fast_producer_extractor import FastProducerExtractor

def get_wikipedia_text(url):
    """Get clean text from Wikipedia page"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Focus on the main article content
            main_content = soup.find('div', {'class': 'mw-parser-output'})
            if not main_content:
                main_content = soup.find('div', {'id': 'mw-content-text'})
            if not main_content:
                return None
            
            # Get infobox data (contains birth name, etc.)
            infobox_text = ""
            infobox = main_content.find('table', class_=lambda x: x and 'infobox' in x)
            if infobox:
                infobox_text = infobox.get_text()
                infobox_text = ' '.join(infobox_text.split())  # Clean whitespace
            
            # Get first few paragraphs of main article
            paragraphs = []
            for p in main_content.find_all('p'):
                if p.get_text().strip():  # Skip empty paragraphs
                    paragraphs.append(p.get_text())
                if len(paragraphs) >= 3:  # First 3 substantial paragraphs
                    break
            
            main_text = ' '.join(paragraphs)
            main_text = ' '.join(main_text.split())  # Clean whitespace
            
            # Combine infobox and main text
            combined_text = f"{infobox_text} {main_text}"
            
            return combined_text
        return None
    except Exception as e:
        print(f"Error fetching Wikipedia content: {e}")
        return None

def test_wikipedia_patterns():
    """Test Wikipedia pattern matching"""
    
    # Setup logging to see debug output
    logging.basicConfig(level=logging.DEBUG)
    
    producer_name = "Charlie Handsome"
    wikipedia_url = "https://en.wikipedia.org/wiki/Charlie_Handsome"
    
    print(f"🔍 TESTING WIKIPEDIA EXTRACTION FOR: {producer_name}")
    print("=" * 60)
    
    # Fetch actual Wikipedia content
    print("📥 Fetching Wikipedia content...")
    wikipedia_text = get_wikipedia_text(wikipedia_url)
    
    if not wikipedia_text:
        print("❌ Failed to fetch Wikipedia content")
        return
    
    print(f"✅ Fetched {len(wikipedia_text)} characters")
    print(f"📄 First 500 characters:")
    print(wikipedia_text[:500])
    print("\n" + "=" * 60)
    
    # Test with our extractor
    extractor = FastProducerExtractor()
    
    # Create mock URL data
    url_data = {
        'url': wikipedia_url,
        'url_category': 'wikipedia',
        'title': 'Charlie Handsome',
        'snippet': wikipedia_text[:200] if wikipedia_text else ''
    }
    
    print("🧪 TESTING PATTERNS...")
    
    # Test individual patterns
    wiki_patterns = [
        # Pattern 1: "Ryan Vojtesak, better known by his stage name Charlie Handsome"  
        rf'([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+).*?better known (?:by his stage name )?(?:as )?{re.escape(producer_name)}',
        
        # Pattern 2: "Charlie Handsome (born/birth name: Ryan Vojtesak)"
        rf'{re.escape(producer_name)}.*?(?:born|birth name)[\s:]+([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
        
        # Pattern 3: "Ryan Vojtesak ... known professionally as Charlie Handsome"  
        rf'([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+).*?known (?:professionally )?as {re.escape(producer_name)}',
        
        # Pattern 4: "Ryan Vojtesak (born ...) ... stage name Charlie Handsome"
        rf'([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)\s*\([^)]*born[^)]*\).*?stage name.*?{re.escape(producer_name)}',
        
        # Pattern 5: Name (born date) at start of article
        rf'([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)\s*\([^)]*born.*?\)',
        
        # Pattern 6: For title/snippet matching - look for birth name in metadata
        rf'Birth name[\s:]+([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
    ]
    
    for i, pattern in enumerate(wiki_patterns, 1):
        try:
            matches = re.findall(pattern, wikipedia_text, re.IGNORECASE | re.DOTALL)
            print(f"🔍 Pattern {i}: {matches}")
            if matches:
                print(f"   ✅ Found: {matches[0]}")
            else:
                print(f"   ❌ No matches")
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    # Test the actual extractor method
    print("\n" + "=" * 60)
    print("🎯 TESTING EXTRACTOR METHOD...")
    
    # Mock the _get_page_text to return our fetched content
    original_get_page_text = extractor._get_page_text
    extractor._get_page_text = lambda url: wikipedia_text
    
    result = extractor._extract_real_name(producer_name, url_data)
    
    # Restore original method
    extractor._get_page_text = original_get_page_text
    
    if result:
        print(f"✅ EXTRACTION SUCCESSFUL!")
        print(f"   👤 Real Name: {result['value']}")
        print(f"   📊 Confidence: {result['confidence']:.2f}")
        print(f"   🔗 Source: {result['source']}")
    else:
        print(f"❌ EXTRACTION FAILED")
        print("   Falling back to title + snippet test...")
        
        # Test with just title + snippet (current behavior)
        url_data_limited = url_data.copy()
        url_data_limited['snippet'] = wikipedia_text[:200] if wikipedia_text else ''
        
        result_limited = extractor._extract_real_name(producer_name, url_data_limited)
        if result_limited:
            print(f"✅ Limited extraction successful: {result_limited['value']}")
        else:
            print(f"❌ Even limited extraction failed")

if __name__ == "__main__":
    test_wikipedia_patterns() 