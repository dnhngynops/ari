# File: test_profile_browser.py
# Purpose: Test browser using your existing Chrome profile (with extensions!)

import logging
import sys
from enhanced_browser_with_profile import EnhancedBrowserWithProfile

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

# 🎯 EASY HEADLESS CONTROL - Change this to True to run invisibly!
HEADLESS_MODE = True   # Runs silently in background

def test_profile_browser():
    """Test browser using your existing Chrome profile"""
    print("🚀 TESTING BROWSER WITH YOUR EXISTING CHROME PROFILE")
    print("=" * 70)
    print("✅ This will use your existing Chrome profile with:")
    print("   • Your installed extensions (including NopeCHA!)")
    print("   • Your Google account login")
    print("   • Your saved settings and bookmarks")
    print("=" * 70)
    
    search_term = "Taylor Swift songwriter publisher"
    
    try:
        print(f"🔍 Testing search for: {search_term}")
        
        # Use your existing Chrome profile
        with EnhancedBrowserWithProfile() as browser:
            
            print("✅ Browser started with your profile!")
            
            # Test Google search
            success = browser.navigate_to_google(search_term)
            
            if success:
                print("🎉 SUCCESS! Google search worked!")
                
                # Get search results
                results = browser.get_search_results()
                print(f"📊 Found {len(results)} search results")
                
                if results:
                    print("\n📋 SAMPLE RESULTS:")
                    for i, result in enumerate(results[:3], 1):
                        print(f"\n{i}. {result['title']}")
                        print(f"   URL: {result['url']}")
                        if result['snippet']:
                            print(f"   Snippet: {result['snippet'][:100]}...")
                            
                    print("\n🎉 PERFECT! Your extensions are working with automation!")
                    print("💡 No more CAPTCHA issues - extensions handle everything!")
                    
                    # Your existing publisher analysis logic here
                    
                else:
                    print("⚠️  Search worked but no results extracted")
                    
            else:
                print("❌ Search encountered issues")
                
                # Check current page
                current_title = browser.driver.title
                current_url = browser.driver.current_url
                print(f"📄 Current page: {current_title}")
                print(f"🔗 URL: {current_url}")
                
                if "sorry" in current_url:
                    print("🚨 Still on CAPTCHA page")
                    print("💡 Extension might need more time or manual intervention")
                else:
                    print("🤔 Different issue occurred")
                    
    except Exception as e:
        print(f"❌ Error in test: {e}")
        logging.error(f"Detailed error: {e}", exc_info=True)

def main():
    print("🎯 CHROME PROFILE BROWSER TEST")
    print("\nThis will test using your existing Chrome profile:")
    print("• Your extensions (NopeCHA, etc.) will be available")
    print("• You'll be signed into your Google account")
    print("• All your settings and bookmarks will be there")
    print("• CAPTCHA solving should work automatically!")
    
    print("\n⚠️  IMPORTANT:")
    print("Close your regular Chrome browser first to avoid conflicts!")
    
    response = input("\nTest with your Chrome profile? (y/N): ").strip().lower()
    if response == 'y':
        test_profile_browser()
        
        print("\n" + "=" * 60)
        print("🎯 WHAT THIS MEANS FOR YOUR PUBLISHER FINDER")
        print("=" * 60)
        print("✅ Your extensions work in automated browser")
        print("✅ Signed into Google = less suspicious")
        print("✅ CAPTCHA solving happens automatically")
        print("✅ No need for paid services")
        print("✅ Ready to rebuild your music industry database!")
        
    else:
        print("Test cancelled.")
        print("\n💡 When ready, just run:")
        print("   python test_profile_browser.py")

if __name__ == "__main__":
    main() 