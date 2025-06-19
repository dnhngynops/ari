#!/usr/bin/env python3
"""
Test script for Spotify credit scraping using screenshot + Ollama LLaVA vision
This approach is free, local, and robust to HTML structure changes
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

def analyze_credits_with_ollama(screenshot_path):
    """Analyze credits screenshot using Ollama LLaVA"""
    try:
        # Read and encode the screenshot
        with open(screenshot_path, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')
        
        # Ollama API endpoint (default local)
        ollama_url = "http://localhost:11434/api/generate"
        
        prompt = """You are analyzing a Spotify song credits page screenshot. Please look carefully at the image and find the sections that say "Written by" and "Produced by".

Under "Written by" there will be one or more names of songwriters.
Under "Produced by" there will be one or more names of producers.

Please extract ONLY the actual person names that appear directly after these labels. Do not make up names or include any other text.

Return your response as a JSON object with this exact format:
{
  "writers": ["Name 1", "Name 2"],
  "producers": ["Name 3", "Name 4"]
}

If you cannot clearly see either section, use empty arrays for that section. Be very careful to only include names you can actually read in the image.

IMPORTANT: We are looking at a Taylor Swift song called "Anti-Hero" - please double-check that the names you extract make sense for this song."""

        payload = {
            "model": "llava:13b",  # Using the larger 13B model for better accuracy
            "prompt": prompt,
            "images": [base64_image],
            "stream": False,
            "format": "json"
        }
        
        print("🤖 Sending screenshot to Ollama LLaVA...")
        response = requests.post(ollama_url, json=payload, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get('response', '')
            
            print(f"🤖 LLaVA response: {response_text}")
            
            # Try to parse the JSON response
            try:
                # The response should already be JSON due to format parameter
                credits = json.loads(response_text)
                return credits
            except json.JSONDecodeError as e:
                print(f"❌ Failed to parse LLaVA JSON response: {e}")
                print(f"Raw response: {response_text}")
                
                # Try to extract JSON manually if format failed
                try:
                    if '{' in response_text and '}' in response_text:
                        start = response_text.find('{')
                        end = response_text.rfind('}') + 1
                        json_str = response_text[start:end]
                        credits = json.loads(json_str)
                        return credits
                except:
                    pass
                
                return None
        else:
            print(f"❌ Ollama API error: {response.status_code} - {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to Ollama. Make sure Ollama is running with: ollama serve")
        print("   And that LLaVA model is installed with: ollama pull llava:7b")
        return None
    except Exception as e:
        print(f"❌ LLaVA analysis failed: {e}")
        return None

def analyze_credits_with_ollama_custom_prompt(screenshot_path, custom_prompt):
    """Analyze credits screenshot using Ollama LLaVA with custom prompt"""
    try:
        # Read and encode the screenshot
        with open(screenshot_path, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')
        
        # Ollama API endpoint (default local)
        ollama_url = "http://localhost:11434/api/generate"
        
        payload = {
            "model": "llava:13b",  # Using the larger 13B model for better accuracy
            "prompt": custom_prompt,
            "images": [base64_image],
            "stream": False,
            "format": "json"
        }
        
        print("🤖 Sending screenshot to Ollama LLaVA...")
        response = requests.post(ollama_url, json=payload, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get('response', '')
            
            print(f"🤖 LLaVA response: {response_text}")
            
            # Try to parse the JSON response
            try:
                # The response should already be JSON due to format parameter
                credits = json.loads(response_text)
                return credits
            except json.JSONDecodeError as e:
                print(f"❌ Failed to parse LLaVA JSON response: {e}")
                print(f"Raw response: {response_text}")
                
                # Try to extract JSON manually if format failed
                try:
                    if '{' in response_text and '}' in response_text:
                        start = response_text.find('{')
                        end = response_text.rfind('}') + 1
                        json_str = response_text[start:end]
                        credits = json.loads(json_str)
                        return credits
                except:
                    pass
                
                return None
        else:
            print(f"❌ Ollama API error: {response.status_code} - {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to Ollama. Make sure Ollama is running with: ollama serve")
        print("   And that LLaVA model is installed with: ollama pull llava:13b")
        return None
    except Exception as e:
        print(f"❌ LLaVA analysis failed: {e}")
        return None

def check_ollama_setup():
    """Check if Ollama is running and LLaVA is available"""
    try:
        # Check if Ollama is running
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            llava_models = [m for m in models if 'llava' in m.get('name', '')]
            
            if llava_models:
                print(f"✅ Ollama is running with LLaVA models: {[m['name'] for m in llava_models]}")
                return True
            else:
                print("❌ Ollama is running but no LLaVA models found")
                print("   Install with: ollama pull llava:7b")
                return False
        else:
            print("❌ Ollama is not responding correctly")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Ollama is not running")
        print("   Start with: ollama serve")
        print("   Then install LLaVA with: ollama pull llava:7b")
        return False
    except Exception as e:
        print(f"❌ Error checking Ollama: {e}")
        return False

def test_spotify_credits_with_ollama():
    """Test Spotify credit scraping using screenshot + Ollama LLaVA vision"""
    
    print("=" * 60)
    print("🤖 Testing Spotify Credits with Ollama LLaVA")
    print("=" * 60)
    
    # Check Ollama setup first
    if not check_ollama_setup():
        print("\n📋 Setup Instructions:")
        print("1. Install Ollama: https://ollama.ai/download")
        print("2. Start Ollama: ollama serve")
        print("3. Install LLaVA: ollama pull llava:13b")
        print("4. Run this script again")
        return None
    
    # Test multiple songs for accuracy verification
    test_songs = [
        {"title": "Anti-Hero", "artist": "Taylor Swift"},
        {"title": "Flowers", "artist": "Miley Cyrus"},
        {"title": "As It Was", "artist": "Harry Styles"},
        {"title": "Heat Waves", "artist": "Glass Animals"},
        {"title": "Good 4 U", "artist": "Olivia Rodrigo"},
    ]
    
    searcher = SpotifySearcher()
    results = []
    
    for i, test_song in enumerate(test_songs, 1):
        print(f"\n{'='*60}")
        print(f"🎵 Test {i}/{len(test_songs)}: {test_song['title']} by {test_song['artist']}")
        print(f"{'='*60}")
        
        try:
            driver = searcher.get_driver()
            if not driver:
                print("❌ Failed to create driver")
                continue
            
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
                        screenshot_path = f"credits_{i}_{test_song['title'].replace(' ', '_')}.png"
                        driver.save_screenshot(screenshot_path)
                        print(f"📸 Saved credits screenshot: {screenshot_path}")
                        
                        # Update prompt with specific song info
                        updated_prompt = f"""You are analyzing a Spotify song credits page screenshot. 

Please look carefully at the image and identify sections related to songwriting credits and production credits. These sections might be labeled as:
- "Written by", "Writers", "Songwriters", or similar
- "Produced by", "Producers", "Production", or similar

Extract ALL the person names that appear under these credit sections. Look for individual names separated by commas or on separate lines.

Return your response as a JSON object with this exact format:
{{
  "writers": ["Name 1", "Name 2"],
  "producers": ["Name 3", "Name 4"]
}}

If you cannot find a particular section, use an empty array for that section. Be very careful to only include actual person names you can clearly read in the image.

Look for all visible text on the page that indicates credits - sometimes the layout may vary but the names should still be visible."""
                        
                        # Analyze with Ollama LLaVA
                        credits = analyze_credits_with_ollama_custom_prompt(screenshot_path, updated_prompt)
                        
                        if credits:
                            print(f"\n✅ SUCCESS! LLaVA extracted credits for {test_song['title']}:")
                            writers_str = ', '.join(credits.get('writers', [])) if credits.get('writers') else 'None found'
                            producers_str = ', '.join(credits.get('producers', [])) if credits.get('producers') else 'None found'
                            
                            print(f"   📝 WRITERS: {writers_str}")
                            print(f"   🎵 PRODUCERS: {producers_str}")
                            
                            results.append({
                                'song': test_song,
                                'credits': credits,
                                'success': True
                            })
                        else:
                            print(f"❌ LLaVA analysis failed for {test_song['title']}")
                            results.append({
                                'song': test_song,
                                'credits': None,
                                'success': False
                            })
                    else:
                        print("❌ 'View credits' option not found")
                        results.append({'song': test_song, 'credits': None, 'success': False})
                else:
                    print("❌ More button not found")
                    results.append({'song': test_song, 'credits': None, 'success': False})
            else:
                print("❌ No track found")
                results.append({'song': test_song, 'credits': None, 'success': False})
                
        except Exception as e:
            print(f"❌ ERROR: {e}")
            results.append({'song': test_song, 'credits': None, 'success': False})
        
        # Small delay between songs
        time.sleep(2)
    
    # Close browser after all tests
    try:
        searcher.close()
    except:
        pass
    
    # Print summary
    print(f"\n{'='*60}")
    print("📊 VISION CREDIT EXTRACTION SUMMARY")
    print(f"{'='*60}")
    
    successful = sum(1 for r in results if r['success'])
    total = len(results)
    
    print(f"✅ Success Rate: {successful}/{total} ({successful/total*100:.1f}%)")
    
    for result in results:
        song = result['song']
        if result['success']:
            writers = ', '.join(result['credits'].get('writers', [])) if result['credits'].get('writers') else 'None'
            producers = ', '.join(result['credits'].get('producers', [])) if result['credits'].get('producers') else 'None'
            print(f"\n🎵 {song['title']} by {song['artist']}")
            print(f"   📝 Writers: {writers}")
            print(f"   🎵 Producers: {producers}")
        else:
            print(f"\n❌ {song['title']} by {song['artist']} - Failed")
    
    return results

if __name__ == "__main__":
    test_spotify_credits_with_ollama() 