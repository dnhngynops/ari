"""
Super Simple Selenium Test
This script tests if Selenium is working correctly
"""

import sys
import os
import json
from datetime import datetime

# Add parent directory to path to import scraper
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scraper import WebScraper


def simple_test():
    """Super simple test to verify Selenium works"""
    
    print("🚀 Starting Selenium Test...")
    print("=" * 40)
    
    # Initialize scraper
    print("1. Initializing scraper...")
    scraper = WebScraper(browser="chrome", headless=True)
    
    try:
        # Navigate to a simple test page
        print("2. Navigating to test page...")
        scraper.navigate_to("https://httpbin.org/")
        
        # Get page title
        title = scraper.get_page_title()
        print(f"3. Page title: {title}")
        
        # Get current URL
        url = scraper.get_current_url()
        print(f"4. Current URL: {url}")
        
        # Create test data for JSON output
        test_data = {
            "test_info": {
                "title": title,
                "url": url,
                "status": "success",
                "timestamp": datetime.now().isoformat()
            },
            "selenium_status": "working"
        }
        
        # Save test data to JSON
        print("5. Saving test data to JSON...")
        scraper.save_data([test_data], "test_results.json", "json")
        
        # Take a screenshot
        print("6. Taking screenshot...")
        scraper.take_screenshot("test_screenshot.png")
        
        print("✅ All tests passed! Selenium is working correctly.")
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        return False
    
    finally:
        # Always close the browser
        print("7. Closing browser...")
        scraper.close()
    
    return True


if __name__ == "__main__":
    success = simple_test()
    
    if success:
        print("\n🎉 Selenium is ready to use!")
        print("Check the 'data' folder for:")
        print("  - data/test_results.json (test data)")
        print("  - data/test_screenshot.png (screenshot)")
        print("\nThe JSON file is ready for database import!")
    else:
        print("\n⚠️  Please check your setup and try again.") 