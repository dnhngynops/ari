#!/usr/bin/env python3
"""
Phase 1 Command Line Interface - Revolutionary Playlist System
Comprehensive CLI for all Phase 1 operations: extract, integrate, cleanup, status
"""

import os
import sys
import argparse
from datetime import datetime
from pathlib import Path

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ari_root = os.path.join(project_root, 'ARI')
sys.path.insert(0, ari_root)

# Import Phase 1 modules
from phase1.extractors import Phase1RevolutionaryExtractor
from phase1.integrators import JSONToDatabaseIntegrator
from phase1.utilities import ChartsDataCleaner

def print_banner():
    """Print the Phase 1 banner"""
    print("🚀 PHASE 1 REVOLUTIONARY SYSTEM")
    print("=" * 60)
    print("🎯 DIRECT EDITORIAL PLAYLIST EXTRACTION")
    print("⚡ NO API LIMITATIONS, PERFECT TIME-SERIES DATA")
    print("✅ AUTOMATED EXTRACTION → JSON → DATABASE")
    print("=" * 60)

def cmd_extract(args):
    """Run playlist extraction"""
    print_banner()
    print("🎵 STARTING PLAYLIST EXTRACTION")
    print("-" * 40)
    
    extractor = Phase1RevolutionaryExtractor()
    
    # Determine extraction scope
    if args.all:
        print("🎯 EXTRACTING: All editorial playlists")
        categories = None
    elif args.categories:
        print(f"🎯 EXTRACTING: {', '.join(args.categories)}")
        categories = args.categories
    elif args.single_url:
        print(f"🎯 EXTRACTING: Single playlist")
        print(f"   🔗 URL: {args.single_url}")
        
        # Create playlist info dict for single extraction
        playlist_info = {
            'url': args.single_url,
            'category': 'Single Extraction',
            'comment': args.single_comment or "Single playlist extraction"
        }
        
        # Create temporary session folder
        session_name = f"Phase1_Single_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        session_folder = f"phase1/json_archives/{session_name}"
        os.makedirs(session_folder, exist_ok=True)
        
        result = extractor.extract_single_playlist(playlist_info, session_folder)
        
        if result and result.get('success'):
            print(f"\n✅ SINGLE EXTRACTION SUCCESSFUL!")
            print(f"📊 Tracks extracted: {result.get('total_tracks', 0)}")
            print(f"📁 Output file: {result.get('output_file', 'Unknown')}")
            
            # Auto-integrate if requested
            if args.auto_integrate:
                print("\n🔄 AUTO-INTEGRATING TO DATABASE...")
                integrate_args = argparse.Namespace()
                integrate_args.session_folder = session_folder
                integrate_args.verify_only = False
                cmd_integrate(integrate_args)
            
            return True
        else:
            print(f"❌ SINGLE EXTRACTION FAILED!")
            return False
    else:
        print("🎯 EXTRACTING: RAP FOLDER (default)")
        categories = ["RAP FOLDER - EDITORIAL URLS"]
    
    # Run extraction
    try:
        result = extractor.run_full_extraction(categories_filter=categories)
        
        if result['success']:
            print(f"\n✅ EXTRACTION SUCCESSFUL!")
            print(f"📊 Playlists extracted: {result['successful_extractions']}")
            print(f"🎵 Total tracks: {result['total_tracks']}")
            print(f"📁 Output folder: {result['session_folder']}")
            
            # Auto-integrate if requested
            if args.auto_integrate:
                print("\n🔄 AUTO-INTEGRATING TO DATABASE...")
                integrate_args = argparse.Namespace()
                integrate_args.session_folder = result['session_folder']
                integrate_args.verify_only = False
                cmd_integrate(integrate_args)
            
            return True
        else:
            print(f"❌ EXTRACTION FAILED!")
            if result.get('errors'):
                for error in result['errors']:
                    print(f"   • {error}")
            return False
            
    except Exception as e:
        print(f"❌ EXTRACTION ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

def cmd_integrate(args):
    """Run database integration"""
    print_banner()
    print("🔄 STARTING DATABASE INTEGRATION")
    print("-" * 40)
    
    integrator = JSONToDatabaseIntegrator()
    
    if args.verify_only:
        print("🔍 VERIFICATION MODE ONLY")
        if integrator.verify_database_integrity():
            print("✅ Database verification successful!")
            return True
        else:
            print("❌ Database verification failed!")
            return False
    
    # Find session folder
    session_folder = args.session_folder
    if not os.path.exists(session_folder):
        # Try to find the most recent session
        json_archives = Path("phase1/json_archives")
        if json_archives.exists():
            sessions = sorted([d for d in json_archives.iterdir() if d.is_dir()], 
                            key=lambda x: x.name, reverse=True)
            if sessions:
                session_folder = str(sessions[0])
                print(f"📁 Using most recent session: {session_folder}")
            else:
                print("❌ No session folders found!")
                return False
    
    # Run integration
    try:
        result = integrator.integrate_session_folder(session_folder)
        
        if result['success']:
            print(f"\n✅ INTEGRATION SUCCESSFUL!")
            return True
        else:
            print(f"❌ INTEGRATION FAILED!")
            print(f"   Error: {result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ INTEGRATION ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

def cmd_cleanup(args):
    """Run database cleanup"""
    print_banner()
    print("🧹 STARTING DATABASE CLEANUP")
    print("-" * 40)
    
    cleaner = ChartsDataCleaner()
    
    if args.dry_run:
        print("🔍 DRY RUN MODE - ANALYSIS ONLY")
        cleaner.analyze_current_state()
        playlists_to_remove = cleaner.identify_charts_playlists_to_remove()
        print(f"\n📋 Would remove {len(playlists_to_remove)} duplicate playlists")
        return True
    
    # Run cleanup
    try:
        cleaner.run_complete_cleanup()
        print(f"\n✅ CLEANUP SUCCESSFUL!")
        return True
        
    except Exception as e:
        print(f"❌ CLEANUP ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

def cmd_status(args):
    """Show system status"""
    print_banner()
    print("📊 PHASE 1 SYSTEM STATUS")
    print("-" * 40)
    
    try:
        # Database stats
        integrator = JSONToDatabaseIntegrator()
        if integrator.verify_database_integrity():
            print("✅ Database connection: OK")
        else:
            print("❌ Database connection: FAILED")
        
        # Recent sessions
        json_archives = Path("phase1/json_archives")
        if json_archives.exists():
            sessions = sorted([d for d in json_archives.iterdir() if d.is_dir()], 
                            key=lambda x: x.name, reverse=True)
            print(f"\n📁 Recent extraction sessions:")
            for session in sessions[:5]:
                json_files = list(session.glob("*.json"))
                non_summary_files = [f for f in json_files if 'summary' not in f.name]
                print(f"   📅 {session.name}: {len(non_summary_files)} playlists")
        else:
            print("📁 No extraction sessions found")
        
        # Editorial playlists status
        editorial_file = Path("data/editorial_playlists.txt")
        if editorial_file.exists():
            print(f"\n📄 Editorial playlists file: ✅ Found")
            # Count playlists
            with open(editorial_file, 'r') as f:
                lines = f.readlines()
            playlist_count = len([line for line in lines if line.strip() and not line.strip().startswith('#')])
            print(f"📊 Editorial playlists configured: {playlist_count}")
        else:
            print("📄 Editorial playlists file: ❌ Missing")
        
        return True
        
    except Exception as e:
        print(f"❌ STATUS ERROR: {e}")
        return False

def cmd_full_pipeline(args):
    """Run complete pipeline: extract + integrate"""
    print_banner()
    print("🚀 STARTING COMPLETE PHASE 1 PIPELINE")
    print("-" * 60)
    
    # Step 1: Extract
    extract_args = argparse.Namespace()
    extract_args.all = args.all
    extract_args.categories = args.categories
    extract_args.single_url = None
    extract_args.single_comment = None
    extract_args.auto_integrate = False
    
    print("🎵 STEP 1: PLAYLIST EXTRACTION")
    if not cmd_extract(extract_args):
        print("❌ Pipeline failed at extraction step")
        return False
    
    # Step 2: Integrate
    integrate_args = argparse.Namespace()
    integrate_args.session_folder = ""  # Will find most recent
    integrate_args.verify_only = False
    
    print("\n🔄 STEP 2: DATABASE INTEGRATION")
    if not cmd_integrate(integrate_args):
        print("❌ Pipeline failed at integration step")
        return False
    
    print("\n🎉 COMPLETE PIPELINE SUCCESSFUL!")
    print("🎯 Phase 1 extraction and integration completed")
    return True

def main():
    """Main CLI function"""
    parser = argparse.ArgumentParser(
        description='Phase 1 Revolutionary System - Editorial Playlist Extraction',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
EXAMPLES:
  # Extract all playlists and integrate
  python -m phase1.cli pipeline --all
  
  # Extract specific categories
  python -m phase1.cli extract --categories "RAP FOLDER - EDITORIAL URLS" "CHARTS FOLDER - EDITORIAL URLS"
  
  # Extract single playlist
  python -m phase1.cli extract --single-url "https://open.spotify.com/playlist/37i9dQZF1DX0XUsuxWHRQd" --single-comment "Test extraction"
  
  # Integrate most recent extraction
  python -m phase1.cli integrate
  
  # Clean up duplicate data
  python -m phase1.cli cleanup
  
  # Check system status
  python -m phase1.cli status
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Extract command
    extract_parser = subparsers.add_parser('extract', help='Extract playlists to JSON')
    extract_group = extract_parser.add_mutually_exclusive_group()
    extract_group.add_argument('--all', action='store_true', help='Extract all editorial playlists')
    extract_group.add_argument('--categories', nargs='+', help='Specific categories to extract')
    extract_group.add_argument('--single-url', help='Extract single playlist URL')
    extract_parser.add_argument('--single-comment', help='Comment for single playlist extraction')
    extract_parser.add_argument('--auto-integrate', action='store_true', help='Auto-integrate after extraction')
    
    # Integrate command
    integrate_parser = subparsers.add_parser('integrate', help='Integrate JSON files to database')
    integrate_parser.add_argument('session_folder', nargs='?', default='', help='Session folder path (optional - finds most recent)')
    integrate_parser.add_argument('--verify-only', action='store_true', help='Only verify database, don\'t integrate')
    
    # Cleanup command
    cleanup_parser = subparsers.add_parser('cleanup', help='Clean up duplicate database entries')
    cleanup_parser.add_argument('--dry-run', action='store_true', help='Show what would be cleaned up')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Show system status')
    
    # Pipeline command
    pipeline_parser = subparsers.add_parser('pipeline', help='Run complete extraction + integration pipeline')
    pipeline_group = pipeline_parser.add_mutually_exclusive_group()
    pipeline_group.add_argument('--all', action='store_true', help='Extract all editorial playlists')
    pipeline_group.add_argument('--categories', nargs='+', help='Specific categories to extract')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Execute command
    success = False
    if args.command == 'extract':
        success = cmd_extract(args)
    elif args.command == 'integrate':
        success = cmd_integrate(args)
    elif args.command == 'cleanup':
        success = cmd_cleanup(args)
    elif args.command == 'status':
        success = cmd_status(args)
    elif args.command == 'pipeline':
        success = cmd_full_pipeline(args)
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main() 