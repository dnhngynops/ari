# File: test_free_captcha.py
# Purpose: Test FREE CAPTCHA solving with NopeCHA

import logging
import sys
from enhanced_browser_free import EnhancedBrowserFree

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

def test_free_captcha_system():
    """Test the FREE CAPTCHA solving system"""
    print("🚀 TESTING FREE CAPTCHA SOLVING WITH NOPECHA")
    print("=" * 60)
    print("✅ FREE TIER: 100 CAPTCHAs per day")
    print("💰 COST: $0 for personal use")
    print("🎯 SERVICE: NopeCHA (3+ million users)")
    print("=" * 60)
    
    search_term = "Taylor Swift songwriter publisher"
    
    try:
        print(f"🔍 Testing search for: {search_term}")
        
        # Use the free browser (no API key needed for 100/day limit)
        with EnhancedBrowserFree(headless=False, use_stealth=True) as browser:
            
            print("✅ Browser started successfully!")
            
            # Test Google search with free CAPTCHA solving
            success = browser.navigate_to_google(search_term, handle_captcha=True)
            
            if success:
                print("✅ Successfully performed Google search!")
                
                # Get search results
                results = browser.get_search_results()
                print(f"📊 Found {len(results)} search results")
                
                if results:
                    print("\n📋 SAMPLE RESULTS:")
                    for i, result in enumerate(results[:3], 1):
                        print(f"\n{i}. {result['title']}")
                        print(f"   URL: {result['url']}")
                        print(f"   Snippet: {result['snippet'][:100]}...")
                        
                    print("\n🎉 SUCCESS! Free CAPTCHA solving is working!")
                    print("💡 Your free quota: Up to 100 searches per day")
                    
                else:
                    print("⚠️  Search completed but no results extracted")
                    print("   This might indicate CAPTCHA blocking")
                    
            else:
                print("❌ Search failed - checking what happened...")
                
                # Check current page
                current_title = browser.driver.title
                current_url = browser.driver.current_url
                print(f"📄 Current page: {current_title}")
                print(f"🔗 URL: {current_url}")
                
                # Check if CAPTCHA is present
                page_source = browser.driver.page_source.lower()
                if 'captcha' in page_source or 'recaptcha' in page_source:
                    print("🚨 CAPTCHA detected but not solved")
                    print("💡 This could mean:")
                    print("   - Daily free limit reached (100/day)")
                    print("   - CAPTCHA type not supported")
                    print("   - Network issue")
                else:
                    print("🤔 No CAPTCHA detected - other issue")
                    
    except Exception as e:
        print(f"❌ Error in test: {e}")
        logging.error(f"Detailed error: {e}", exc_info=True)

def main():
    print("🆓 FREE CAPTCHA SOLVING SYSTEM TEST")
    print("\nThis will test NopeCHA's free CAPTCHA solving:")
    print("• 100 free solves per day")
    print("• No payment required")
    print("• 3+ million users worldwide")
    print("• Supports reCAPTCHA v2/v3, FunCAPTCHA, etc.")
    
    response = input("\nTest the free system? (y/N): ").strip().lower()
    if response == 'y':
        test_free_captcha_system()
        
        print("\n" + "=" * 60)
        print("🆓 FREE vs 💰 PAID COMPARISON")
        print("=" * 60)
        print("🆓 NopeCHA Free:     100/day, $0")
        print("💰 NopeCHA Paid:     90,000 for $1")
        print("💰 2captcha:         1,000 for $1-2")
        print("=" * 60)
        print("🏆 RECOMMENDATION: Start with NopeCHA free!")
        print("   Upgrade only if you need >100 searches/day")
        
    else:
        print("Test cancelled.")

if __name__ == "__main__":
    main() 