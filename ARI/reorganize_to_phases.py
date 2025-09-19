#!/usr/bin/env python3
"""
ARI Project Reorganization Script
Reorganizes the existing code into a clean phase-based structure
"""

import os
import shutil
import sys
from pathlib import Path

class ARIReorganizer:
    """Reorganizes ARI project into phase-based structure"""
    
    def __init__(self, dry_run=True):
        self.project_root = Path(__file__).parent
        self.dry_run = dry_run
        self.moves = []
        
        print(f"🎯 ARI PROJECT REORGANIZATION")
        print(f"{'='*50}")
        print(f"Project root: {self.project_root}")
        print(f"Mode: {'DRY RUN' if dry_run else 'LIVE EXECUTION'}")
        print()
    
    def create_new_structure(self):
        """Create the new phase-based directory structure"""
        
        new_dirs = [
            # Core shared infrastructure
            "core",
            "core/database", 
            "core/models",
            "core/utils",
            "core/config",
            
            # Phase 1: Playlist Collection
            "phase1",
            "phase1/scrapers", 
            "phase1/collectors",
            "phase1/tests",
            
            # Phase 2: Credit Aggregation
            "phase2",
            "phase2/extractors",
            "phase2/aggregators", 
            "phase2/tests",
            
            # Future phases
            "phase3",
            "phase4",
            
            # Integration tests
            "tests/integration"
        ]
        
        print("📁 CREATING NEW DIRECTORY STRUCTURE")
        print("-" * 40)
        
        for dir_path in new_dirs:
            full_path = self.project_root / dir_path
            self.add_move("create_dir", None, full_path)
            
            # Create __init__.py files for Python packages
            if not dir_path.endswith("tests"):
                init_file = full_path / "__init__.py"
                self.add_move("create_file", None, init_file)
    
    def plan_moves(self):
        """Plan all the file moves from current to new structure"""
        
        print("\n📦 PLANNING FILE MOVES")
        print("-" * 40)
        
        # Core shared components
        self.plan_core_moves()
        
        # Phase 1 moves  
        self.plan_phase1_moves()
        
        # Phase 2 moves
        self.plan_phase2_moves()
        
        # Test moves
        self.plan_test_moves()
        
        # Root level cleanup
        self.plan_root_cleanup()
    
    def plan_core_moves(self):
        """Plan moves for core shared infrastructure"""
        
        # Database components
        self.add_move("move", "src/database/", "core/database/")
        
        # Models
        self.add_move("move", "src/models/", "core/models/")
        
        # Utils
        self.add_move("move", "src/utils/", "core/utils/")
        
        # Config
        self.add_move("move", "config/", "core/config/")
    
    def plan_phase1_moves(self):
        """Plan moves for Phase 1 components"""
        
        # Enhanced playlist framework
        self.add_move("move", "src/scrapers/phase1.scrapers.enhanced_playlist_framework.py", "phase1/scrapers/phase1.scrapers.enhanced_playlist_framework.py")
        self.add_move("move", "src/scrapers/phase1_enhanced_runner.py", "phase1/scrapers/phase1_enhanced_runner.py")
        self.add_move("move", "src/scrapers/playlist_scraper_v4_timeseries.py", "phase1/scrapers/playlist_scraper_v4_timeseries.py")
        self.add_move("move", "src/scrapers/playlist_manager.py", "phase1/scrapers/playlist_manager.py")
        
        # Tests
        self.add_move("move", "tests/test_enhanced_scrape.py", "phase1/tests/test_enhanced_scrape.py")
        self.add_move("move", "tests/full_collection_scrape.py", "phase1/tests/full_collection_scrape.py")
    
    def plan_phase2_moves(self):
        """Plan moves for Phase 2 components"""
        
        # Credit extraction
        self.add_move("move", "src/credit_extraction/phase2.extractors.fixed_production_credit_aggregator.py", "phase2/extractors/phase2.extractors.fixed_production_credit_aggregator.py")
        self.add_move("move", "src/credit_extraction/phase2.aggregators.optimized_credit_aggregator.py", "phase2/aggregators/phase2.aggregators.optimized_credit_aggregator.py")
        self.add_move("move", "src/credit_extraction/modern_spotify_scraper.py", "phase2/extractors/modern_spotify_scraper.py")
        self.add_move("move", "src/credit_extraction/spotify_automation_fixed.py", "phase2/extractors/spotify_automation_fixed.py")
        
        # Tests
        self.add_move("move", "tests/phase2_batch_processor.py", "phase2/tests/phase2_batch_processor.py")
        self.add_move("move", "tests/test_optimized_credits.py", "phase2/tests/test_optimized_credits.py")
        self.add_move("move", "tests/test_chrome_behavior.py", "phase2/tests/test_chrome_behavior.py")
    
    def plan_test_moves(self):
        """Plan moves for integration tests"""
        
        # Keep integration tests in main tests folder
        integration_tests = [
            "tests/check_database_state.py",
            "tests/test_apis.py", 
            "tests/test_browser_simple.py"
        ]
        
        for test in integration_tests:
            if (self.project_root / test).exists():
                self.add_move("move", test, f"tests/integration/{Path(test).name}")
    
    def plan_root_cleanup(self):
        """Plan cleanup of root level files"""
        
        # Move standalone scripts to appropriate phases
        self.add_move("move", "phase3.publisher_finder_working.py", "phase3/phase3.publisher_finder_working.py")
        
        # Archive old reorganization script
        self.add_move("move", "reorganize_existing_files.py", "archives/reorganize_existing_files.py")
    
    def add_move(self, action, source, destination):
        """Add a move operation to the plan"""
        
        if source:
            source_path = self.project_root / source
        else:
            source_path = None
            
        if destination:
            dest_path = self.project_root / destination
        else:
            dest_path = None
            
        self.moves.append({
            'action': action,
            'source': source_path,
            'destination': dest_path
        })
        
        # Print the planned move
        if action == "move" and source and destination:
            print(f"   📂 {source} → {destination}")
        elif action == "create_dir":
            print(f"   📁 CREATE: {destination}")
        elif action == "create_file":
            print(f"   📄 CREATE: {destination}")
    
    def execute_moves(self):
        """Execute all planned moves"""
        
        if self.dry_run:
            print(f"\n⚠️ DRY RUN MODE - No actual changes made")
            print(f"To execute for real, run: python reorganize_to_phases.py --execute")
            return
        
        print(f"\n🚀 EXECUTING REORGANIZATION")
        print("-" * 40)
        
        success_count = 0
        error_count = 0
        
        for move in self.moves:
            try:
                if move['action'] == 'create_dir':
                    move['destination'].mkdir(parents=True, exist_ok=True)
                    print(f"✅ Created directory: {move['destination']}")
                    
                elif move['action'] == 'create_file':
                    move['destination'].parent.mkdir(parents=True, exist_ok=True)
                    move['destination'].touch()
                    print(f"✅ Created file: {move['destination']}")
                    
                elif move['action'] == 'move':
                    if move['source'].exists():
                        move['destination'].parent.mkdir(parents=True, exist_ok=True)
                        shutil.move(str(move['source']), str(move['destination']))
                        print(f"✅ Moved: {move['source'].name}")
                    else:
                        print(f"⚠️ Source not found: {move['source']}")
                        
                success_count += 1
                
            except Exception as e:
                print(f"❌ Error with {move['action']}: {e}")
                error_count += 1
        
        print(f"\n📊 REORGANIZATION COMPLETE")
        print(f"✅ Successful: {success_count}")
        print(f"❌ Errors: {error_count}")
    
    def update_imports(self):
        """Update import statements to reflect new structure"""
        
        if self.dry_run:
            print(f"\n📝 IMPORT UPDATES NEEDED (after execution):")
            print("-" * 40)
            print("• Update imports from 'core.database' to 'core.database'")
            print("• Update imports from 'core.utils' to 'core.utils'") 
            print("• Update imports from 'src.credit_extraction' to 'phase2.extractors'")
            print("• Update imports from 'src.scrapers' to 'phase1.scrapers'")
            print("• Update test imports to reflect new locations")
            return
        
        print(f"\n📝 TODO: Update import statements throughout codebase")
    
    def run(self):
        """Run the full reorganization process"""
        
        self.create_new_structure()
        self.plan_moves()
        self.execute_moves()
        self.update_imports()
        
        print(f"\n🎉 REORGANIZATION {'PLANNED' if self.dry_run else 'COMPLETED'}!")
        print(f"Your project now has a clean phase-based structure! 🚀")

def main():
    """Main entry point"""
    
    # Check for execution flag
    execute = "--execute" in sys.argv or "--run" in sys.argv
    dry_run = not execute
    
    reorganizer = ARIReorganizer(dry_run=dry_run)
    reorganizer.run()

if __name__ == "__main__":
    main() 