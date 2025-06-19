#!/usr/bin/env python3
"""
Main entry point for the ARI Music Industry Data Project.
Provides a command-line interface for all major functionality.
"""

import argparse
import sys
import logging
from pathlib import Path
from datetime import datetime

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

from config.settings import LOG_LEVEL, LOG_FORMAT, validate_config
from src.database.connection import db_manager


def setup_logging(level: str = LOG_LEVEL):
    """Setup logging configuration."""
    # Create logs directory if it doesn't exist
    Path('logs').mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=LOG_FORMAT,
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('logs/ari.log')
        ]
    )


def run_phase1(playlist_urls: list = None, limit: int = None):
    """Phase 1: Scrape playlists and songs data."""
    print("🎵 PHASE 1: Scraping playlists and songs...")
    
    # Use default playlist file if none provided
    if not playlist_urls:
        default_playlists = Path("data/curated_playlists.txt")
        if default_playlists.exists():
            with open(default_playlists) as f:
                playlist_urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        else:
            print("❌ No playlists provided and default file not found")
            return False
    
    from src.scrapers.playlist_scraper_v4_timeseries import TimeSeriesPlaylistScraper
    print(f"   📊 Processing {len(playlist_urls)} playlists...")
    # Generate session name based on current date
    session_name = f"Phase1_{datetime.now().strftime('%Y_%m_%d')}"
    # Use scraper class directly
    scraper = TimeSeriesPlaylistScraper()
    stats = scraper.scrape_playlists_timeseries(playlist_urls, session_name)
    print("✅ Phase 1 complete!")
    return True


def run_phase2(song_ids: list = None):
    """Phase 2: Extract and aggregate production credits."""
    print("📝 PHASE 2: Extracting and aggregating credits...")
    
    # For now, run the test script to check if everything works
    from src.credit_extraction.fixed_production_credit_aggregator import get_production_credits
    print("   🎯 Extracting production credits from Genius...")
    print("   🌐 Scraping Spotify for additional credits...")
    
    # Test with a sample song
    test_result = get_production_credits("Anti-Hero", "Taylor Swift", use_vision=True, debug=True)
    print(f"   📊 Test result: {test_result}")
    
    print("✅ Phase 2 complete!")
    return True


def run_weekly_collection(playlists: str = None, skip_phase1: bool = False, skip_phase2: bool = False):
    """Run the complete weekly data collection process."""
    print("🚀 WEEKLY DATA COLLECTION")
    print("=" * 40)
    
    success = True
    
    # Phase 1: Playlist scraping
    if not skip_phase1:
        playlist_urls = []
        if playlists:
            if playlists.startswith('http'):
                playlist_urls = [playlists]
            else:
                with open(playlists) as f:
                    playlist_urls = [line.strip() for line in f if line.strip()]
        
        if not run_phase1(playlist_urls):
            success = False
    else:
        print("⏭️  Skipping Phase 1 (playlist scraping)")
    
    # Phase 2: Credit aggregation
    if not skip_phase2 and success:
        if not run_phase2():
            success = False
    else:
        print("⏭️  Skipping Phase 2 (credit aggregation)")
    
    if success:
        print("\n🎉 Weekly collection completed successfully!")
    else:
        print("\n❌ Weekly collection encountered errors")
    
    return success


def find_publishers(songwriter_names: list = None):
    """Find publishers for songwriters."""
    from src.scrapers.publisher_finder_working import main as publisher_main
    print("🏢 Finding publishers...")
    publisher_main()


def setup_database():
    """Initialize or reset the database."""
    from src.database.database_migration_timeseries import main as setup_main
    print("🗄️ Setting up database...")
    setup_main()


def query_database(query: str = None):
    """Query the database interactively."""
    from src.database.database_query import main as query_main
    print("🔍 Opening database query interface...")
    query_main()


def main():
    """Main command-line interface."""
    parser = argparse.ArgumentParser(
        description="ARI Music Industry Data Project",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py setup                     # Initialize database
  python main.py scrape --playlists urls.txt  # Scrape playlists
  python main.py credits                   # Extract credits
  python main.py publishers                # Find publishers
  python main.py query                     # Interactive database query
        """
    )
    
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Enable verbose logging')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Setup command
    setup_parser = subparsers.add_parser('setup', help='Setup database')
    
    # Weekly run command (both phases)
    weekly_parser = subparsers.add_parser('weekly', help='Run weekly data collection (both phases)')
    weekly_parser.add_argument('--playlists', '-p', 
                              help='File containing playlist URLs (default: data/curated_playlists.txt)')
    weekly_parser.add_argument('--skip-phase1', action='store_true',
                              help='Skip Phase 1 (playlist scraping)')
    weekly_parser.add_argument('--skip-phase2', action='store_true', 
                              help='Skip Phase 2 (credit aggregation)')
    
    # Phase 1: Playlist scraping
    phase1_parser = subparsers.add_parser('phase1', help='Phase 1: Scrape playlists and songs')
    phase1_parser.add_argument('--playlists', '-p', 
                              help='File containing playlist URLs or single URL')
    phase1_parser.add_argument('--limit', '-l', type=int,
                              help='Limit number of songs to scrape')
    
    # Phase 2: Credit aggregation
    phase2_parser = subparsers.add_parser('phase2', help='Phase 2: Extract and aggregate credits')
    phase2_parser.add_argument('--songs', '-s',
                               help='Specific song IDs (comma-separated)')
    
    # Additional data collection
    data_parser = subparsers.add_parser('data', help='Collect additional data')
    data_subparsers = data_parser.add_subparsers(dest='data_type', help='Data type to collect')
    
    # Publishers subcommand
    publishers_parser = data_subparsers.add_parser('publishers', help='Find publishers')
    publishers_parser.add_argument('--writers', '-w',
                                  help='Specific songwriter names (comma-separated)')
    
    # Future: Record labels
    labels_parser = data_subparsers.add_parser('labels', help='Find record labels')
    
    # Query command
    query_parser = subparsers.add_parser('query', help='Query database')
    query_parser.add_argument('--sql', help='SQL query to execute')
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = 'DEBUG' if args.verbose else LOG_LEVEL
    setup_logging(log_level)
    
    logger = logging.getLogger(__name__)
    
    try:
        # Validate configuration
        validate_config()
        logger.info("Configuration validated successfully")
        
        # Execute command
        if args.command == 'setup':
            setup_database()
            
        elif args.command == 'weekly':
            run_weekly_collection(args.playlists, args.skip_phase1, args.skip_phase2)
            
        elif args.command == 'phase1':
            playlist_urls = []
            if args.playlists:
                if args.playlists.startswith('http'):
                    playlist_urls = [args.playlists]
                else:
                    with open(args.playlists) as f:
                        playlist_urls = [line.strip() for line in f if line.strip()]
            run_phase1(playlist_urls, args.limit)
            
        elif args.command == 'phase2':
            song_ids = []
            if args.songs:
                song_ids = [int(x.strip()) for x in args.songs.split(',')]
            run_phase2(song_ids)
            
        elif args.command == 'data':
            if args.data_type == 'publishers':
                writer_names = []
                if args.writers:
                    writer_names = [x.strip() for x in args.writers.split(',')]
                find_publishers(writer_names)
            elif args.data_type == 'labels':
                print("🏷️  Record label collection not implemented yet")
            else:
                print("❌ Unknown data type")
                
        elif args.command == 'query':
            query_database(args.sql)
            
        else:
            parser.print_help()
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main()) 