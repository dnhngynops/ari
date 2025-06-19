#!/usr/bin/env python3
"""
Quick test for individual credit screenshot analysis
"""

import base64
import requests
import json

def test_individual_screenshot(screenshot_path):
    """Test analyzing a specific screenshot"""
    
    improved_prompt = """You are analyzing a Spotify song credits page screenshot. 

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

    try:
        # Read and encode the screenshot
        with open(screenshot_path, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')
        
        ollama_url = "http://localhost:11434/api/generate"
        
        payload = {
            "model": "llava:13b",
            "prompt": improved_prompt,
            "images": [base64_image],
            "stream": False,
            "format": "json"
        }
        
        print(f"🤖 Testing screenshot: {screenshot_path}")
        response = requests.post(ollama_url, json=payload, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get('response', '')
            
            print(f"🤖 LLaVA response: {response_text}")
            
            try:
                credits = json.loads(response_text)
                return credits
            except json.JSONDecodeError as e:
                print(f"❌ JSON parse error: {e}")
                return None
        else:
            print(f"❌ API error: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

if __name__ == "__main__":
    # Test the original working screenshot first
    print("Testing original Anti-Hero screenshot:")
    result_orig = test_individual_screenshot("credits_for_ollama_analysis.png")
    if result_orig:
        print(f"✅ Writers: {result_orig.get('writers', [])}")
        print(f"✅ Producers: {result_orig.get('producers', [])}")
    
    print("\n" + "="*50)
    
    # Test the Harry Styles screenshot that returned empty
    result = test_individual_screenshot("credits_3_As_It_Was.png")
    if result:
        print(f"✅ Writers: {result.get('writers', [])}")
        print(f"✅ Producers: {result.get('producers', [])}")
    
    print("\n" + "="*50)
    
    # Test the Heat Waves screenshot too
    result2 = test_individual_screenshot("credits_4_Heat_Waves.png")
    if result2:
        print(f"✅ Writers: {result2.get('writers', [])}")
        print(f"✅ Producers: {result2.get('producers', [])}") 