import re
import logging
from urllib.parse import urlparse
from collections import defaultdict
import sys
import os

# Add project paths
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
phase4_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)
sys.path.insert(0, phase4_dir)

from bs4 import BeautifulSoup
from enhanced_browser_with_profile import EnhancedBrowserWithProfile
from publisher_data import PublisherData

class FastProducerExtractor:
    """Fast, deterministic extraction of comprehensive producer identity data"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.publisher_data = PublisherData()
        
        # Real name extraction patterns
        self.real_name_patterns = [
            # Wikipedia patterns
            r'(?:born|birth name|real name)[\s:]+([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
            r'([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)[\s,]+(?:born|b\.|birth)',
            r'is the (?:stage|professional) name (?:of|for) ([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
            
            # Genius patterns  
            r'Real Name[:\s]+([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
            r'Birth Name[:\s]+([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
            
            # General bio patterns
            r'(?:whose|his) real name is ([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
            r'born as ([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
        ]
        
        # Stage name/alias patterns
        self.stage_name_patterns = [
            r'known professionally as ([A-Z][a-zA-Z0-9\s]+)',
            r'better known (?:by his stage name )?(?:as )?([A-Z][a-zA-Z0-9\s]+)',
            r'stage name ([A-Z][a-zA-Z0-9\s]+)',
            r'performs under the name ([A-Z][a-zA-Z0-9\s]+)',
            r'recording under the name ([A-Z][a-zA-Z0-9\s]+)',
            r'professionally known as ([A-Z][a-zA-Z0-9\s]+)',
        ]
        
        # Also known as patterns
        self.aka_patterns = [
            r'also known as ([A-Z][a-zA-Z0-9\s,]+)',
            r'a\.?k\.?a\.?\s+([A-Z][a-zA-Z0-9\s,]+)',
            r'formerly known as ([A-Z][a-zA-Z0-9\s]+)',
            r'sometimes called ([A-Z][a-zA-Z0-9\s]+)',
            r'goes by ([A-Z][a-zA-Z0-9\s]+)',
            r'nicknamed ([A-Z][a-zA-Z0-9\s]+)',
        ]
        
        # Group membership patterns
        self.group_patterns = [
            r'member of ([A-Z][a-zA-Z0-9\s]+)',
            r'part of (?:the )?(?:production team |duo |group )?([A-Z][a-zA-Z0-9\s]+)',
            r'one half of ([A-Z][a-zA-Z0-9\s]+)',
            r'alongside ([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+) (?:in|as) ([A-Z][a-zA-Z0-9\s]+)',
            r'([A-Z][a-zA-Z0-9\s]+) (?:consists of|comprises) ([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+) and',
        ]
        
        # Legal/birth name patterns  
        self.legal_name_patterns = [
            r'legal name ([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
            r'full name ([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
            r'christened ([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
        ]

        # Publisher extraction patterns (inherited from publisher_finder)
        self.publisher_patterns = [
            r'published by ([A-Z][a-z]+(?: [A-Z][a-z]+)*)',
            r'signed to ([A-Z][a-z]+(?: [A-Z][a-z]+)*)',
            r'under ([A-Z][a-z]+(?: [A-Z][a-z]+)*) (?:Publishing|Music)',
            r'(?:Publishing|Music)[:\s]+([A-Z][a-z]+(?: [A-Z][a-z]+)*)',
        ]

    def extract_from_urls(self, producer_name, urls_data):
        """
        Extract comprehensive identity profile from collected URLs
        
        Args:
            producer_name: Name of the producer
            urls_data: List of URL dictionaries with url, title, snippet, url_category
            
        Returns:
            dict: Complete identity profile with all discovered names and publisher
        """
        results = {
            'real_name': None,
            'stage_names': [],
            'also_known_as': [],
            'nicknames': [],
            'group_memberships': [],
            'legal_name': None,
            'publisher': None
        }
        
        # Prioritize URL types by reliability for different data points
        url_priority = {
            'real_name': ['wikipedia', 'roster_pages', 'credit_source', 'publication'],
            'stage_names': ['wikipedia', 'publication', 'roster_pages', 'credit_source'],
            'publisher': ['roster_pages', 'publication', 'wikipedia']
        }
        
        # Process each URL to extract all available identity information
        for url_data in urls_data:
            # Extract real name (if not already found)
            if not results['real_name']:
                real_name_result = self._extract_real_name(producer_name, url_data)
                if real_name_result:
                    results['real_name'] = real_name_result
            
            # Extract publisher (if not already found or found with lower confidence)
            publisher_result = self._extract_publisher(producer_name, url_data)
            if publisher_result:
                if not results['publisher'] or publisher_result['confidence'] > results['publisher']['confidence']:
                    results['publisher'] = publisher_result
            
            # Extract all name variants (accumulate these)
            stage_names = self._extract_stage_names(producer_name, url_data)
            results['stage_names'].extend(stage_names)
            
            aka_names = self._extract_aka_names(producer_name, url_data)
            results['also_known_as'].extend(aka_names)
            
            nicknames = self._extract_nicknames(producer_name, url_data)
            results['nicknames'].extend(nicknames)
            
            groups = self._extract_group_memberships(producer_name, url_data)
            results['group_memberships'].extend(groups)
            
            # Extract legal name (if not already found)
            if not results['legal_name']:
                legal_name_result = self._extract_legal_name(producer_name, url_data)
                if legal_name_result:
                    results['legal_name'] = legal_name_result
        
        # Deduplicate and clean up lists
        results['stage_names'] = self._deduplicate_names(results['stage_names'])
        results['also_known_as'] = self._deduplicate_names(results['also_known_as'])
        results['nicknames'] = self._deduplicate_names(results['nicknames'])
        results['group_memberships'] = self._deduplicate_names(results['group_memberships'])
        
        return results

    def _extract_real_name(self, producer_name, url_data):
        """Extract real name from a specific URL"""
        url = url_data['url']
        title = url_data.get('title', '')
        snippet = url_data.get('snippet', '')
        url_category = url_data.get('url_category', '')
        
        # Try to get page content for detailed analysis
        full_text = self._get_page_text(url)
        if not full_text:
            full_text = f"{title} {snippet}"
        
        # Wikipedia-specific extraction (HIGHEST PRIORITY)
        if url_category == 'wikipedia':
            real_name = self._extract_from_wikipedia(producer_name, full_text)
            if real_name:
                return {
                    'value': real_name,
                    'source': f'wikipedia:{url}',
                    'confidence': 0.95,
                    'url': url
                }
        
        # Genius-specific extraction  
        elif url_category == 'genius' or 'genius.com' in url.lower():
            real_name = self._extract_from_genius(producer_name, full_text)
            if real_name:
                return {
                    'value': real_name,
                    'source': f'genius:{url}',
                    'confidence': 0.9,
                    'url': url
                }
        
        # General pattern matching
        for pattern in self.real_name_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            for match in matches:
                if self._validate_real_name(producer_name, match):
                    confidence = 0.7 if url_category in ['publication', 'roster_pages'] else 0.6
                    return {
                        'value': match,
                        'source': f'{url_category}:{url}',
                        'confidence': confidence,
                        'url': url
                    }
        
        # Fallback: Check if producer_name is already likely a real name
        if self._is_likely_real_name(producer_name):
            return {
                'value': producer_name,
                'source': 'producer_name_analysis',
                'confidence': 0.6,  # Lower confidence since we didn't find explicit confirmation
                'url': url
            }
        
        return None

    def _extract_publisher(self, producer_name, url_data):
        """Extract publisher from a specific URL"""
        url = url_data['url']
        title = url_data.get('title', '')
        snippet = url_data.get('snippet', '')
        url_category = url_data.get('url_category', '')
        
        # Get page content
        full_text = self._get_page_text(url)
        if not full_text:
            full_text = f"{title} {snippet}"
        
        # Use existing publisher extraction logic
        publisher = self._find_publisher_in_text(full_text, url)
        
        if publisher:
            confidence = self._calculate_publisher_confidence(url_category, url)
            return {
                'value': publisher,
                'source': f'{url_category}:{url}',
                'confidence': confidence,
                'url': url
            }
        
        return None

    def _is_likely_real_name(self, name):
        """Check if a name is likely already a real name"""
        words = name.split()
        if len(words) >= 2:
            # Check if most words are capitalized proper nouns
            proper_nouns = sum(1 for word in words if word[0].isupper() and word.isalpha())
            return proper_nouns >= 2 and proper_nouns / len(words) >= 0.5
        return False

    def _extract_from_wikipedia(self, producer_name, text):
        """Extract real name from Wikipedia text"""
        # Debug: log what text we're working with
        self.logger.debug(f"Wikipedia text for {producer_name}: {text[:200]}...")
        
        # Wikipedia-specific patterns - enhanced for infobox and article formats
        wiki_patterns = [
            # Pattern 1: Infobox format "Birth nameRyan VojtesakBorn"
            rf'Birth name([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)Born',
            
            # Pattern 2: "Ryan Vojtesak, better known by his stage name Charlie Handsome"  
            rf'([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+),?\s*better known (?:by his stage name )?(?:as )?{re.escape(producer_name)}',
            
            # Pattern 3: "Ryan Vojtesak ... known professionally as Charlie Handsome"  
            rf'([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+).*?known (?:professionally )?as {re.escape(producer_name)}',
            
            # Pattern 4: "Charlie Handsome (born/birth name: Ryan Vojtesak)"
            rf'{re.escape(producer_name)}.*?(?:born|birth name)[\s:]+([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
            
            # Pattern 5: "Ryan Vojtesak (born ...) ... stage name Charlie Handsome"
            rf'([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)\s*\([^)]*born[^)]*\).*?stage name.*?{re.escape(producer_name)}',
            
            # Pattern 6: Name (born date) at start of article
            rf'([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)\s*\([^)]*born.*?\)',
            
            # Pattern 7: Look for "Birth name" in any format
            rf'Birth name[:\s]*([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
        ]
        
        for i, pattern in enumerate(wiki_patterns, 1):
            try:
                matches = re.findall(pattern, text, re.IGNORECASE | re.DOTALL)
                if matches:
                    self.logger.debug(f"Pattern {i} matched: {matches}")
                for match in matches:
                    if self._validate_real_name(producer_name, match):
                        self.logger.info(f"Found real name '{match}' for {producer_name} using Wikipedia pattern {i}")
                        return match
            except Exception as e:
                self.logger.warning(f"Error with Wikipedia pattern {i}: {str(e)}")
        
        return None

    def _extract_from_genius(self, producer_name, text):
        """Extract real name from Genius text"""
        genius_patterns = [
            r'Real Name[:\s]+([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
            r'Birth Name[:\s]+([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
            rf'{re.escape(producer_name)}.*?real name is ([A-Z][a-z]+ (?:[A-Z][a-z]+ )*[A-Z][a-z]+)',
        ]
        
        for pattern in genius_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if self._validate_real_name(producer_name, match):
                    return match
        
        return None

    def _validate_real_name(self, producer_name, candidate_name):
        """Validate if a candidate is a plausible real name"""
        if not candidate_name or len(candidate_name.strip()) < 3:
            return False
        
        # Skip if it's the same as producer name
        if candidate_name.lower() == producer_name.lower():
            return False
        
        # Basic validation: should be 2-4 words, all proper nouns
        words = candidate_name.split()
        if len(words) < 2 or len(words) > 4:
            return False
        
        # Check if all words are proper nouns
        for word in words:
            if not word[0].isupper() or not word.isalpha():
                return False
        
        # Skip obvious non-names
        skip_words = ['music', 'records', 'entertainment', 'production', 'publishing']
        if any(skip.lower() in candidate_name.lower() for skip in skip_words):
            return False
        
        return True

    def _find_publisher_in_text(self, text, url):
        """Find publisher in text using existing PublisherData logic"""
        # Use the existing publisher extraction from publisher_finder.py
        for publisher, variations in self.publisher_data.all_publishers.items():
            for variation in variations:
                if variation.lower() in text.lower():
                    return publisher
        
        # Try pattern-based extraction for new publishers
        for pattern in self.publisher_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if self._validate_publisher_name(match):
                    return match
        
        return None

    def _validate_publisher_name(self, candidate):
        """Validate if a candidate is a plausible publisher name"""
        if not candidate or len(candidate.strip()) < 3:
            return False
        
        # Look for publisher indicators
        publisher_indicators = ['music', 'publishing', 'records', 'entertainment', 'media']
        return any(indicator in candidate.lower() for indicator in publisher_indicators)

    def _calculate_publisher_confidence(self, url_category, url):
        """Calculate confidence score for publisher extraction"""
        if url_category == 'roster_pages':
            return 0.95
        elif url_category == 'publication' and any(domain in url for domain in ['billboard', 'variety', 'musicbusinessworldwide']):
            return 0.9
        elif url_category == 'wikipedia':
            return 0.85
        else:
            return 0.7

    def _get_page_text(self, url):
        """Get clean text content from a URL (lightweight extraction)"""
        try:
            # Only fetch content for Wikipedia URLs to keep it fast
            if 'wikipedia.org' not in url.lower():
                return None
                
            import requests
            from bs4 import BeautifulSoup
            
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
            self.logger.warning(f"Could not extract text from {url}: {str(e)}")
            return None

    def _extract_stage_names(self, producer_name, url_data):
        """Extract stage names and aliases"""
        stage_names = []
        full_text = self._get_combined_text(url_data)
        
        for pattern in self.stage_name_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            for match in matches:
                cleaned_name = self._clean_name(match)
                if self._validate_stage_name(producer_name, cleaned_name):
                    stage_names.append({
                        'value': cleaned_name,
                        'source': f"{url_data.get('url_category', 'unknown')}:{url_data['url']}",
                        'confidence': self._calculate_name_confidence(url_data.get('url_category')),
                        'pattern': pattern
                    })
        
        return stage_names

    def _extract_aka_names(self, producer_name, url_data):
        """Extract 'also known as' names"""
        aka_names = []
        full_text = self._get_combined_text(url_data)
        
        for pattern in self.aka_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            for match in matches:
                # Split on commas for multiple names
                names = [name.strip() for name in match.split(',') if name.strip()]
                for name in names:
                    cleaned_name = self._clean_name(name)
                    if self._validate_aka_name(producer_name, cleaned_name):
                        aka_names.append({
                            'value': cleaned_name,
                            'source': f"{url_data.get('url_category', 'unknown')}:{url_data['url']}",
                            'confidence': self._calculate_name_confidence(url_data.get('url_category')),
                            'pattern': pattern
                        })
        
        return aka_names

    def _extract_nicknames(self, producer_name, url_data):
        """Extract nicknames and informal names"""
        nicknames = []
        full_text = self._get_combined_text(url_data)
        
        # Look for quoted nicknames like 'nicknamed "J Kash"'
        nickname_patterns = [
            r'nicknamed ["\']([^"\']+)["\']',
            r'called ["\']([^"\']+)["\']',
            r'goes by ["\']([^"\']+)["\']',
        ]
        
        for pattern in nickname_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            for match in matches:
                cleaned_name = self._clean_name(match)
                if self._validate_nickname(producer_name, cleaned_name):
                    nicknames.append({
                        'value': cleaned_name,
                        'source': f"{url_data.get('url_category', 'unknown')}:{url_data['url']}",
                        'confidence': self._calculate_name_confidence(url_data.get('url_category')),
                        'pattern': pattern
                    })
        
        return nicknames

    def _extract_group_memberships(self, producer_name, url_data):
        """Extract production group/duo memberships"""
        groups = []
        full_text = self._get_combined_text(url_data)
        
        for pattern in self.group_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            for match in matches:
                # Handle different pattern capture groups
                if isinstance(match, tuple):
                    group_name = match[-1] if len(match) > 1 else match[0]
                else:
                    group_name = match
                    
                cleaned_name = self._clean_name(group_name)
                if self._validate_group_name(producer_name, cleaned_name):
                    groups.append({
                        'value': cleaned_name,
                        'source': f"{url_data.get('url_category', 'unknown')}:{url_data['url']}",
                        'confidence': self._calculate_name_confidence(url_data.get('url_category')),
                        'pattern': pattern
                    })
        
        return groups

    def _extract_legal_name(self, producer_name, url_data):
        """Extract legal/birth name if different from real name"""
        full_text = self._get_combined_text(url_data)
        
        for pattern in self.legal_name_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            for match in matches:
                if self._validate_legal_name(producer_name, match):
                    return {
                        'value': match,
                        'source': f"{url_data.get('url_category', 'unknown')}:{url_data['url']}",
                        'confidence': self._calculate_name_confidence(url_data.get('url_category')),
                        'pattern': pattern
                    }
        
        return None

    def _get_combined_text(self, url_data):
        """Get combined text from URL data"""
        full_text = self._get_page_text(url_data['url'])
        if not full_text:
            full_text = f"{url_data.get('title', '')} {url_data.get('snippet', '')}"
        return full_text

    def _clean_name(self, name):
        """Clean and normalize extracted names"""
        if not name:
            return ""
        
        # Remove quotes and extra whitespace
        cleaned = re.sub(r'["\']', '', name).strip()
        
        # Remove parenthetical info like "(producer)" 
        cleaned = re.sub(r'\s*\([^)]*\)', '', cleaned)
        
        # Clean up extra whitespace
        cleaned = ' '.join(cleaned.split())
        
        return cleaned

    def _validate_stage_name(self, producer_name, candidate_name):
        """Validate stage name candidates"""
        if not candidate_name or len(candidate_name) < 2:
            return False
        
        # Skip if it's the same as the producer name
        if candidate_name.lower() == producer_name.lower():
            return False
        
        # Skip generic terms
        generic_terms = ['producer', 'artist', 'musician', 'songwriter', 'rapper']
        if any(term in candidate_name.lower() for term in generic_terms):
            return False
        
        # Should be reasonable length (not a sentence)
        if len(candidate_name.split()) > 4:
            return False
        
        return True

    def _validate_aka_name(self, producer_name, candidate_name):
        """Validate also-known-as name candidates"""
        return self._validate_stage_name(producer_name, candidate_name)

    def _validate_nickname(self, producer_name, candidate_name):
        """Validate nickname candidates"""
        if not candidate_name or len(candidate_name) < 2:
            return False
        
        # Nicknames are usually shorter
        if len(candidate_name) > 20:
            return False
        
        return True

    def _validate_group_name(self, producer_name, candidate_name):
        """Validate group/duo name candidates"""
        if not candidate_name or len(candidate_name) < 2:
            return False
        
        # Skip if it's just the producer name
        if candidate_name.lower() == producer_name.lower():
            return False
        
        # Group names shouldn't be too long
        if len(candidate_name.split()) > 5:
            return False
        
        return True

    def _validate_legal_name(self, producer_name, candidate_name):
        """Validate legal name candidates"""
        return self._validate_real_name(producer_name, candidate_name)

    def _calculate_name_confidence(self, url_category):
        """Calculate confidence score based on source reliability"""
        confidence_map = {
            'wikipedia': 0.95,
            'roster_pages': 0.90,
            'credit_source': 0.80,
            'publication': 0.75,
            'social_media': 0.60
        }
        return confidence_map.get(url_category, 0.50)

    def _deduplicate_names(self, name_list):
        """Remove duplicate names while preserving highest confidence entries"""
        if not name_list:
            return []
        
        # Group by normalized name (case-insensitive)
        grouped = {}
        for item in name_list:
            normalized_key = item['value'].lower()
            if normalized_key not in grouped or item['confidence'] > grouped[normalized_key]['confidence']:
                grouped[normalized_key] = item
        
        # Return sorted by confidence (highest first)
        return sorted(grouped.values(), key=lambda x: x['confidence'], reverse=True)

    def extract_batch(self, producers_urls):
        """
        Extract data for multiple producers
        
        Args:
            producers_urls: Dict of {producer_name: [urls_data]}
            
        Returns:
            Dict of {producer_name: extraction_results}
        """
        results = {}
        
        for producer_name, urls_data in producers_urls.items():
            self.logger.info(f"Extracting data for {producer_name} from {len(urls_data)} URLs")
            results[producer_name] = self.extract_from_urls(producer_name, urls_data)
            
        return results 