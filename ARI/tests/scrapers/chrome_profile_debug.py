#!/usr/bin/env python3
"""
Chrome Profile Debug Script
Let's figure out why your Google login isn't working
"""

import os
import sys
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

def check_chrome_profiles():
    """Check all possible Chrome profile locations"""
    print("🔍 CHROME PROFILE DETECTIVE")
    print("=" * 50)
    
    # Check project profile
    project_profile = project_root / "chrome_profiles" / "chrome_profile_ari"
    print(f"\n📁 Project Profile: {project_profile}")
    print(f"   Exists: {'✅ YES' if project_profile.exists() else '❌ NO'}")
    
    if project_profile.exists():
        # Check what's in the project profile
        files = list(project_profile.iterdir())
        print(f"   Files: {len(files)} items")
        for file in files[:10]:  # Show first 10
            print(f"     - {file.name}")
        
        # Check for Google login indicators
        preferences_file = project_profile / "Default" / "Preferences"
        if preferences_file.exists():
            print("   ✅ Has Preferences file")
            # Check if it mentions Google accounts
            try:
                content = preferences_file.read_text()
                if "google" in content.lower():
                    print("   ✅ Contains Google references")
                else:
                    print("   ❌ No Google references found")
            except:
                print("   ⚠️  Could not read Preferences")
        else:
            print("   ❌ No Preferences file")
    
    # Check system Chrome profiles
    print(f"\n📁 System Chrome Profiles:")
    
    possible_paths = [
        "~/Library/Application Support/Google/Chrome",
        "~/Library/Application Support/Google/Chrome Beta",
        "~/Library/Application Support/Google/Chrome Dev",
    ]
    
    for path_str in possible_paths:
        path = Path(path_str).expanduser()
        print(f"\n   {path_str}")
        print(f"   Exists: {'✅ YES' if path.exists() else '❌ NO'}")
        
        if path.exists():
            # Check profiles in this Chrome installation
            profiles = []
            for item in path.iterdir():
                if item.is_dir() and (item.name == "Default" or item.name.startswith("Profile")):
                    profiles.append(item.name)
            
            print(f"   Profiles found: {profiles}")
            
            # Check Default profile for Google login
            default_profile = path / "Default"
            if default_profile.exists():
                preferences = default_profile / "Preferences"
                if preferences.exists():
                    try:
                        content = preferences.read_text()
                        if "accounts.google.com" in content:
                            print("   ✅ DEFAULT profile has Google account data!")
                        else:
                            print("   ❌ Default profile has no Google accounts")
                    except:
                        print("   ⚠️  Could not check Default profile")

def test_which_profile_has_google():
    """Test which Chrome profile actually has your Google login"""
    print(f"\n🎯 TESTING WHICH PROFILE HAS YOUR GOOGLE LOGIN")
    print("=" * 50)
    
    from core.utils.chrome_driver_manager import ChromeDriverManager
    
    # Test 1: Project profile
    print(f"\n🧪 TEST 1: Project profile")
    manager1 = ChromeDriverManager(use_project_profile=True)
    profile_path1 = manager1.find_chrome_profile_path()
    print(f"   Will use: {profile_path1}")
    
    # Test 2: System profile
    print(f"\n🧪 TEST 2: System profile") 
    manager2 = ChromeDriverManager(use_project_profile=False)
    profile_path2 = manager2.find_chrome_profile_path()
    print(f"   Will use: {profile_path2}")
    
    return profile_path1, profile_path2

def main():
    print("🕵️ CHROME PROFILE DETECTIVE")
    print("🎯 Goal: Find out why Google login isn't working")
    print("=" * 60)
    
    # Step 1: Check all profiles
    check_chrome_profiles()
    
    # Step 2: Test which our code would use
    profile1, profile2 = test_which_profile_has_google()
    
    # Step 3: Recommendations
    print(f"\n💡 RECOMMENDATIONS")
    print("=" * 30)
    
    print(f"🎯 Your regular Chrome probably has Google login in:")
    print(f"   ~/Library/Application Support/Google/Chrome/Default")
    print(f"")
    print(f"🎯 Our project profile is:")
    print(f"   {project_root}/chrome_profiles/chrome_profile_ari")
    print(f"")
    print(f"💡 SOLUTION OPTIONS:")
    print(f"   A) Use your main Chrome profile (has Google login)")
    print(f"   B) Login to Google in the project profile")
    print(f"   C) Copy login data from main profile to project profile")
    
if __name__ == "__main__":
    main() 