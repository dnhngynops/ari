#!/usr/bin/env python3
"""
Helper script to run individual scripts from the new structure.
This allows you to run your scripts while we work on updating their imports.
"""

import sys
import subprocess
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

def main():
    if len(sys.argv) < 2:
        print("Usage: python run_script.py <script_name>")
        print("\nAvailable scripts:")
        print("  scrapers/nmf_scraper_SQL.py")
        print("  scrapers/playlist_manager.py")
        print("  scrapers/direct_spotify_scraper.py")
        print("  database/setup_database.py")
        print("  database/database_query.py")
        return
    
    script_path = sys.argv[1]
    script_file = project_root / "src" / script_path
    
    if not script_file.exists():
        print(f"❌ Script not found: {script_file}")
        return
    
    print(f"🚀 Running: {script_path}")
    
    # Set PYTHONPATH and run the script
    env = {
        "PYTHONPATH": f"{project_root}:{project_root}/src",
        **dict(subprocess.os.environ)
    }
    
    result = subprocess.run([sys.executable, str(script_file)] + sys.argv[2:], 
                          env=env, 
                          cwd=project_root)
    
    return result.returncode

if __name__ == "__main__":
    sys.exit(main()) 