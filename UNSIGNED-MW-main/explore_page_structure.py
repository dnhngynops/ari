#!/usr/bin/env python3
"""
Page Structure Explorer
=======================

Helps identify the HTML structure and potential roster containers on a webpage.
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup
import re

def explore_page_structure(url: str):
    """Explore the page structure to find potential roster containers"""
    
    # Setup Chrome driver
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        print(f"🔍 Exploring page structure for: {url}")
        print("=" * 60)
        
        # Navigate to the page
        driver.get(url)
        
        # Get page source and parse with BeautifulSoup
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')
        
        print(f"📄 Page Title: {driver.title}")
        print()
        
        # Look for potential roster containers
        print("🎯 Potential Roster Containers:")
        print("-" * 40)
        
        # Check for elements with roster-related classes
        roster_keywords = ['roster', 'artist', 'talent', 'list', 'team', 'management']
        
        for keyword in roster_keywords:
            # Look for class names containing the keyword
            elements = soup.find_all(class_=re.compile(keyword, re.IGNORECASE))
            for element in elements[:3]:  # Show first 3 matches
                classes = element.get('class', [])
                element_id = element.get('id', '')
                tag_name = element.name
                
                print(f"  📦 <{tag_name}> class='{' '.join(classes)}' id='{element_id}'")
                print(f"     Text preview: {element.get_text()[:100]}...")
                print()
        
        # Look for list elements (ul, ol) that might contain roster
        print("📋 List Elements (potential roster lists):")
        print("-" * 40)
        
        lists = soup.find_all(['ul', 'ol'])
        for i, list_elem in enumerate(lists[:5]):  # Show first 5 lists
            classes = list_elem.get('class', [])
            element_id = list_elem.get('id', '')
            items = list_elem.find_all('li')
            
            print(f"  📝 List {i+1}: <{list_elem.name}> class='{' '.join(classes)}' id='{element_id}'")
            print(f"     Items: {len(items)}")
            if items:
                print(f"     Sample items: {[item.get_text().strip()[:20] for item in items[:3]]}")
            print()
        
        # Look for sections and divs with text content
        print("🏗️  Sections and Divs with substantial text:")
        print("-" * 40)
        
        containers = soup.find_all(['section', 'div'])
        for container in containers[:10]:  # Show first 10
            text = container.get_text().strip()
            if len(text) > 50 and len(text) < 1000:  # Reasonable text length
                classes = container.get('class', [])
                element_id = container.get('id', '')
                tag_name = container.name
                
                # Check if it contains names (words that look like artist names)
                words = text.split()
                name_like_words = [word for word in words if re.match(r'^[A-Z][a-z]+$', word) and len(word) > 2]
                
                if len(name_like_words) > 3:  # If it has several name-like words
                    print(f"  🎵 <{tag_name}> class='{' '.join(classes)}' id='{element_id}'")
                    print(f"     Name-like words: {name_like_words[:5]}")
                    print(f"     Text preview: {text[:100]}...")
                    print()
        
        print("💡 Tips:")
        print("- Look for elements with 'roster', 'artist', or 'list' in their class names")
        print("- Check list elements (<ul>, <ol>) that contain artist names")
        print("- Look for sections or divs that contain multiple name-like words")
        print("- Use browser developer tools to inspect the specific roster area")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) != 2:
        print("Usage: python explore_page_structure.py <url>")
        print("Example: python explore_page_structure.py https://songsyoulike.co/info")
        sys.exit(1)
    
    url = sys.argv[1]
    explore_page_structure(url) 