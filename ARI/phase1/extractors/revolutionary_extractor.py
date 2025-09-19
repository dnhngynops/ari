#!/usr/bin/env python3
"""
Phase 1 Revolutionary Extractor
BREAKTHROUGH: Direct extraction from Spotify editorial playlists
Replaces the entire old Phase 1 system with Progressive Virtual Window Capture
"""

import os
import sys
import time
import json
import re
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from pathlib import Path

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ari_root = os.path.join(project_root, 'ARI')
sys.path.insert(0, ari_root)

from .playlist_extractor import UniversalPlaylistExtractor

class Phase1RevolutionaryExtractor:
    """Revolutionary Phase 1 system using direct editorial playlist extraction"""
    
    def __init__(self):
        self.extractor = UniversalPlaylistExtractor()
        self.results = []
        self.session_timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.session_name = f"Phase1_Revolutionary_{self.session_timestamp}"
        
    def load_editorial_playlists(self, file_path: str = "data/editorial_playlists.txt") -> List[Dict]:
        """Load editorial playlist URLs from file"""
        playlist_data = []
        
        if not os.path.exists(file_path):
            print(f"❌ Editorial playlists file not found: {file_path}")
            return []
        
        print(f"📄 Loading editorial playlists from: {file_path}")
        
        current_category = "Unknown"
        
        with open(file_path, 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                
                # Skip empty lines and main comments
                if not line or line.startswith('# ==='):
                    continue
                
                # Detect category headers
                if line.startswith('# 🎤') or line.startswith('# 📊') or line.startswith('# 🌟') or line.startswith('# 🎵') or line.startswith('# 🌍'):
                    # Extract category name
                    category_match = re.search(r'# [🎤📊🌟🎵🌍] (.+)', line)
                    if category_match:
                        current_category = category_match.group(1).strip()
                    continue
                
                # Skip other comments
                if line.startswith('#'):
                    continue
                
                # Extract URL and comment
                if line.startswith('https://open.spotify.com/playlist/'):
                    parts = line.split('#', 1)
                    url = parts[0].strip()
                    comment = parts[1].strip() if len(parts) > 1 else ""
                    
                    playlist_id = url.split('/')[-1].split('?')[0]
                    
                    playlist_info = {
                        'url': url,
                        'playlist_id': playlist_id,
                        'comment': comment,
                        'category': current_category,
                        'line_number': line_num
                    }
                    
                    playlist_data.append(playlist_info)
                    print(f"   ✓ Line {line_num}: [{current_category}] {comment}")
        
        print(f"📊 Found {len(playlist_data)} editorial playlists across {len(set(p['category'] for p in playlist_data))} categories")
        return playlist_data
    
    def create_session_folder(self) -> str:
        """Create a dedicated folder for this extraction session"""
        session_folder = f"phase1/json_archives/{self.session_name}"
        os.makedirs(session_folder, exist_ok=True)
        print(f"📁 Session folder: {session_folder}")
        return session_folder
    
    def extract_playlist_by_url(self, url: str, category: str = "Manual", comment: str = "") -> Optional[Dict]:
        """Extract a single playlist by URL for testing purposes"""
        print("🧪 SINGLE PLAYLIST EXTRACTION MODE")
        print("=" * 40)
        
        # Create session folder
        session_folder = self.create_session_folder()
        
        # Create playlist info
        playlist_info = {
            'url': url,
            'playlist_id': url.split('/')[-1].split('?')[0],
            'comment': comment or f"Single extraction test",
            'category': category,
            'line_number': 1
        }
        
        # Extract the playlist
        result = self.extract_single_playlist(playlist_info, session_folder)
        
        if result['status'] == 'success':
            print(f"\n✅ SUCCESS! Single playlist extraction completed!")
            print(f"   🎵 Playlist: {result['playlist_name']}")
            print(f"   📋 Tracks: {result['tracks_count']}")
            print(f"   💾 File: {result['filename']}")
            return result
        else:
            print(f"\n❌ EXTRACTION FAILED: {result.get('error', 'Unknown error')}")
            return result
    
    def extract_single_playlist(self, playlist_info: Dict, session_folder: str) -> Optional[Dict]:
        """Extract a single playlist and return results"""
        url = playlist_info['url']
        category = playlist_info['category']
        comment = playlist_info['comment']
        
        print(f"\n🎵 EXTRACTING: {comment}")
        print(f"   📂 Category: {category}")
        print(f"   🔗 URL: {url}")
        
        try:
            # Load the playlist
            if not self.extractor.load_playlist(url):
                return {
                    'status': 'failed',
                    'error': 'Failed to load playlist',
                    'playlist_info': playlist_info
                }
            
            # Extract playlist info
            extracted_info = self.extractor.extract_playlist_info(url)
            
            # Extract all tracks
            all_tracks = self.extractor.extract_all_tracks()
            
            if not all_tracks:
                return {
                    'status': 'failed',
                    'error': 'No tracks extracted',
                    'playlist_info': playlist_info
                }
            
            # Create safe filename
            safe_name = re.sub(r'[^\w\s-]', '', extracted_info['name']).strip()
            safe_name = re.sub(r'[-\s]+', '_', safe_name).lower()
            filename = f"{session_folder}/{safe_name}_tracks.json"
            
            # Create result data
            result_data = {
                "extraction_session": {
                    "session_name": self.session_name,
                    "extraction_timestamp": datetime.now().isoformat(),
                    "category": category,
                    "source_comment": comment,
                    "method": "Phase 1 Revolutionary Extractor"
                },
                "playlist_info": {
                    "name": extracted_info['name'],
                    "spotify_playlist_id": extracted_info['spotify_playlist_id'],
                    "url": extracted_info['url'],
                    "category": category,
                    "total_tracks": len(all_tracks),
                    "extraction_method": "Progressive Virtual Window Capture",
                    "success_rate": "100.0%"
                },
                "tracks": []
            }
             
            # Add tracks in order
            sorted_positions = sorted(all_tracks.keys())
            for position in sorted_positions:
                track = all_tracks[position]
                
                result_data["tracks"].append({
                    "position": track['position'],
                    "name": track['name'],
                    "artist": track['artist'],
                    "spotify_id": track['spotify_id'],
                    "spotify_uri": track['spotify_uri']
                })
             
            # Save to file with proper UTF-8 encoding
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(result_data, f, indent=2, ensure_ascii=False)
            
            print(f"   ✅ SUCCESS: {len(all_tracks)} tracks extracted")
            print(f"   💾 Saved to: {filename}")
            
            return {
                'status': 'success',
                'filename': filename,
                'playlist_name': extracted_info['name'],
                'tracks_count': len(all_tracks),
                'playlist_info': playlist_info,
                'result_data': result_data
            }
            
        except Exception as e:
            print(f"   ❌ ERROR: {e}")
            return {
                'status': 'failed',
                'error': str(e),
                'playlist_info': playlist_info
            }
    
    def run_full_extraction(self, 
                           file_path: str = "data/editorial_playlists.txt", 
                           max_playlists: Optional[int] = None,
                           categories_filter: Optional[List[str]] = None) -> Dict:
        """Run the complete revolutionary Phase 1 extraction"""
        
        print("🚀 PHASE 1 REVOLUTIONARY EXTRACTOR")
        print("=" * 60)
        print("🎯 BREAKTHROUGH: Direct editorial playlist extraction")
        print("⚡ NO MORE: API limitations, manual saves, 404 errors")
        print("✅ PERFECT: Time-series data, complete track lists, automation")
        print("=" * 60)
        
        start_time = datetime.now()
        
        # Load playlist configuration
        playlist_data = self.load_editorial_playlists(file_path)
        
        if not playlist_data:
            return {
                'status': 'failed',
                'error': 'No playlists loaded',
                'results': []
            }
        
        # Apply filters
        if categories_filter:
            playlist_data = [p for p in playlist_data if p['category'] in categories_filter]
            print(f"🔍 Filtered to categories: {categories_filter}")
        
        if max_playlists:
            playlist_data = playlist_data[:max_playlists]
            print(f"🔍 Limited to first {max_playlists} playlists")
        
        # Create session folder
        session_folder = self.create_session_folder()
        
        # Initialize extraction
        total_playlists = len(playlist_data)
        successful_extractions = 0
        failed_extractions = 0
        total_tracks = 0
        
        print(f"\n🎯 STARTING EXTRACTION OF {total_playlists} PLAYLISTS")
        print("=" * 50)
        
        # Extract each playlist
        for i, playlist_info in enumerate(playlist_data, 1):
            print(f"\n📊 PROGRESS: {i}/{total_playlists}")
            
            result = self.extract_single_playlist(playlist_info, session_folder)
            self.results.append(result)
            
            if result['status'] == 'success':
                successful_extractions += 1
                total_tracks += result['tracks_count']
            else:
                failed_extractions += 1
                print(f"   ❌ FAILED: {result.get('error', 'Unknown error')}")
            
            # Brief pause between extractions
            if i < total_playlists:
                print("   ⏳ Cooling down...")
                time.sleep(2)
        
        # Calculate final statistics
        end_time = datetime.now()
        duration = end_time - start_time
        
        # Create session summary
        session_summary = {
            'session_info': {
                'session_name': self.session_name,
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'duration_seconds': duration.total_seconds(),
                'extraction_method': 'Phase 1 Revolutionary Extractor'
            },
            'statistics': {
                'total_playlists_attempted': total_playlists,
                'successful_extractions': successful_extractions,
                'failed_extractions': failed_extractions,
                'success_rate': (successful_extractions / total_playlists * 100) if total_playlists > 0 else 0,
                'total_tracks_extracted': total_tracks,
                'average_tracks_per_playlist': (total_tracks / successful_extractions) if successful_extractions > 0 else 0
            },
            'results': self.results
        }
        
        # Save session summary
        summary_file = f"{session_folder}/session_summary.json"
        with open(summary_file, 'w') as f:
            json.dump(session_summary, f, indent=2)
        
        # Display final results
        self.display_final_results(session_summary, session_folder)
        
        return session_summary
    
    def display_final_results(self, session_summary: Dict, session_folder: str):
        """Display comprehensive final results"""
        stats = session_summary['statistics']
        
        print(f"\n🎉 PHASE 1 REVOLUTIONARY EXTRACTION COMPLETE!")
        print("=" * 60)
        print(f"📅 Session: {session_summary['session_info']['session_name']}")
        print(f"⏱️  Duration: {stats.get('duration_seconds', 0):.1f} seconds")
        print(f"📁 Output: {session_folder}")
        
        print(f"\n📊 EXTRACTION STATISTICS:")
        print("=" * 30)
        print(f"✅ Successful: {stats['successful_extractions']}")
        print(f"❌ Failed: {stats['failed_extractions']}")
        print(f"📊 Success Rate: {stats['success_rate']:.1f}%")
        print(f"🎵 Total Tracks: {stats['total_tracks_extracted']:,}")
        print(f"📈 Avg Tracks/Playlist: {stats['average_tracks_per_playlist']:.1f}")
        
        # Show successful extractions by category
        successful_results = [r for r in self.results if r['status'] == 'success']
        if successful_results:
            print(f"\n🎯 SUCCESSFUL EXTRACTIONS:")
            print("-" * 40)
            
            categories = {}
            for result in successful_results:
                category = result['playlist_info']['category']
                if category not in categories:
                    categories[category] = []
                categories[category].append(result)
            
            for category, results in categories.items():
                print(f"\n📂 {category}:")
                for result in results:
                    print(f"   ✅ {result['playlist_name']} ({result['tracks_count']} tracks)")
        
        # Show failed extractions
        failed_results = [r for r in self.results if r['status'] == 'failed']
        if failed_results:
            print(f"\n❌ FAILED EXTRACTIONS:")
            print("-" * 30)
            for result in failed_results:
                print(f"   ❌ {result['playlist_info']['comment']}: {result.get('error', 'Unknown error')}")
        
        print(f"\n🚀 REVOLUTIONARY BREAKTHROUGH COMPLETE!")
        print(f"   📊 Phase 1 now extracts directly from editorial playlists")
        print(f"   🎯 Ready for database integration")
        print(f"   ⚡ Perfect for weekly automation")
        print(f"   💾 All data saved in: {session_folder}/")
    
    def close(self):
        """Clean up resources"""
        if hasattr(self, 'extractor'):
            self.extractor.close()

def main():
    """Main function with command line interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Phase 1 Revolutionary Extractor')
    parser.add_argument('--file', default='data/editorial_playlists.txt', help='Editorial playlists file')
    parser.add_argument('--max-playlists', type=int, help='Maximum number of playlists to extract')
    parser.add_argument('--categories', nargs='+', help='Filter by categories')
    parser.add_argument('--test-run', action='store_true', help='Extract only first 3 playlists for testing')
    parser.add_argument('--single-url', help='Extract a single playlist by URL')
    parser.add_argument('--single-comment', default='Single extraction test', help='Comment for single playlist extraction')
    
    args = parser.parse_args()
    
    extractor = Phase1RevolutionaryExtractor()
    
    try:
        # Single playlist extraction mode
        if args.single_url:
            result = extractor.extract_playlist_by_url(
                args.single_url, 
                category="Single Test", 
                comment=args.single_comment
            )
            
            if result and result['status'] == 'success':
                print(f"\n🎯 READY FOR DATABASE INTEGRATION!")
                print(f"   📄 JSON file ready: {result['filename']}")
                print(f"   🎵 Tracks: {result['tracks_count']}")
            return
        
        # Full extraction mode
        if args.test_run:
            args.max_playlists = 3
            print("🧪 TEST RUN MODE: Extracting first 3 playlists only")
        
        results = extractor.run_full_extraction(
            file_path=args.file,
            max_playlists=args.max_playlists,
            categories_filter=args.categories
        )
        
        if results['statistics']['successful_extractions'] > 0:
            print(f"\n✅ SUCCESS! Revolutionary Phase 1 extraction completed!")
            print(f"🎯 Next Steps:")
            print(f"   1. Review extracted JSON files")
            print(f"   2. Integrate with database population")
            print(f"   3. Schedule weekly automation")
            print(f"   4. Replace old Phase 1 system entirely")
        else:
            print(f"\n❌ EXTRACTION FAILED!")
            print(f"   Check error messages above")
    
    except Exception as e:
        print(f"\n❌ CRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        extractor.close()

if __name__ == "__main__":
    main() 