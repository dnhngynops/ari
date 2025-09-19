#!/usr/bin/env python3
"""
Complete Pipeline Runner
Executes the entire music industry analysis pipeline from Phase 1 to Phase 4

This streamlined runner:
1. Phase 1: Scrapes playlists + auto-normalizes artists
2. Phase 2: Extracts production credits
3. Phase 3: Classifies genres and analyzes data
4. Phase 4: Extracts real names and publisher info
"""

import os
import sys
import argparse
import subprocess
from datetime import datetime
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.config.database_config import get_database_info, validate_database_path

class PipelineRunner:
    """Manages the complete pipeline execution"""
    
    def __init__(self):
        self.project_root = project_root
        self.session_name = f"Pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
    def validate_environment(self) -> bool:
        """Validate that all required components are available"""
        print("🔍 Validating environment...")
        
        # Check database
        if not validate_database_path():
            print("❌ Database validation failed")
            return False
        
        # Check playlist file
        playlist_files = [
            "data/curated_playlists.txt",
            "curated_playlists.txt"
        ]
        
        playlist_file = None
        for file_path in playlist_files:
            if Path(file_path).exists():
                playlist_file = file_path
                break
        
        if not playlist_file:
            print("❌ No playlist file found")
            return False
        
        self.playlist_file = playlist_file
        print(f"✅ Found playlist file: {playlist_file}")
        
        # Check required directories
        required_dirs = ["phase1", "phase2", "phase3", "phase4"]
        for dir_name in required_dirs:
            if not (self.project_root / dir_name).exists():
                print(f"❌ Missing directory: {dir_name}")
                return False
        
        print("✅ Environment validation passed")
        return True
    
    def show_database_status(self):
        """Show current database status"""
        print("\n🗄️ DATABASE STATUS")
        print("=" * 40)
        
        db_info = get_database_info()
        if "error" in db_info:
            print(f"❌ {db_info['error']}")
        else:
            print(f"📍 Path: {db_info['path']}")
            print(f"📊 Size: {db_info['size_mb']} MB")
            print(f"🔢 Tables: {len(db_info['tables'])}")
            
            if db_info['stats']:
                print(f"📈 Records:")
                for table, count in db_info['stats'].items():
                    print(f"   • {table}: {count:,}")
    
    def run_phase1(self, scrape_only: bool = False) -> bool:
        """Execute Phase 1: Playlist scraping with artist normalization"""
        print("\n🚀 PHASE 1: Playlist Scraping + Artist Normalization")
        print("=" * 60)
        
        try:
            cmd = [
                sys.executable,
                "phase1/scrapers/playlist_scraper_v4_timeseries.py",
                "--file", self.playlist_file,
                "--session-name", self.session_name
            ]
            
            if scrape_only:
                cmd.append("--scrape-only")
            
            # Use subprocess.run without capture_output so we see real-time output
            result = subprocess.run(cmd, cwd=self.project_root)
            
            if result.returncode == 0:
                print("✅ Phase 1 completed successfully")
                return True
            else:
                print("❌ Phase 1 failed")
                return False
                
        except Exception as e:
            print(f"❌ Phase 1 error: {e}")
            return False
    
    def run_phase2(self) -> bool:
        """Execute Phase 2: Credit extraction"""
        print("\n🚀 PHASE 2: Credit Extraction")
        print("=" * 60)
        
        try:
            cmd = [
                sys.executable,
                "phase2/tests/phase2_batch_processor.py"
            ]
            
            # Use subprocess.run without capture_output so we see real-time output
            result = subprocess.run(cmd, cwd=self.project_root)
            
            if result.returncode == 0:
                print("✅ Phase 2 completed successfully")
                return True
            else:
                print("❌ Phase 2 failed")
                return False
                
        except Exception as e:
            print(f"❌ Phase 2 error: {e}")
            return False
    
    def run_phase3(self) -> bool:
        """Execute Phase 3: Genre classification"""
        print("\n🚀 PHASE 3: Genre Classification")
        print("=" * 60)
        
        try:
            # First set up genre tables
            print("Setting up genre tables...")
            cmd = [
                sys.executable,
                "phase3/setup_artist_genres_table.py"
            ]
            
            result = subprocess.run(cmd, cwd=self.project_root)
            
            if result.returncode != 0:
                print("❌ Phase 3 setup failed")
                return False
            
            # Then run genre classification
            print("Running genre classification...")
            cmd = [
                sys.executable,
                "phase3/producer_songwriter_genre_system.py"
            ]
            
            result = subprocess.run(cmd, cwd=self.project_root)
            
            if result.returncode == 0:
                print("✅ Phase 3 completed successfully")
                return True
            else:
                print("❌ Phase 3 failed")
                return False
                
        except Exception as e:
            print(f"❌ Phase 3 error: {e}")
            return False
    
    def run_phase4(self) -> bool:
        """Execute Phase 4: Real name extraction"""
        print("\n🚀 PHASE 4: Real Name Extraction")
        print("=" * 60)
        
        try:
            cmd = [
                sys.executable,
                "phase4/get_hiphop_producers.py"
            ]
            
            # Use subprocess.run without capture_output so we see real-time output
            result = subprocess.run(cmd, cwd=self.project_root)
            
            if result.returncode == 0:
                print("✅ Phase 4 completed successfully")
                return True
            else:
                print("❌ Phase 4 failed")
                return False
                
        except Exception as e:
            print(f"❌ Phase 4 error: {e}")
            return False
    
    def run_full_pipeline(self, phases: list = None) -> bool:
        """Execute the complete pipeline"""
        print("🎵 COMPLETE MUSIC INDUSTRY ANALYSIS PIPELINE")
        print("=" * 60)
        print(f"📅 Session: {self.session_name}")
        print(f"🕒 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        phases = phases or [1, 2, 3, 4]
        
        # Show initial database status
        self.show_database_status()
        
        # Execute phases
        success_count = 0
        total_phases = len(phases)
        
        if 1 in phases:
            if self.run_phase1():
                success_count += 1
            else:
                print("❌ Pipeline halted after Phase 1 failure")
                return False
        
        if 2 in phases:
            if self.run_phase2():
                success_count += 1
            else:
                print("❌ Pipeline halted after Phase 2 failure")
                return False
        
        if 3 in phases:
            if self.run_phase3():
                success_count += 1
            else:
                print("❌ Pipeline halted after Phase 3 failure")
                return False
        
        if 4 in phases:
            if self.run_phase4():
                success_count += 1
            else:
                print("❌ Pipeline halted after Phase 4 failure")
                return False
        
        # Show final results
        print(f"\n📊 PIPELINE RESULTS")
        print("=" * 40)
        print(f"✅ Completed: {success_count}/{total_phases} phases")
        print(f"🕒 Finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Show final database status
        self.show_database_status()
        
        return success_count == total_phases

def main():
    """Main function with command line interface"""
    parser = argparse.ArgumentParser(description='Complete Pipeline Runner')
    parser.add_argument('--phase', type=int, choices=[1, 2, 3, 4], help='Run specific phase only')
    parser.add_argument('--phases', nargs='+', type=int, choices=[1, 2, 3, 4], help='Run specific phases')
    parser.add_argument('--scrape-only', action='store_true', help='Phase 1 only: scrape without credits')
    parser.add_argument('--status', action='store_true', help='Show database status only')
    parser.add_argument('--validate', action='store_true', help='Validate environment only')
    
    args = parser.parse_args()
    
    runner = PipelineRunner()
    
    if args.status:
        runner.show_database_status()
        return
    
    if args.validate:
        if runner.validate_environment():
            print("✅ Environment validation passed")
        else:
            print("❌ Environment validation failed")
        return
    
    if not runner.validate_environment():
        print("❌ Environment validation failed")
        return
    
    if args.phase:
        phases = [args.phase]
    elif args.phases:
        phases = args.phases
    else:
        phases = [1, 2, 3, 4]
    
    # Special handling for Phase 1 scrape-only
    if args.scrape_only and 1 in phases:
        success = runner.run_phase1(scrape_only=True)
        if success:
            print("✅ Phase 1 (scrape-only) completed successfully")
        else:
            print("❌ Phase 1 (scrape-only) failed")
        return
    
    # Run the pipeline
    success = runner.run_full_pipeline(phases)
    
    if success:
        print("\n🎯 PIPELINE COMPLETED SUCCESSFULLY!")
        print("Your music industry database is now ready for analysis.")
    else:
        print("\n❌ PIPELINE FAILED!")
        print("Check the error messages above for troubleshooting.")

if __name__ == "__main__":
    main() 