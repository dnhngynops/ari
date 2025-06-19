#!/usr/bin/env python3
"""
Spotify Credit Extractor using Vision (Ollama LLaVA)
This module provides vision-based credit extraction that's robust to HTML structure changes
"""

import base64
import requests
import json
import time
import logging
from selenium.webdriver.common.by import By

logger = logging.getLogger(__name__)

class SpotifyCreditExtractorVision:
    """Vision-based Spotify credit extractor using Ollama LLaVA"""
    
    def __init__(self, ollama_url="http://localhost:11434/api/generate", model="llava:13b"):
        self.ollama_url = ollama_url
        self.model = model
        self.prompt = """You are analyzing a Spotify song credits page screenshot. 

Please look carefully at the image and identify sections related to songwriting credits and production credits. These sections might be labeled as:
- "Written by", "Writers", "Songwriters", or similar
- "Produced by", "Producers", "Production", or similar

Extract ALL the person names that appear under these credit sections. Look for individual names separated by commas or on separate lines.

Return your response as a JSON object with this exact format:
{
  "writers": ["Name 1", "Name 2"],
  "producers": ["Name 3", "Name 4"]
}

If you cannot find a particular section, use an empty array for that section. Be very careful to only include actual person names you can clearly read in the image.

Look for all visible text on the page that indicates credits - sometimes the layout may vary but the names should still be visible."""

    def check_ollama_availability(self):
        """Check if Ollama is running and LLaVA model is available"""
        try:
            response = requests.get(f"{self.ollama_url.replace('/api/generate', '/api/tags')}", timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                llava_models = [m for m in models if 'llava' in m.get('name', '')]
                return len(llava_models) > 0
            return False
        except:
            return False

    def analyze_credits_screenshot(self, screenshot_path):
        """Analyze credits from screenshot using Ollama LLaVA"""
        try:
            # Read and encode the screenshot
            with open(screenshot_path, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')
            
            payload = {
                "model": self.model,
                "prompt": self.prompt,
                "images": [base64_image],
                "stream": False,
                "format": "json"
            }
            
            logger.info("🤖 Analyzing credits with Ollama LLaVA...")
            response = requests.post(self.ollama_url, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                response_text = result.get('response', '')
                
                # Try to parse the JSON response
                try:
                    credits = json.loads(response_text)
                    return credits
                except json.JSONDecodeError:
                    # Try to extract JSON manually if format failed
                    if '{' in response_text and '}' in response_text:
                        start = response_text.find('{')
                        end = response_text.rfind('}') + 1
                        json_str = response_text[start:end]
                        try:
                            credits = json.loads(json_str)
                            return credits
                        except:
                            pass
                    
                    logger.warning(f"Failed to parse LLaVA response: {response_text}")
                    return None
            else:
                logger.error(f"Ollama API error: {response.status_code}")
                return None
                
        except requests.exceptions.ConnectionError:
            logger.error("Could not connect to Ollama. Make sure it's running with: ollama serve")
            return None
        except Exception as e:
            logger.error(f"LLaVA analysis failed: {e}")
            return None

    def extract_credits_from_track_page(self, driver, track_url):
        """Extract credits from a Spotify track page using vision"""
        try:
            logger.info(f"🎵 Extracting credits from: {track_url}")
            
            # Navigate to track page
            driver.get(track_url)
            time.sleep(3)
            
            # Find and click more button
            more_button = driver.find_elements(By.CSS_SELECTOR, "button[data-testid='more-button']")
            if not more_button:
                logger.warning("More button not found")
                return None
            
            logger.info("✅ Found more button, clicking...")
            driver.execute_script("arguments[0].click();", more_button[0])
            time.sleep(2)
            
            # Look for "View credits" option
            credits_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'View credits')]")
            if not credits_elements:
                logger.warning("'View credits' option not found")
                return None
            
            # Click the first visible and enabled credits element
            for elem in credits_elements:
                if elem.is_displayed() and elem.is_enabled():
                    logger.info("✅ Found 'View credits' option, clicking...")
                    driver.execute_script("arguments[0].click();", elem)
                    time.sleep(3)
                    break
            else:
                logger.warning("No clickable 'View credits' element found")
                return None
            
            # Take screenshot of credits page
            screenshot_path = f"temp_credits_{int(time.time())}.png"
            driver.save_screenshot(screenshot_path)
            logger.info(f"📸 Saved credits screenshot: {screenshot_path}")
            
            # Analyze with Ollama LLaVA
            credits = self.analyze_credits_screenshot(screenshot_path)
            
            # Clean up screenshot
            try:
                import os
                os.remove(screenshot_path)
            except:
                pass
            
            if credits:
                writers_str = ', '.join(credits.get('writers', [])) if credits.get('writers') else 'Information not available'
                producers_str = ', '.join(credits.get('producers', [])) if credits.get('producers') else 'Information not available'
                
                logger.info(f"✅ Extracted credits - Writers: {writers_str}, Producers: {producers_str}")
                
                return {
                    'writers': writers_str,
                    'producers': producers_str,
                    'source': 'spotify_vision'
                }
            else:
                logger.warning("Failed to analyze credits from screenshot")
                return None
                
        except Exception as e:
            logger.error(f"Error extracting credits: {e}")
            return None

def get_spotify_credits_vision(driver, track_url):
    """
    Main function to extract Spotify credits using vision approach
    
    Args:
        driver: Selenium WebDriver instance
        track_url: Spotify track URL
        
    Returns:
        dict: {'writers': str, 'producers': str, 'source': str} or None
    """
    extractor = SpotifyCreditExtractorVision()
    
    # Check if Ollama is available
    if not extractor.check_ollama_availability():
        logger.error("Ollama LLaVA not available. Please ensure Ollama is running and LLaVA model is installed.")
        return None
    
    return extractor.extract_credits_from_track_page(driver, track_url) 