"""
Simple Selenium Scraper Example
This example shows basic web scraping functionality
"""

from scraper import WebScraper


def main():
    """Main function to demonstrate scraping"""
    
    # Initialize scraper with Chrome in headless mode
    scraper = WebScraper(browser="chrome", headless=True)
    
    try:
        # Navigate to a website
        scraper.navigate_to("https://quotes.toscrape.com/")
        
        # Wait for the page to load
        scraper.wait_for_element(".quote")
        
        # Define selectors for data extraction
        selectors = {
            "text": ".text",
            "author": ".author",
            "tags": ".tag"
        }
        
        # Extract data
        data = scraper.extract_data(selectors)
        
        # Print first few results
        print(f"Found {len(data)} quotes:")
        for i, quote in enumerate(data[:3]):
            print(f"{i+1}. {quote['text']} - {quote['author']}")
        
        # Save data to CSV
        scraper.save_data(data, "quotes.csv", "csv")
        
        # Take a screenshot
        scraper.take_screenshot("quotes_page.png")
        
        print("✅ Scraping completed successfully!")
        
    except Exception as e:
        print(f"❌ Error during scraping: {str(e)}")
    
    finally:
        # Always close the browser
        scraper.close()


if __name__ == "__main__":
    main() 