#!/usr/bin/env python3
"""
Main entry point for the ARI Music Industry Data Project.
Provides a command-line interface for all major functionality.
"""

import argparse
import sys
import logging
import re
import time
from pathlib import Path
from datetime import datetime

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

from core.config.settings import LOG_LEVEL, LOG_FORMAT, validate_config
from core.database.connection import db_manager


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


class CuratedPlaylistManager:
    """Manage the curated playlists text file for weekly scraping."""
    
    def __init__(self, playlist_file: str = "data/curated_playlists_corrected.txt"):
        self.playlist_file = Path(playlist_file)
        self.ensure_file_exists()
    
    def ensure_file_exists(self):
        """Ensure the playlist file exists."""
        if not self.playlist_file.exists():
            print(f"❌ Curated playlists file not found: {self.playlist_file}")
            print("🔧 Creating default file structure...")
            self.create_default_file()
    
    def create_default_file(self):
        """Create a default curated playlists file."""
        default_content = """# ===================================================================
# SPOTIFY PLAYLIST COLLECTION - CURATED FOR WEEKLY SCRAPING
# ===================================================================
# Format: One URL per line, organized by category sections
# Use # for comments, remove # to activate URLs for scraping
# 
# CURRENT STATUS: Managed via CLI - use 'python main.py playlists add <url>'
# ===================================================================

# ===================================================================
# 📊 CHARTS FOLDER
# ===================================================================

# ===================================================================
# 🎤 RAP/HIP HOP FOLDER
# ===================================================================

# ===================================================================
# 🌟 NEW MUSIC FRIDAY & DISCOVERY FOLDER
# ===================================================================

# ===================================================================
# 🎵 GENRE PLAYLISTS
# ===================================================================

# ===================================================================
# 🔥 VIRAL & TRENDING
# ===================================================================

"""
        self.playlist_file.parent.mkdir(exist_ok=True)
        with open(self.playlist_file, 'w') as f:
            f.write(default_content)
        print(f"✅ Created default playlist file: {self.playlist_file}")
    
    def load_playlists(self) -> dict:
        """Load and parse all playlists from the file."""
        playlists = {
            'active': [],
            'commented': [],
            'sections': {},
            'all_urls': set()
        }
        
        current_section = "General"
        
        with open(self.playlist_file, 'r') as f:
            for line_num, line in enumerate(f, 1):
                original_line = line.rstrip()
                line = line.strip()
                
                # Skip empty lines
                if not line:
                    continue
                
                # Detect section headers
                if line.startswith('#') and '===' in line:
                    continue
                elif line.startswith('#') and 'FOLDER' in line.upper():
                    current_section = line.replace('#', '').strip()
                    if current_section not in playlists['sections']:
                        playlists['sections'][current_section] = []
                    continue
                
                # Handle playlist URLs
                if 'spotify.com/playlist/' in line:
                    # Extract URL (before any # comment)
                    if line.startswith('#'):
                        # Commented out playlist
                        url_part = line[1:].split('#')[0].strip()
                        comment = '#'.join(line.split('#')[1:]).strip() if '#' in line[1:] else ""
                        playlists['commented'].append({
                            'url': url_part,
                            'comment': comment,
                            'section': current_section,
                            'line_num': line_num
                        })
                    else:
                        # Active playlist
                        url_part = line.split('#')[0].strip()
                        comment = '#'.join(line.split('#')[1:]).strip() if '#' in line else ""
                        
                        # Validate URL
                        if url_part.startswith('https://open.spotify.com/playlist/'):
                            playlist_info = {
                                'url': url_part,
                                'comment': comment,
                                'section': current_section,
                                'line_num': line_num
                            }
                            playlists['active'].append(playlist_info)
                            if current_section in playlists['sections']:
                                playlists['sections'][current_section].append(playlist_info)
                    
                    # Track all URLs for duplicate detection
                    if 'spotify.com/playlist/' in line:
                        playlist_id = self.extract_playlist_id(line)
                        if playlist_id:
                            playlists['all_urls'].add(playlist_id)
        
        return playlists
    
    def extract_playlist_id(self, url_or_line: str) -> str:
        """Extract playlist ID from URL or line."""
        # Look for pattern: /playlist/XXXXX
        match = re.search(r'/playlist/([a-zA-Z0-9]{22})', url_or_line)
        if match:
            return match.group(1)
        return None
    
    def get_active_urls(self) -> list:
        """Get all active playlist URLs."""
        playlists = self.load_playlists()
        return [p['url'] for p in playlists['active']]
    
    def add_playlist(self, url: str, comment: str = None, section: str = None):
        """Add a new playlist to the file."""
        # Extract playlist ID for duplicate checking
        playlist_id = self.extract_playlist_id(url)
        if not playlist_id:
            print(f"❌ Invalid Spotify playlist URL: {url}")
            return False
        
        # Check for duplicates
        playlists = self.load_playlists()
        if playlist_id in playlists['all_urls']:
            print(f"⚠️  Playlist already exists in file: {playlist_id}")
            print(f"   🔗 URL: {url}")
            return False
        
        # Determine section
        if not section:
            section = self.auto_categorize_section(comment or url)
        
        # Find the right place to insert
        section_map = {
            'charts': '📊 CHARTS FOLDER',
            'rap': '🎤 RAP FOLDER', 
            'hip hop': '🎤 RAP FOLDER',
            'new music': '🌟 NEW MUSIC FRIDAY & MORE FOLDER',
            'discovery': '🌟 NEW MUSIC FRIDAY & MORE FOLDER',
            'genre': '🎵 OTHER GENRES',
            'viral': '🔥 VIRAL & TRENDING',
            'trending': '🔥 VIRAL & TRENDING'
        }
        
        target_section = None
        for key, folder in section_map.items():
            if key.lower() in section.lower():
                target_section = folder
                break
        
        if not target_section:
            target_section = '🎵 OTHER GENRES'  # Default
        
        # Read current file
        with open(self.playlist_file, 'r') as f:
            lines = f.readlines()
        
        # Find insertion point
        insert_line = len(lines)
        section_found = False
        
        for i, line in enumerate(lines):
            if target_section in line:
                section_found = True
                # Find the next section or end of file
                for j in range(i + 1, len(lines)):
                    if lines[j].strip().startswith('#') and 'FOLDER' in lines[j]:
                        insert_line = j
                        break
                else:
                    insert_line = len(lines)
                break
        
        # Prepare new line
        comment_part = f"  # {comment}" if comment else ""
        new_line = f"{url}{comment_part}\n"
        
        # Insert the new playlist
        lines.insert(insert_line, new_line)
        
        # Write back to file
        with open(self.playlist_file, 'w') as f:
            f.writelines(lines)
        
        print(f"✅ Added playlist to {target_section}")
        print(f"   🔗 URL: {url}")
        if comment:
            print(f"   📝 Comment: {comment}")
        print(f"   📍 Position: Line {insert_line + 1}")
        
        return True
    
    def auto_categorize_section(self, text: str) -> str:
        """Auto-categorize based on text content."""
        text_lower = text.lower()
        
        if any(keyword in text_lower for keyword in ['chart', 'hot 100', 'top 50', 'top hits', 'billboard']):
            return 'charts'
        elif any(keyword in text_lower for keyword in ['rap', 'hip hop', 'hip-hop']):
            return 'rap'
        elif any(keyword in text_lower for keyword in ['new music friday', 'new releases', 'fresh finds']):
            return 'new music'
        elif any(keyword in text_lower for keyword in ['viral', 'trending']):
            return 'viral'
        elif any(keyword in text_lower for keyword in ['rising', 'discovery', 'emerging']):
            return 'discovery'
        else:
            return 'genre'
    
    def list_playlists(self, section_filter: str = None, show_commented: bool = False):
        """List all playlists in the file."""
        playlists = self.load_playlists()
        
        if not playlists['active'] and not playlists['commented']:
            print("📭 No playlists found in file")
            return
        
        print(f"📊 Curated Playlists ({len(playlists['active'])} active, {len(playlists['commented'])} commented)")
        print("=" * 80)
        
        # Show by sections
        for section, section_playlists in playlists['sections'].items():
            if section_filter and section_filter.lower() not in section.lower():
                continue
                
            if section_playlists:
                print(f"\n{section}")
                print("-" * 60)
                
                for playlist in section_playlists:
                    print(f"  ✅ {playlist['url']}")
                    if playlist['comment']:
                        print(f"      📝 {playlist['comment']}")
                    print(f"      📍 Line {playlist['line_num']}")
                    print()
        
        # Show commented playlists if requested
        if show_commented and playlists['commented']:
            print(f"\n💬 COMMENTED OUT PLAYLISTS ({len(playlists['commented'])})")
            print("-" * 60)
            for playlist in playlists['commented']:
                print(f"  ⏸️  {playlist['url']}")
                if playlist['comment']:
                    print(f"      📝 {playlist['comment']}")
                print(f"      📁 {playlist['section']}")
                print(f"      📍 Line {playlist['line_num']}")
                print()
    
    def show_stats(self):
        """Show comprehensive playlist statistics."""
        playlists = self.load_playlists()
        
        print("📊 CURATED PLAYLISTS STATISTICS")
        print("=" * 50)
        print(f"📁 Total Active Playlists: {len(playlists['active'])}")
        print(f"💬 Commented Out Playlists: {len(playlists['commented'])}")
        print(f"📂 Sections: {len(playlists['sections'])}")
        
        print(f"\n📁 SECTION BREAKDOWN")
        print("-" * 30)
        for section, section_playlists in playlists['sections'].items():
            count = len(section_playlists)
            if count > 0:
                print(f"  {section}: {count} playlists")
        
        print(f"\n📄 FILE INFO")
        print("-" * 30)
        print(f"  File: {self.playlist_file}")
        print(f"  Size: {self.playlist_file.stat().st_size} bytes")
        print(f"  Modified: {datetime.fromtimestamp(self.playlist_file.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')}")
    
    def remove_playlist(self, url_or_id: str):
        """Remove a playlist from the file."""
        playlist_id = self.extract_playlist_id(url_or_id)
        if not playlist_id:
            print(f"❌ Invalid playlist identifier: {url_or_id}")
            return False
        
        # Read current file
        with open(self.playlist_file, 'r') as f:
            lines = f.readlines()
        
        # Find and remove the playlist
        removed = False
        new_lines = []
        
        for line in lines:
            if playlist_id in line:
                print(f"🗑️  Removing: {line.strip()}")
                removed = True
            else:
                new_lines.append(line)
        
        if removed:
            # Write back to file
            with open(self.playlist_file, 'w') as f:
                f.writelines(new_lines)
            print(f"✅ Playlist removed successfully")
            return True
        else:
            print(f"❌ Playlist not found: {playlist_id}")
            return False


def run_phase1(playlist_urls: list = None, limit: int = None):
    """Phase 1: Scrape playlists and songs data."""
    print("🎵 PHASE 1: Scraping playlists and songs...")
    
    # Use curated playlists file if no URLs provided
    if not playlist_urls:
        manager = CuratedPlaylistManager()
        playlist_urls = manager.get_active_urls()
        
        if not playlist_urls:
            print("❌ No active playlists found. Use 'python main.py playlists add <url>' to add playlists.")
            return False
        
        print(f"   📊 Using {len(playlist_urls)} active playlists from curated file")
    
    from phase1.scrapers.playlist_scraper_v4_timeseries import TimeSeriesPlaylistScraper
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
    
    from phase2.aggregators.optimized_credit_aggregator import OptimizedCreditAggregator
    from core.database.connection import db_manager
    
    # Get songs to process
    if song_ids:
        # Process specific songs
        placeholders = ','.join(['?' for _ in song_ids])
        query = f"SELECT id, title, artist_name FROM songs WHERE id IN ({placeholders}) ORDER BY id"
        songs = db_manager.execute_query(query, tuple(song_ids), fetch='all')
    else:
        # Process all songs that don't have credits yet
        query = """
            SELECT s.id, s.title, s.artist_name 
            FROM songs s 
            LEFT JOIN song_credits sc ON s.id = sc.song_id 
            WHERE sc.song_id IS NULL 
            ORDER BY s.id
        """
        songs = db_manager.execute_query(query, fetch='all')
    
    if not songs:
        print("   ℹ️  No songs to process (all songs already have credits)")
        return True
    
    print(f"   🎯 Processing {len(songs)} songs...")
    
    # Initialize the optimized aggregator
    aggregator = OptimizedCreditAggregator(use_vision=True, debug=False)
    
    success_count = 0
    failed_count = 0
    
    try:
        for i, (song_id, title, artist) in enumerate(songs, 1):
            print(f"\n   [{i}/{len(songs)}] Processing: '{title}' by {artist}")
            
            try:
                # Get credits
                credits = aggregator.get_credits(title, artist)
                
                if credits and credits.get('source') != 'failed':
                    # Parse writers and producers
                    writers_str = credits.get('writers', '')
                    producers_str = credits.get('producers', '')
                    
                    if writers_str and writers_str != 'Information not available':
                        writers = [w.strip() for w in writers_str.split(',') if w.strip()]
                        _store_credits(song_id, writers, 'writer', credits['source'])
                    
                    if producers_str and producers_str != 'Information not available':
                        producers = [p.strip() for p in producers_str.split(',') if p.strip()]
                        _store_credits(song_id, producers, 'producer', credits['source'])
                    
                    success_count += 1
                    print(f"      ✅ Success: {len(writers if writers_str != 'Information not available' else [])} writers, {len(producers if producers_str != 'Information not available' else [])} producers")
                else:
                    failed_count += 1
                    print(f"      ❌ Failed: No credits found")
                
            except Exception as e:
                failed_count += 1
                print(f"      ❌ Error: {e}")
                
            # Small delay to be respectful
            time.sleep(0.5)
            
    finally:
        aggregator.close()
    
    print(f"\n📊 PHASE 2 COMPLETE!")
    print(f"   ✅ Successfully processed: {success_count} songs")
    print(f"   ❌ Failed: {failed_count} songs")
    print(f"   📈 Success rate: {success_count/(success_count + failed_count)*100:.1f}%")
    
    return True


def _store_credits(song_id: int, names: list, credit_type: str, source: str):
    """Store credits in the database."""
    from core.database.connection import db_manager
    import time
    
    for name in names:
        if not name or len(name.strip()) < 2:
            continue
            
        normalized_name = name.strip().lower()
        
        # Check if songwriter exists
        songwriter_query = "SELECT id FROM songwriters WHERE normalized_name = ?"
        songwriter_result = db_manager.execute_query(songwriter_query, (normalized_name,), fetch='one')
        
        if songwriter_result:
            songwriter_id = songwriter_result[0]
        else:
            # Create new songwriter
            insert_songwriter_query = """
                INSERT INTO songwriters (name, normalized_name, created_at, updated_at)
                VALUES (?, ?, datetime('now'), datetime('now'))
            """
            songwriter_id = db_manager.execute_query(insert_songwriter_query, (name.strip(), normalized_name))
        
        # Check if credit already exists
        credit_check_query = """
            SELECT id FROM song_credits 
            WHERE song_id = ? AND songwriter_id = ? AND credit_type = ?
        """
        existing_credit = db_manager.execute_query(credit_check_query, (song_id, songwriter_id, credit_type), fetch='one')
        
        if not existing_credit:
            # Insert new credit
            insert_credit_query = """
                INSERT INTO song_credits (song_id, songwriter_id, credit_type, source, created_at)
                VALUES (?, ?, ?, ?, datetime('now'))
            """
            db_manager.execute_query(insert_credit_query, (song_id, songwriter_id, credit_type, source))


def run_weekly_collection(playlists: str = None, skip_phase1: bool = False, skip_phase2: bool = False):
    """Run the complete weekly data collection process."""
    print("🚀 WEEKLY DATA COLLECTION")
    print("=" * 40)
    
    # Show current playlist status
    manager = CuratedPlaylistManager()
    manager.show_stats()
    print()
    
    success = True
    
    # Phase 1: Playlist scraping
    if not skip_phase1:
        playlist_urls = []
        if playlists:
            if playlists.startswith('http'):
                playlist_urls = [playlists]
            else:
                # Read from specified file
                with open(playlists) as f:
                    playlist_urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        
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
    from phase4.publisher_finder import main as publisher_main
    print("🏢 Finding publishers...")
    publisher_main()


def setup_database():
    """Initialize or reset the database."""
    from core.database.database_migration_timeseries import main as setup_main
    print("🗄️ Setting up database...")
    setup_main()


def query_database(query: str = None):
    """Query the database interactively."""
    from core.database.database_query import main as query_main
    print("🔍 Opening database query interface...")
    query_main()


def main():
    """Main command-line interface."""
    parser = argparse.ArgumentParser(
        description="ARI Music Industry Data Project - Professional CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Setup and basic operations
  python main.py setup                              # Initialize database
  python main.py weekly                             # Run weekly collection
  
  # Playlist management (works with curated_playlists_corrected.txt)
  python main.py playlists add <url>                # Add playlist to curated file
  python main.py playlists add <url> --comment "Description" --section charts
  python main.py playlists list                     # List all playlists
  python main.py playlists list --commented         # Include commented playlists
  python main.py playlists stats                    # Show file statistics
  python main.py playlists remove <url_or_id>       # Remove playlist
  
  # Phase-specific operations
  python main.py phase1                             # Scrape playlists
  python main.py phase2                             # Extract credits
  python main.py query                              # Interactive database query
        """
    )
    
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Enable verbose logging')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Setup command
    setup_parser = subparsers.add_parser('setup', help='Setup database')
    
    # Playlist management commands
    playlists_parser = subparsers.add_parser('playlists', help='Manage curated playlists file')
    playlists_subparsers = playlists_parser.add_subparsers(dest='playlist_action', help='Playlist actions')
    
    # Add playlist
    add_parser = playlists_subparsers.add_parser('add', help='Add playlist to curated file')
    add_parser.add_argument('url', help='Spotify playlist URL')
    add_parser.add_argument('--comment', '-c', help='Comment/description for the playlist')
    add_parser.add_argument('--section', '-s', choices=['charts', 'rap', 'new music', 'discovery', 'genre', 'viral'], 
                           help='Section to add playlist to')
    
    # List playlists
    list_parser = playlists_subparsers.add_parser('list', help='List playlists in curated file')
    list_parser.add_argument('--section', '-s', help='Filter by section')
    list_parser.add_argument('--commented', action='store_true', help='Show commented out playlists too')
    
    # Remove playlist
    remove_parser = playlists_subparsers.add_parser('remove', help='Remove playlist from curated file')
    remove_parser.add_argument('url_or_id', help='Playlist URL or ID to remove')
    
    # Show stats
    stats_parser = playlists_subparsers.add_parser('stats', help='Show curated playlists file statistics')
    
    # Weekly run command (both phases)
    weekly_parser = subparsers.add_parser('weekly', help='Run weekly data collection (both phases)')
    weekly_parser.add_argument('--playlists', '-p', 
                              help='File containing playlist URLs (default: curated_playlists_corrected.txt)')
    weekly_parser.add_argument('--skip-phase1', action='store_true',
                              help='Skip Phase 1 (playlist scraping)')
    weekly_parser.add_argument('--skip-phase2', action='store_true', 
                              help='Skip Phase 2 (credit aggregation)')
    
    # Phase 1: Playlist scraping
    phase1_parser = subparsers.add_parser('phase1', help='Phase 1: Scrape playlists and songs')
    phase1_parser.add_argument('--playlists', '-p', 
                              help='File containing playlist URLs or single URL (default: curated_playlists_corrected.txt)')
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
    
    # Handle commands
    if args.command == 'setup':
        setup_database()
    
    elif args.command == 'playlists':
        manager = CuratedPlaylistManager()
        
        if args.playlist_action == 'add':
            manager.add_playlist(args.url, args.comment, args.section)
        elif args.playlist_action == 'list':
            manager.list_playlists(args.section, args.commented)
        elif args.playlist_action == 'remove':
            manager.remove_playlist(args.url_or_id)
        elif args.playlist_action == 'stats':
            manager.show_stats()
        else:
            print("❌ Please specify a playlist action: add, list, remove, or stats")
    
    elif args.command == 'weekly':
        run_weekly_collection(args.playlists, args.skip_phase1, args.skip_phase2)
    
    elif args.command == 'phase1':
        playlist_urls = []
        if args.playlists:
            if args.playlists.startswith('http'):
                playlist_urls = [args.playlists]
            else:
                with open(args.playlists) as f:
                    playlist_urls = [line.split('#')[0].strip() for line in f if line.strip() and not line.startswith('#') and line.split('#')[0].strip()]
        
        run_phase1(playlist_urls, args.limit)
    
    elif args.command == 'phase2':
        song_ids = []
        if args.songs:
            song_ids = [s.strip() for s in args.songs.split(',')]
        
        run_phase2(song_ids)
    
    elif args.command == 'data':
        if args.data_type == 'publishers':
            writers = []
            if args.writers:
                writers = [w.strip() for w in args.writers.split(',')]
            find_publishers(writers)
        elif args.data_type == 'labels':
            print("🏷️ Record label finding coming soon!")
        else:
            print("❌ Please specify a data type: publishers or labels")
    
    elif args.command == 'query':
        query_database(args.sql)
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main() 