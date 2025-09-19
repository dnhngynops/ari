"""
Basic Scraping Example
This example shows how to extract data from a website
"""

import sys
import os
from datetime import datetime

# Add parent directory to path to import scraper
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scraper import WebScraper


def basic_scraping():
    """Basic example of web scraping"""
    
    print("🕷️  Starting Basic Scraping Example...")
    print("=" * 45)
    
    # Initialize scraper
    scraper = WebScraper(browser="chrome", headless=True)
    
    try:
        # Navigate to a website with quotes
        print("1. Navigating to quotes website...")
        scraper.navigate_to("https://quotes.toscrape.com/")
        
        # Wait for the page to load
        print("2. Waiting for page to load...")
        scraper.wait_for_element(".quote")
        
        # Define what data we want to extract
        print("3. Extracting data...")
        selectors = {
            "text": ".text",
            "author": ".author",
            "tags": ".tag"
        }
        
        # Extract the data
        data = scraper.extract_data(selectors)
        
        # Add metadata for database import
        for item in data:
            item["scraped_at"] = datetime.now().isoformat()
            item["source_url"] = scraper.get_current_url()
        
        # Show results
        print(f"4. Found {len(data)} quotes!")
        print("\nFirst 3 quotes:")
        for i, quote in enumerate(data[:3], 1):
            print(f"   {i}. \"{quote['text']}\" - {quote['author']}")
            print(f"      Tags: {quote['tags']}")
            print()
        
        # Save data to JSON (database-friendly format)
        print("5. Saving data to JSON...")
        scraper.save_data(data, "quotes.json", "json")
        
        # Also save a summary for quick reference
        summary = {
            "scraping_summary": {
                "total_quotes": len(data),
                "scraped_at": datetime.now().isoformat(),
                "source_url": scraper.get_current_url(),
                "status": "success"
            },
            "sample_data": data[:3] if data else []
        }
        scraper.save_data([summary], "scraping_summary.json", "json")
        
        # Take a screenshot
        print("6. Taking screenshot...")
        scraper.take_screenshot("quotes_page.png")
        
        print("✅ Basic scraping completed successfully!")
        
    except Exception as e:
        print(f"❌ Error during scraping: {str(e)}")
        return False
    
    finally:
        # Always close the browser
        scraper.close()
    
    return True


if __name__ == "__main__":
    success = basic_scraping()
    
    if success:
        print("\n🎉 Check the 'data' folder for your scraped data!")
        print("Files created:")
        print("  - data/quotes.json (main data - ready for database)")
        print("  - data/scraping_summary.json (summary info)")
        print("  - data/quotes_page.png (screenshot)")
        print("\n💡 The JSON files are perfect for SQLite database import!")
    else:
        print("\n⚠️  Scraping failed. Check the error message above.") 