#!/usr/bin/env python3
"""
Chartmetric Connection Tester
Test and validate Chartmetric API credentials
"""

import os
import sys
import requests
import json
from dotenv import load_dotenv

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# Load environment variables
load_dotenv(os.path.join(project_root, '.env'))

def test_chartmetric_token(refresh_token=None):
    """Test Chartmetric API connection with given or environment token"""
    
    print("🚀 CHARTMETRIC API CONNECTION TEST")
    print("=" * 50)
    
    # Use provided token or get from environment
    token = refresh_token or os.getenv('CHARTMETRIC_REFRESH_TOKEN')
    
    if not token or token.strip() == '':
        print("❌ No refresh token provided")
        print("📝 Please set CHARTMETRIC_REFRESH_TOKEN in your .env file")
        return False
    
    print(f"🔑 Testing token: {token[:20]}..." if len(token) > 20 else f"🔑 Testing token: {token}")
    print(f"📏 Token length: {len(token)} characters")
    
    # Step 1: Try to get access token
    print("\n📡 Step 1: Getting access token...")
    
    url = "https://api.chartmetric.com/api/token"
    payload = {"refreshtoken": token}
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        print(f"📊 Response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            access_token = data.get("token")
            expires_in = data.get("expires_in", "unknown")
            
            print(f"✅ SUCCESS! Got access token")
            print(f"🕒 Expires in: {expires_in} seconds")
            
            # Step 2: Test API call with access token
            print("\n📡 Step 2: Testing API call...")
            
            test_url = "https://api.chartmetric.com/api/search"
            test_params = {"q": "Taylor Swift", "type": "artists", "limit": 1}
            test_headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            }
            
            test_response = requests.get(test_url, headers=test_headers, params=test_params, timeout=30)
            
            if test_response.status_code == 200:
                test_data = test_response.json()
                if test_data.get("obj") and test_data["obj"].get("artists"):
                    artist = test_data["obj"]["artists"][0]
                    print(f"✅ API call successful!")
                    print(f"🎤 Found artist: {artist.get('name', 'Unknown')}")
                    print(f"🆔 Chartmetric ID: {artist.get('id', 'Unknown')}")
                    print(f"✅ Chartmetric API is fully working!")
                    return True
                else:
                    print("⚠️  API call returned unexpected format")
                    print(f"Response: {test_data}")
            else:
                print(f"❌ API call failed: {test_response.status_code}")
                print(f"Response: {test_response.text}")
        
        elif response.status_code == 401:
            print("❌ UNAUTHORIZED - Invalid refresh token")
            print("💡 Check your Chartmetric dashboard for the correct refresh token")
            
        elif response.status_code == 403:
            print("❌ FORBIDDEN - Account may not have API access")
            print("💡 Verify your Chartmetric subscription includes API access")
            
        else:
            print(f"❌ Unexpected status code: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
    
    return False

def interactive_token_test():
    """Interactive token testing"""
    
    print("🔧 INTERACTIVE CHARTMETRIC TOKEN TESTING")
    print("=" * 50)
    
    # First try environment token
    print("🔍 Checking environment token...")
    if test_chartmetric_token():
        return
    
    # Ask user to input token manually
    print("\n📝 Please paste your Chartmetric refresh token:")
    print("(You can find this in your Chartmetric dashboard under API settings)")
    
    token = input("Refresh Token: ").strip()
    
    if token:
        print(f"\n🧪 Testing provided token...")
        test_chartmetric_token(token)
        
        # If successful, offer to save it
        save = input("\n💾 Save this token to .env file? (y/n): ").lower()
        if save == 'y':
            try:
                # Update .env file
                env_path = os.path.join(project_root, '.env')
                
                # Read current .env
                with open(env_path, 'r') as f:
                    content = f.read()
                
                # Replace or add CHARTMETRIC_REFRESH_TOKEN
                lines = content.split('\n')
                updated = False
                
                for i, line in enumerate(lines):
                    if line.startswith('CHARTMETRIC_REFRESH_TOKEN='):
                        lines[i] = f'CHARTMETRIC_REFRESH_TOKEN={token}'
                        updated = True
                        break
                
                if not updated:
                    lines.append(f'CHARTMETRIC_REFRESH_TOKEN={token}')
                
                # Write back to .env
                with open(env_path, 'w') as f:
                    f.write('\n'.join(lines))
                
                print("✅ Token saved to .env file!")
                
            except Exception as e:
                print(f"❌ Error saving token: {e}")
                print(f"💡 Manually add this line to your .env file:")
                print(f"CHARTMETRIC_REFRESH_TOKEN={token}")
    else:
        print("❌ No token provided")

if __name__ == "__main__":
    interactive_token_test() 