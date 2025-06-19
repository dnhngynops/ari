#!/usr/bin/env python3
"""
Debug Chrome Connection Issues
Step-by-step debugging to fix the connection problem
"""

import sys
import time
import psutil
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

def kill_all_chrome():
    """Kill ALL Chrome processes"""
    print("🔧 Killing ALL Chrome processes...")
    killed = 0
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            if proc.info['name'] and 'chrome' in proc.info['name'].lower():
                print(f"   Killing: {proc.info['pid']} ({proc.info['name']})")
                proc.kill()
                killed += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    print(f"🔧 Killed {killed} Chrome processes")
    if killed > 0:
        print("⏳ Waiting 5 seconds for cleanup...")
        time.sleep(5)

def test_minimal_chrome():
    """Test the most minimal Chrome setup possible"""
    print("\n🧪 TEST 1: Minimal Chrome (no profile)")
    print("-" * 40)
    
    try:
        import undetected_chromedriver as uc
        
        # Most minimal options possible
        options = uc.ChromeOptions()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        print("🔧 Creating minimal Chrome driver...")
        driver = uc.Chrome(options=options, version_main=None)
        
        print("✅ Driver created!")
        print("🌐 Testing navigation...")
        
        driver.get("https://www.google.com")
        time.sleep(3)
        
        print(f"📍 Current URL: {driver.current_url}")
        
        if "google.com" in driver.current_url:
            print("✅ Navigation works!")
            driver.quit()
            return True
        else:
            print("❌ Navigation failed")
            driver.quit()
            return False
            
    except Exception as e:
        print(f"❌ Minimal Chrome failed: {e}")
        return False

def test_system_profile_careful():
    """Test system profile with careful setup"""
    print("\n🧪 TEST 2: System Profile (Careful)")
    print("-" * 40)
    
    try:
        import undetected_chromedriver as uc
        
        # System Chrome profile path
        profile_path = Path("~/Library/Application Support/Google/Chrome").expanduser()
        
        if not profile_path.exists():
            print("❌ System Chrome profile not found")
            return False
        
        print(f"📁 Using profile: {profile_path}")
        
        # Careful options
        options = uc.ChromeOptions()
        options.add_argument(f"--user-data-dir={profile_path}")
        options.add_argument("--profile-directory=Default")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--no-first-run")
        
        # Use a very specific port to avoid conflicts
        import random
        port = random.randint(9500, 9600)
        options.add_argument(f"--remote-debugging-port={port}")
        
        print(f"🔧 Creating Chrome with system profile (port {port})...")
        driver = uc.Chrome(options=options, version_main=None)
        
        print("✅ Driver created!")
        print("🌐 Testing navigation...")
        
        driver.get("https://www.google.com")
        time.sleep(4)
        
        print(f"📍 Current URL: {driver.current_url}")
        
        # Check for login
        page_source = driver.page_source.lower()
        if "sign in" not in page_source and len(page_source) > 1000:
            print("✅ Appears to be logged into Google!")
        else:
            print("❌ Not logged into Google")
        
        driver.quit()
        return True
        
    except Exception as e:
        print(f"❌ System profile test failed: {e}")
        return False

def test_project_profile():
    """Test project profile"""
    print("\n🧪 TEST 3: Project Profile")
    print("-" * 40)
    
    try:
        import undetected_chromedriver as uc
        
        # Project profile path
        profile_path = project_root / "chrome_profiles" / "chrome_profile_ari"
        
        if not profile_path.exists():
            print("❌ Project Chrome profile not found")
            return False
        
        print(f"📁 Using profile: {profile_path}")
        
        options = uc.ChromeOptions()
        options.add_argument(f"--user-data-dir={profile_path}")
        options.add_argument("--profile-directory=Default")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        # Different port
        import random
        port = random.randint(9700, 9800)
        options.add_argument(f"--remote-debugging-port={port}")
        
        print(f"🔧 Creating Chrome with project profile (port {port})...")
        driver = uc.Chrome(options=options, version_main=None)
        
        print("✅ Driver created!")
        print("🌐 Testing navigation...")
        
        driver.get("https://www.google.com")
        time.sleep(4)
        
        print(f"📍 Current URL: {driver.current_url}")
        
        driver.quit()
        return True
        
    except Exception as e:
        print(f"❌ Project profile test failed: {e}")
        return False

def main():
    print("🔧 CHROME CONNECTION DEBUGGER")
    print("🎯 Finding out why Chrome driver can't connect")
    print("=" * 60)
    
    # Step 1: Clean slate
    kill_all_chrome()
    
    # Step 2: Test minimal Chrome
    minimal_works = test_minimal_chrome()
    
    # Step 3: Test system profile
    system_works = test_system_profile_careful()
    
    # Step 4: Test project profile  
    project_works = test_project_profile()
    
    # Results
    print("\n" + "=" * 60)
    print("🎯 DEBUG RESULTS")
    print("=" * 60)
    
    print(f"✅ Minimal Chrome (no profile): {'WORKS' if minimal_works else 'FAILS'}")
    print(f"✅ System Profile: {'WORKS' if system_works else 'FAILS'}")
    print(f"✅ Project Profile: {'WORKS' if project_works else 'FAILS'}")
    
    if minimal_works and system_works:
        print("\n🎉 SOLUTION: System profile works!")
        print("💡 Use ChromeDriverManager(use_project_profile=False)")
    elif minimal_works and not system_works:
        print("\n💡 ISSUE: Profile conflict")
        print("🔧 Try closing all Chrome windows first")
    elif not minimal_works:
        print("\n❌ ISSUE: Basic Chrome driver broken")
        print("🔧 May need to reinstall undetected_chromedriver")
    
    return minimal_works or system_works or project_works

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 