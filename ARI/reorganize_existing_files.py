#!/usr/bin/env python3
"""
Script to reorganize existing ARI project files into the new directory structure.
This will move files from the root directory to their appropriate locations.
"""

import os
import shutil
from pathlib import Path

def create_directories():
    """Create all necessary directories for the new structure."""
    directories = [
        "src/models",
        "src/api",
        "src/scrapers", 
        "src/database",
        "src/credit_extraction",
        "src/utils",
        "config",
        "scripts", 
        "data",
        "logs",
        "tests/unit",
        "tests/integration",
        "docs",
        "archives/old_scripts"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")


def move_files():
    """Move existing files to their new locations."""
    
    # Files to move to src/scrapers/
    scraper_files = [
        "nmf_scraper_SQL.py",
        "direct_spotify_scraper.py", 
        "playlist_manager.py",
        "weekly_scrape.py",
        "improved_search.py",
        "retry_failed_songs.py"
    ]
    
    # Files to move to src/database/
    database_files = [
        "setup_database.py",
        "fix_playlist_database.py"
    ]
    
    # Files to move to config/
    config_files = [
        "publisher_config.py"
    ]
    
    # Files to move to src/utils/
    utility_files = [
        "publisher_data.py"
    ]
    
    # Files to move to data/
    data_files = [
        "curated_playlists.txt",
        "test_query.sql",
        "music_industry.sqbpro"
    ]
    
    # Files to move to docs/
    doc_files = [
        "README_PLAYLIST_SCRAPER.md",
        "FREE_CAPTCHA_SETUP.md", 
        "CAPTCHA_SETUP.md"
    ]
    
    # Files to move to archives/
    archive_files = [
        "reorganize_project.py",  # The old reorganization script
        ".cache"
    ]
    
    # Mapping of files to their destination directories
    file_moves = {
        **{f: "src/scrapers/" for f in scraper_files},
        **{f: "src/database/" for f in database_files},
        **{f: "config/" for f in config_files},
        **{f: "src/utils/" for f in utility_files},
        **{f: "data/" for f in data_files},
        **{f: "docs/" for f in doc_files},
        **{f: "archives/old_scripts/" for f in archive_files}
    }
    
    moved_files = []
    skipped_files = []
    
    for filename, destination_dir in file_moves.items():
        source_path = Path(filename)
        dest_path = Path(destination_dir) / filename
        
        if source_path.exists():
            try:
                # Create destination directory if it doesn't exist
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                
                # Move the file
                shutil.move(str(source_path), str(dest_path))
                moved_files.append(f"{filename} → {destination_dir}")
                print(f"✅ Moved: {filename} → {destination_dir}")
            except Exception as e:
                print(f"❌ Error moving {filename}: {e}")
                skipped_files.append(filename)
        else:
            print(f"⚠️  File not found: {filename}")
            skipped_files.append(filename)
    
    return moved_files, skipped_files


def move_directories():
    """Move existing directories to appropriate locations."""
    directory_moves = {
        "chrome_profile_ari": "chrome_profiles/chrome_profile_ari",
        "publisher_env": "archives/publisher_env"
    }
    
    for source_dir, dest_dir in directory_moves.items():
        source_path = Path(source_dir)
        dest_path = Path(dest_dir)
        
        if source_path.exists():
            try:
                # Create parent directory
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                
                # Move directory
                if dest_path.exists():
                    shutil.rmtree(dest_path)
                shutil.move(str(source_path), str(dest_path))
                print(f"✅ Moved directory: {source_dir} → {dest_dir}")
            except Exception as e:
                print(f"❌ Error moving directory {source_dir}: {e}")
        else:
            print(f"⚠️  Directory not found: {source_dir}")


def create_init_files():
    """Create __init__.py files for Python packages."""
    init_locations = [
        "src/__init__.py",
        "src/models/__init__.py", 
        "src/api/__init__.py",
        "src/scrapers/__init__.py",
        "src/database/__init__.py",
        "src/credit_extraction/__init__.py",
        "src/utils/__init__.py"
    ]
    
    for init_file in init_locations:
        init_path = Path(init_file)
        if not init_path.exists():
            init_path.touch()
            print(f"✅ Created: {init_file}")


def clean_root_directory():
    """Remove unnecessary files from root directory."""
    files_to_remove = [
        ".DS_Store",
        "track_page.png"  # This seems like a temporary file
    ]
    
    for filename in files_to_remove:
        file_path = Path(filename)
        if file_path.exists():
            try:
                if file_path.is_file():
                    file_path.unlink()
                    print(f"✅ Removed: {filename}")
            except Exception as e:
                print(f"❌ Error removing {filename}: {e}")


def main():
    """Main reorganization function."""
    print("🚀 Starting ARI project reorganization...")
    print("=" * 50)
    
    # Get current working directory
    current_dir = Path.cwd()
    print(f"Working in: {current_dir}")
    
    # Ask for confirmation
    response = input("\n⚠️  This will move files around. Continue? (y/N): ")
    if response.lower() != 'y':
        print("❌ Reorganization cancelled.")
        return
    
    try:
        # Step 1: Create directory structure
        print("\n📁 Creating directory structure...")
        create_directories()
        
        # Step 2: Move files
        print("\n📄 Moving files...")
        moved_files, skipped_files = move_files()
        
        # Step 3: Move directories  
        print("\n📂 Moving directories...")
        move_directories()
        
        # Step 4: Create __init__.py files
        print("\n🐍 Creating Python package files...")
        create_init_files()
        
        # Step 5: Clean up root directory
        print("\n🧹 Cleaning up root directory...")
        clean_root_directory()
        
        # Summary
        print("\n" + "=" * 50)
        print("✅ Reorganization Complete!")
        print(f"📊 Moved {len(moved_files)} files")
        
        if skipped_files:
            print(f"⚠️  Skipped {len(skipped_files)} files: {', '.join(skipped_files)}")
        
        print("\n🎯 Next Steps:")
        print("1. Update import statements in moved files")
        print("2. Test the new main.py script: python scripts/main.py --help")
        print("3. Update any hardcoded paths in your scripts")
        print("4. Set up your .env file from config/env_example.txt")
        
    except Exception as e:
        print(f"❌ Error during reorganization: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main()) 