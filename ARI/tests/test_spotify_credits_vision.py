#!/usr/bin/env python3
"""
Test script for Spotify credit scraping using screenshot + LLM vision
This approach is more robust to HTML structure changes
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scrapers.playlist_scraper_v4_timeseries import SpotifySearcher
import logging
import time
from selenium.webdriver.common.by import By
import base64
import requests
import json

# Configure logging for debugging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def analyze_credits_with_llm(screenshot_path):
    """Analyze credits screenshot using OpenAI Vision API"""
    try:
        # Read and encode the screenshot
        with open(screenshot_path, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')
        
        # You would need to set your OpenAI API key
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            print("❌ No OPENAI_API_KEY found in environment")
            return None
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        payload = {
            "model": "gpt-4-vision-preview",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": """Please analyze this Spotify credits page screenshot and extract the songwriter/writer and producer information. 

Return your response as a JSON object with this exact format:
{
  "writers": ["Name 1", "Name 2"],
  "producers": ["Name 3", "Name 4"]
}

If no writers or producers are found, use empty arrays. Only include actual person names, not labels like "Written by" or "Produced by"."""
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            "max_tokens": 300
        }
        
        response = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content']
            
            # Try to parse the JSON response
            try:
                # Extract JSON from the response (might have markdown formatting)
                if '```json' in content:
                    json_str = content.split('```json')[1].split('```')[0].strip()
                elif '```' in content:
                    json_str = content.split('```')[1].split('```')[0].strip()
                else:
                    json_str = content.strip()
                
                credits = json.loads(json_str)
                return credits
            except json.JSONDecodeError as e:
                print(f"❌ Failed to parse LLM JSON response: {e}")
                print(f"Raw response: {content}")
                return None
        else:
            print(f"❌ OpenAI API error: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ LLM analysis failed: {e}")
        return None

def test_spotify_credits_with_vision():
    """Test Spotify credit scraping using screenshot + LLM vision"""
    
    searcher = SpotifySearcher()
    
    # Test song
    test_song = {
        'title': "Anti-Hero",
        'artist': "Taylor Swift"
    }
    
    print("=" * 60)
    print(f"🎵 Testing Spotify Credits with Vision for: {test_song['title']} by {test_song['artist']}")
    print("=" * 60)
    
    try:
        driver = searcher.get_driver()
        if not driver:
            print("❌ Failed to create driver")
            return
        
        # Navigate to track page
        search_query = f"{test_song['title']} {test_song['artist']}".replace(" ", "%20")
        search_url = f"https://open.spotify.com/search/{search_query}"
        
        print(f"🌐 Opening: {search_url}")
        driver.get(search_url)
        time.sleep(3)
        
        # Find and click track
        track_elements = driver.find_elements(By.CSS_SELECTOR, "a[href*='/track/']")
        if track_elements:
            track_link = track_elements[0].get_attribute('href')
            print(f"🎵 Opening track: {track_link}")
            driver.get(track_link)
            time.sleep(3)
            
            # Find and click more button
            more_button = driver.find_elements(By.CSS_SELECTOR, "button[data-testid='more-button']")
            if more_button:
                print("✅ Found more button, clicking...")
                driver.execute_script("arguments[0].click();", more_button[0])
                time.sleep(2)
                
                # Look for "View credits" option
                credits_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'View credits')]")
                if credits_elements:
                    for elem in credits_elements:
                        if elem.is_displayed() and elem.is_enabled():
                            print("✅ Found 'View credits' option, clicking...")
                            driver.execute_script("arguments[0].click();", elem)
                            time.sleep(3)
                            break
                    
                    # Take screenshot of credits page
                    screenshot_path = "credits_for_llm_analysis.png"
                    driver.save_screenshot(screenshot_path)
                    print(f"📸 Saved credits screenshot: {screenshot_path}")
                    
                    # Analyze with LLM
                    print("🤖 Analyzing screenshot with LLM...")
                    credits = analyze_credits_with_llm(screenshot_path)
                    
                    if credits:
                        print("\n✅ SUCCESS! LLM extracted credits:")
                        if credits.get('writers'):
                            writers_str = ', '.join(credits['writers'])
                            print(f"   📝 WRITERS: {writers_str}")
                        else:
                            print("   📝 WRITERS: None found")
                            
                        if credits.get('producers'):
                            producers_str = ', '.join(credits['producers'])
                            print(f"   🎵 PRODUCERS: {producers_str}")
                        else:
                            print("   🎵 PRODUCERS: None found")
                        
                        return {
                            'writers': ', '.join(credits.get('writers', [])) if credits.get('writers') else 'Information not available',
                            'producers': ', '.join(credits.get('producers', [])) if credits.get('producers') else 'Information not available',
                            'source': 'spotify_vision'
                        }
                    else:
                        print("❌ LLM analysis failed")
                        return None
                else:
                    print("❌ 'View credits' option not found")
            else:
                print("❌ More button not found")
        else:
            print("❌ No track found")
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        try:
            searcher.close()
        except:
            pass
    
    return None

if __name__ == "__main__":
    test_spotify_credits_with_vision() 