"""
Phase 4 Publisher data module containing information about music publishers and related utilities.
"""

import logging
import re
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
import sys
import os

# Add project root to path for accessing core config
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from json_utils import load_json_file, save_json_file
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
        url_path = parsed_url.path.lower()
        if any(re.search(pattern, url_path) for pattern in article_patterns):
            return True
        
        return False
    
    def analyze_and_add_music_publication(self, url):
        """Analyze a URL and add it to music publications if it seems to be one
        
        Args:
            url (str): URL to analyze
            
        Returns:
            bool: True if added to music publications
        """
        if self.detect_potential_music_publication(url):
            # Extract domain
            parsed_url = urlparse(url)
            domain = parsed_url.netloc.lower()
            
            # Remove www. prefix
            domain = re.sub(r'^www\.', '', domain)
            
            if self.add_music_publication_domain(domain):
                logging.info(f"Added new music publication domain from analysis: {domain}")
                return True
        
        return False 