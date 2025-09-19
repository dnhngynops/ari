"""
Publisher data module containing information about music publishers and related utilities.
"""

import logging
import re
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
from core.utils.json_utils import load_json_file, save_json_file
from core.config.publisher_config import (
    DEFAULT_MAJOR_PUBLISHERS,
    DEFAULT_INDIE_PUBLISHERS, 
    DEFAULT_EXCLUDED_DOMAINS,
    DEFAULT_MUSIC_PUBLICATION_DOMAINS
)


class PublisherData:
    """Class to manage publisher data and related operations"""
    
    def __init__(self):
        self.major_publishers = {}
        self.indie_publishers = {}
        self.all_publishers = {}
        self.excluded_domains = set()
        self.music_publication_domains = []
        self.load_all_data()
    
    def load_all_data(self):
        """Load all publisher and domain data from JSON files"""
        self._load_publishers()
        self._load_excluded_domains()
        self._load_music_publication_domains()
        self._update_all_publishers()
    
    def _load_publishers(self):
        """Load publisher data from publishers.json"""
        publishers_data = load_json_file("publishers.json")
        if publishers_data:
            self.major_publishers = publishers_data.get("major", {})
            self.indie_publishers = publishers_data.get("indie", {})
            logging.info(f"Loaded {len(self.major_publishers)} major publishers and {len(self.indie_publishers)} indie publishers")
        else:
            self.major_publishers = DEFAULT_MAJOR_PUBLISHERS
            self.indie_publishers = DEFAULT_INDIE_PUBLISHERS
            self._save_publishers()
            logging.info("Created new publishers.json with default values")
    
    def _load_excluded_domains(self):
        """Load excluded domains from excluded_domains.json"""
        domains = load_json_file("excluded_domains.json")
        if domains:
            self.excluded_domains = set(domains)
            logging.info(f"Loaded {len(self.excluded_domains)} excluded domains")
        else:
            self.excluded_domains = set(DEFAULT_EXCLUDED_DOMAINS)
            self._save_excluded_domains()
            logging.info("Created new excluded_domains.json with default values")
    
    def _load_music_publication_domains(self):
        """Load music publication domains from music_publication_domains.json"""
        domains = load_json_file("music_publication_domains.json")
        if domains:
            self.music_publication_domains = domains
            logging.info(f"Loaded {len(self.music_publication_domains)} music publication domains")
        else:
            self.music_publication_domains = DEFAULT_MUSIC_PUBLICATION_DOMAINS
            self._save_music_publication_domains()
            logging.info("Created new music_publication_domains.json with default values")
    
    def _update_all_publishers(self):
        """Update the all_publishers dictionary with both major and indie publishers"""
        self.all_publishers = {**self.major_publishers, **self.indie_publishers}
    
    def _save_publishers(self):
        """Save publisher data to publishers.json"""
        publishers_data = {
            "major": self.major_publishers,
            "indie": self.indie_publishers
        }
        save_json_file(publishers_data, "publishers.json")
    
    def _save_excluded_domains(self):
        """Save excluded domains to excluded_domains.json"""
        save_json_file(list(self.excluded_domains), "excluded_domains.json")
    
    def _save_music_publication_domains(self):
        """Save music publication domains to music_publication_domains.json"""
        save_json_file(self.music_publication_domains, "music_publication_domains.json")
    
    def add_publisher(self, publisher_name, type="indie"):
        """Add a new publisher to the list
        
        Args:
            publisher_name (str): Name of the publisher to add
            type (str): Type of publisher ('major' or 'indie')
        
        Returns:
            bool: True if publisher was added, False if already exists
        """
        if publisher_name in self.major_publishers or publisher_name in self.indie_publishers:
            logging.info(f"Publisher {publisher_name} already exists")
            return False
        
        if type.lower() == "major":
            self.major_publishers[publisher_name] = [publisher_name]
        else:
            self.indie_publishers[publisher_name] = [publisher_name]
        
        self._update_all_publishers()
        self._save_publishers()
        logging.info(f"Added new {type} publisher: {publisher_name}")
        return True
    
    def add_publisher_variation(self, publisher_name, variation):
        """Add a variation to an existing publisher
        
        Args:
            publisher_name (str): Name of the publisher
            variation (str): Additional name variation for the publisher
        
        Returns:
            bool: True if variation was added, False otherwise
        """
        if publisher_name in self.major_publishers:
            if variation not in self.major_publishers[publisher_name]:
                self.major_publishers[publisher_name].append(variation)
                self._save_publishers()
                logging.info(f"Added variation '{variation}' to major publisher '{publisher_name}'")
                return True
        elif publisher_name in self.indie_publishers:
            if variation not in self.indie_publishers[publisher_name]:
                self.indie_publishers[publisher_name].append(variation)
                self._save_publishers()
                logging.info(f"Added variation '{variation}' to indie publisher '{publisher_name}'")
                return True
        
        logging.warning(f"Publisher '{publisher_name}' not found")
        return False
    
    def add_excluded_domain(self, domain):
        """Add a domain to the excluded domains list
        
        Args:
            domain (str): Domain to exclude
            
        Returns:
            bool: True if domain was added, False if already exists
        """
        if domain in self.excluded_domains:
            return False
        
        self.excluded_domains.add(domain)
        self._save_excluded_domains()
        logging.info(f"Added new excluded domain: {domain}")
        return True
    
    def add_music_publication_domain(self, domain):
        """Add a domain to the music publication domains list
        
        Args:
            domain (str): Domain to add
            
        Returns:
            bool: True if domain was added, False if already exists
        """
        if domain in self.music_publication_domains:
            return False
        
        self.music_publication_domains.append(domain)
        self._save_music_publication_domains()
        logging.info(f"Added new music publication domain: {domain}")
        return True
    
    def is_domain_excluded(self, url):
        """Check if a URL's domain is in the excluded domains list
        
        Args:
            url (str): URL to check
            
        Returns:
            bool: True if domain should be excluded
        """
        return any(domain in url for domain in self.excluded_domains)
    
    def is_music_publication(self, url):
        """Check if a URL's domain is a recognized music publication
        
        Args:
            url (str): URL to check
            
        Returns:
            bool: True if domain is a music publication
        """
        return any(domain in url for domain in self.music_publication_domains)
    
    def detect_potential_music_publication(self, url):
        """Detect if a URL potentially belongs to a music publication (not in our known list)
        
        Args:
            url (str): URL to check
            
        Returns:
            bool: True if the URL likely belongs to a music publication
        """
        # Skip checking if it's already in our lists
        if self.is_music_publication(url) or self.is_domain_excluded(url):
            return False
        
        # Extract the domain
        parsed_url = urlparse(url)
        domain = parsed_url.netloc.lower()
        
        # Keywords that suggest music publications
        music_pub_keywords = [
            'music', 'song', 'record', 'artist', 'label', 'magazine', 'news', 
            'industry', 'entertainment', 'media', 'publication', 'journal'
        ]
        
        # URL path patterns that suggest articles/news
        article_patterns = [
            r'/news/', r'/article/', r'/story/', r'/feature/', r'/interview/',
            r'/read/', r'/blog/', r'/publishing/'
        ]
        
        # Check domain for music publication keywords
        domain_parts = re.split(r'[.-]', domain)
        if any(keyword in domain_parts for keyword in music_pub_keywords):
            return True
        
        # Check URL path for article patterns
        path = parsed_url.path.lower()
        if any(re.search(pattern, path) for pattern in article_patterns):
            return True
        
        return False
    
    def analyze_and_add_music_publication(self, url):
        """Analyze a URL to determine if it's a music publication and add it to our list if confirmed
        
        Args:
            url (str): URL to analyze
            
        Returns:
            bool: True if added to music publications list
        """
        # Extract the domain
        parsed_url = urlparse(url)
        domain = parsed_url.netloc.lower()
        
        # Skip if already in our lists or lacking the needed parts
        if self.is_music_publication(url) or self.is_domain_excluded(url) or not domain:
            return False
        
        try:
            # Make a request to check if the website contains music industry terms
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                content = response.text.lower()
                
                # Check for music industry related terms in page content
                music_industry_terms = [
                    'music industry', 'music business', 'record label', 'music news',
                    'artist spotlight', 'new release', 'album review', 'song premiere',
                    'music publication', 'music magazine', 'publisher', 'publishing'
                ]
                
                # Check if the page has article markup
                soup = BeautifulSoup(response.text, 'html.parser')
                has_article_markup = bool(soup.find('article')) or bool(soup.find(attrs={'class': re.compile(r'article|post|story|news')}))
                
                # Check for publication indicators
                has_publication_date = bool(soup.find('time')) or re.search(r'\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}\b', content)
                
                # Check for author information
                has_author = bool(soup.find(attrs={'class': re.compile(r'author|byline')})) or re.search(r'by\s+[A-Z][a-z]+\s+[A-Z][a-z]+', content)
                
                # Count how many music industry terms appear
                term_matches = sum(1 for term in music_industry_terms if term in content)
                
                # Make decision based on combined factors
                publication_score = term_matches + (3 if has_article_markup else 0) + (2 if has_publication_date else 0) + (1 if has_author else 0)
                
                if publication_score >= 5:  # Threshold can be adjusted
                    # Add the base domain to our music publications list
                    base_domain = domain
                    if base_domain.startswith('www.'):
                        base_domain = base_domain[4:]
                    
                    if base_domain not in self.music_publication_domains:
                        self.music_publication_domains.append(base_domain)
                        self._save_music_publication_domains()
                        logging.info(f"Added new music publication domain: {base_domain} (score: {publication_score})")
                        return True
        
        except Exception as e:
            logging.warning(f"Error analyzing potential music publication {url}: {str(e)}")
        
        return False