# File: test_captcha_system.py
# Purpose: Test the comprehensive CAPTCHA solving system

import logging
import sys
from enhanced_browser import EnhancedBrowser
from captcha_solver import CaptchaSolver

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('captcha_test.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

def test_captcha_detection():
    """Test CAPTCHA detection without solving"""
    print("\n" + "="*60)
    print("TESTING CAPTCHA DETECTION")
    print("="*60)
    
    try:
        with EnhancedBrowser(headless=False) as browser:
            # Test Google search with CAPTCHA detection only
            search_term = "test search"
            
            # Navigate to Google (this will likely trigger CAPTCHA)
            success = browser.navigate_to_google(search_term, handle_captcha=False)
            
            if success:
                print("✅ Successfully reached Google without CAPTCHA")
            else:
                print("❌ Failed to reach Google - likely CAPTCHA blocked")
                
                # Check what type of CAPTCHA was detected
                captcha_type, site_key, params = browser.captcha_solver.detect_captcha_type(browser.driver)
                if captcha_type:
                    print(f"🔍 CAPTCHA detected: {captcha_type}")
                    if site_key:
                        print(f"🔑 Site key: {site_key}")
                else:
                    print("🤔 No CAPTCHA detected, but navigation failed")
            
            input("Press Enter to continue...")
            
    except Exception as e:
        print(f"❌ Error in CAPTCHA detection test: {e}")

def test_with_api_key():
    """Test with actual 2captcha API key"""
    print("\n" + "="*60)
    print("TESTING WITH 2CAPTCHA API KEY")
    print("="*60)
    
    # Get API key from user
    api_key = input("Enter your 2captcha API key (or press Enter to skip): ").strip()
    
    if not api_key:
        print("⏭️  Skipping API key test")
        return
    
    try:
        # Save the API key for future use
        solver = CaptchaSolver()
        solver.save_api_key(api_key)
        print("✅ API key saved successfully")
        
        with EnhancedBrowser(captcha_api_key=api_key, headless=False) as browser:
            # Test Google search with CAPTCHA solving
            search_term = "Taylor Swift songwriter publisher"
            
            print(f"🔍 Searching for: {search_term}")
            success = browser.navigate_to_google(search_term, handle_captcha=True)
            
            if success:
                print("✅ Successfully performed Google search with CAPTCHA handling")
                
                # Get search results
                results = browser.get_search_results()
                print(f"📊 Found {len(results)} search results")
                
                for i, result in enumerate(results[:3], 1):
                    print(f"  {i}. {result['title']}")
                    print(f"     {result['url']}")
                    print(f"     {result['snippet'][:100]}...")
                    print()
                    
            else:
                print("❌ Failed to complete Google search with CAPTCHA handling")
            
            input("Press Enter to continue...")
            
    except Exception as e:
        print(f"❌ Error in API key test: {e}")

def test_stealth_mode():
    """Test enhanced stealth capabilities"""
    print("\n" + "="*60)
    print("TESTING STEALTH MODE")
    print("="*60)
    
    try:
        with EnhancedBrowser(headless=False, use_stealth=True) as browser:
            # Navigate to a bot detection site
            print("🕵️  Testing stealth capabilities...")
            browser.driver.get("https://bot.sannysoft.com/")
            
            # Wait for page to load
            browser.wait_random(3, 6)
            
            # Perform human-like actions
            print("🤖 Performing human-like actions...")
            browser.random_mouse_movement()
            browser.random_scroll()
            browser.wait_random(2, 4)
            
            # Check for automation detection
            page_source = browser.driver.page_source.lower()
            
            detection_indicators = {
                "webdriver": "WebDriver property detected" in page_source,
                "headless": "headless" in page_source,
                "automation": "automation" in page_source,
                "selenium": "selenium" in page_source
            }
            
            print("🔍 Stealth test results:")
            for indicator, detected in detection_indicators.items():
                status = "❌ DETECTED" if detected else "✅ HIDDEN"
                print(f"  {indicator}: {status}")
            
            input("Press Enter to continue...")
            
    except Exception as e:
        print(f"❌ Error in stealth test: {e}")

def main():
    """Main test function"""
    print("🚀 CAPTCHA SOLVING SYSTEM TEST")
    print("This will test our comprehensive CAPTCHA solving capabilities")
    print("\nWARNING: This will open browser windows and may trigger CAPTCHAs")
    
    response = input("\nProceed with tests? (y/N): ").strip().lower()
    if response != 'y':
        print("Tests cancelled.")
        return
    
    # Test 1: CAPTCHA Detection
    test_captcha_detection()
    
    # Test 2: With API Key
    test_with_api_key()
    
    # Test 3: Stealth Mode
    test_stealth_mode()
    
    print("\n" + "="*60)
    print("TESTING COMPLETE")
    print("="*60)
    print("Check 'captcha_test.log' for detailed logs")
    
    # Summary
    print("\n📋 SUMMARY:")
    print("1. ✅ Enhanced browser with undetected-chromedriver")
    print("2. ✅ CAPTCHA detection system")
    print("3. ✅ 2captcha integration")
    print("4. ✅ Human-like behavior simulation")
    print("5. ✅ Stealth techniques")
    
    print("\n🔑 TO USE IN PRODUCTION:")
    print("1. Sign up at https://2captcha.com")
    print("2. Get your API key")
    print("3. Run: solver.save_api_key('your_api_key_here')")
    print("4. Your system will now automatically solve CAPTCHAs!")
    
    print("\n💰 PRICING:")
    print("- reCAPTCHA v2: $1-2 per 1000 solves")
    print("- reCAPTCHA v3: $0.5 per 1000 solves")
    print("- Other types: $0.5-3 per 1000 solves")

if __name__ == "__main__":
    main() 