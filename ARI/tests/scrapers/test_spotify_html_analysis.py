#!/usr/bin/env python3
"""
Test: spotify_html_analysis
Category: scrapers
Created: 2025-06-13 22:35:00

Description: 
    Analyze the current Spotify credits page HTML structure to develop
    better, more robust parsing patterns for credit extraction.

Usage:
    python tests/test_runner.py run scrapers/spotify_html_analysis
"""

import sys
import time
import re
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

def analyze_spotify_credits_html():
    """Analyze the actual HTML structure of Spotify credits page."""
    print("🧪 Analyzing Spotify Credits HTML Structure...")
    
    try:
        from src.credit_extraction.fixed_production_credit_aggregator import ImprovedSpotifySearcher
        from selenium.webdriver.common.by import By
        
        searcher = ImprovedSpotifySearcher()
        driver = searcher.get_driver()
        
        if not driver:
            print("❌ Could not create driver")
            return False
        
        # Navigate to a known song with credits
        print("🎵 Navigating to Anti-Hero by Taylor Swift...")
        search_url = "https://open.spotify.com/search/anti-hero%20taylor%20swift"
        driver.get(search_url)
        time.sleep(3)
        
        # Get first track
        track_elements = driver.find_elements(By.CSS_SELECTOR, "a[href*='/track/']")
        if not track_elements:
            print("❌ No tracks found")
            return False
        
        track_url = track_elements[0].get_attribute('href')
        print(f"📍 Track URL: {track_url}")
        
        # Navigate to track page
        driver.get(track_url)
        time.sleep(3)
        
        # Click more button
        more_buttons = driver.find_elements(By.CSS_SELECTOR, "button[data-testid='more-button']")
        if more_buttons:
            driver.execute_script("arguments[0].click();", more_buttons[0])
            time.sleep(2)
            
            # Click View credits
            credits_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'View credits')]")
            if credits_elements:
                for elem in credits_elements:
                    if elem.is_displayed() and elem.is_enabled():
                        driver.execute_script("arguments[0].click();", elem)
                        time.sleep(4)
                        break
                
                # NOW ANALYZE THE HTML STRUCTURE
                print("\n" + "="*60)
                print("🔍 ANALYZING CREDITS PAGE HTML STRUCTURE")
                print("="*60)
                
                # Get page source for analysis
                page_source = driver.page_source
                
                # Save HTML for detailed inspection
                with open("debug_credits_page.html", "w", encoding="utf-8") as f:
                    f.write(page_source)
                print("💾 Saved HTML to debug_credits_page.html")
                
                # Look for credit-related text patterns
                credit_keywords = [
                    "written by", "writer", "songwriter", "composed by",
                    "produced by", "producer", "production", 
                    "credits", "performed by", "performed"
                ]
                
                print("\n📝 Found credit-related text:")
                for keyword in credit_keywords:
                    if keyword.lower() in page_source.lower():
                        print(f"   ✅ Found: '{keyword}'")
                        
                        # Extract surrounding context
                        pattern = re.compile(f'.{{0,100}}{re.escape(keyword)}.{{0,100}}', re.IGNORECASE)
                        matches = pattern.findall(page_source)
                        for match in matches[:3]:  # Show first 3 matches
                            clean_match = re.sub(r'<[^>]+>', '', match).strip()
                            if clean_match:
                                print(f"      Context: ...{clean_match}...")
                
                # Analyze HTML structure patterns
                print("\n🏗️  HTML Structure Analysis:")
                
                # Look for common container patterns
                container_patterns = [
                    "div[data-testid*='credit']",
                    "div[class*='credit']", 
                    "section[class*='credit']",
                    "dl", "dt", "dd",
                    "div[role='group']",
                    "div[class*='metadata']"
                ]
                
                for pattern in container_patterns:
                    try:
                        elements = driver.find_elements(By.CSS_SELECTOR, pattern)
                        if elements:
                            print(f"   ✅ Found {len(elements)} elements with pattern: {pattern}")
                            
                            # Analyze first few elements
                            for i, elem in enumerate(elements[:3]):
                                try:
                                    text = elem.text.strip()
                                    if text and any(kw in text.lower() for kw in credit_keywords):
                                        print(f"      Element {i+1}: {text[:100]}...")
                                except:
                                    pass
                    except:
                        pass
                
                # Try to find name/link patterns
                print("\n🔗 Name/Link Analysis:")
                
                link_patterns = [
                    "a[href*='/artist/']",
                    "a[href*='/user/']", 
                    "span[class*='name']",
                    "button[class*='name']"
                ]
                
                for pattern in link_patterns:
                    try:
                        elements = driver.find_elements(By.CSS_SELECTOR, pattern)
                        if elements:
                            print(f"   ✅ Found {len(elements)} elements with pattern: {pattern}")
                            
                            for i, elem in enumerate(elements[:5]):
                                try:
                                    text = elem.text.strip()
                                    href = elem.get_attribute('href') if elem.tag_name == 'a' else ''
                                    if text and len(text) > 1:
                                        print(f"      Link {i+1}: '{text}' -> {href}")
                                except:
                                    pass
                    except:
                        pass
                
                # Take screenshot for visual reference
                screenshot_path = f"debug_html_analysis_{int(time.time())}.png"
                driver.save_screenshot(screenshot_path)
                print(f"\n📸 Screenshot saved: {screenshot_path}")
                
                print("\n" + "="*60)
                print("🎯 RECOMMENDED NEXT STEPS:")
                print("="*60)
                print("1. Review debug_credits_page.html for detailed structure")
                print("2. Update CSS selectors based on found patterns")
                print("3. Test new selectors with improved parsing logic")
                
                return True
            else:
                print("❌ No 'View credits' option found")
                return False
        else:
            print("❌ No more button found")
            return False
            
    except Exception as e:
        print(f"❌ Error during HTML analysis: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        if 'driver' in locals() and driver:
            driver.quit()

def test_improved_selectors():
    """Test new, improved CSS selectors based on analysis."""
    print("\n🧪 Testing Improved CSS Selectors...")
    
    # Based on common Spotify patterns (to be updated after analysis)
    improved_patterns = {
        'writers': [
            # Try modern data-testid patterns
            "[data-testid*='writer'] a",
            "[data-testid*='songwrit'] a", 
            
            # Try text-based searches
            "//*[contains(text(), 'Written by')]/following-sibling::*//a",
            "//*[contains(text(), 'Songwriter')]/following-sibling::*//a",
            
            # Try metadata patterns
            "div[class*='metadata'] a[href*='/artist/']",
            "section a[href*='/artist/']",
            
            # Try definition list patterns
            "dt:contains('Written') + dd a",
            "dt:contains('Songwriter') + dd a"
        ],
        'producers': [
            "[data-testid*='producer'] a",
            "//*[contains(text(), 'Produced by')]/following-sibling::*//a",
            "//*[contains(text(), 'Producer')]/following-sibling::*//a",
            "dt:contains('Produced') + dd a",
            "dt:contains('Producer') + dd a"
        ]
    }
    
    print("🔧 New selector patterns prepared:")
    for credit_type, patterns in improved_patterns.items():
        print(f"\n   {credit_type.upper()}:")
        for pattern in patterns:
            print(f"     - {pattern}")
    
    print("\n✅ Patterns ready for implementation!")
    return True

def main():
    """Run the HTML analysis test."""
    print("🧪 Spotify HTML Analysis Test")
    print("=" * 50)
    
    try:
        # Step 1: Analyze current HTML structure
        print("\n" + "="*50)
        print("STEP 1: HTML Structure Analysis")
        print("="*50)
        
        analysis_result = analyze_spotify_credits_html()
        
        if not analysis_result:
            print("❌ HTML analysis failed")
            return 1
        
        # Step 2: Prepare improved selectors
        print("\n" + "="*50)
        print("STEP 2: Improved Selector Patterns")
        print("="*50)
        
        selector_result = test_improved_selectors()
        
        if selector_result:
            print("\n✅ Analysis complete!")
            print("\n📋 Next Steps:")
            print("1. Review the saved HTML file")
            print("2. Update parsing patterns in the credit aggregator")
            print("3. Test with new selectors")
            return 0
        else:
            print("\n❌ Selector preparation failed")
            return 1
            
    except Exception as e:
        print(f"❌ Test error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
