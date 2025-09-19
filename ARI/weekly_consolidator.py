#!/usr/bin/env python3
"""
Weekly JSON Consolidator - Phase 1 Revolutionary System
Creates organized weekly JSON files from individual playlist extractions
"""

import os
import sys
import json
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

class WeeklyConsolidator:
    """
    Consolidates individual playlist JSON files into organized weekly structure
    """
    
    def __init__(self):
        self.session_stats = {
            'files_processed': 0,
            'playlists_consolidated': 0,
            'total_tracks': 0,
            'folders_created': 0
        }
    
    def load_session_metadata(self, session_folder: str) -> Dict:
        """Extract session metadata from individual JSON files"""
        session_path = Path(session_folder)
        json_files = [f for f in session_path.glob('*.json') if 'session_summary' not in f.name]
        
        if not json_files:
            return {}
        
        # Load first file to get session info
        with open(json_files[0], 'r', encoding='utf-8') as f:
            sample_data = json.load(f)
        
        return sample_data.get('extraction_session', {})
    
    def categorize_playlists(self, session_folder: str) -> Dict[str, List[Dict]]:
        """Group playlist files by their categories"""
        session_path = Path(session_folder)
        json_files = [f for f in session_path.glob('*.json') if 'session_summary' not in f.name]
        
        folders = {}
        
        for json_file in json_files:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    playlist_data = json.load(f)
                
                # Extract category and playlist info
                category = playlist_data.get('extraction_session', {}).get('category', 'Unknown')
                playlist_info = playlist_data.get('playlist_info', {})
                tracks = playlist_data.get('tracks', [])
                
                # Clean category name for folder structure
                folder_name = self.clean_folder_name(category)
                
                if folder_name not in folders:
                    folders[folder_name] = []
                
                folders[folder_name].append({
                    'playlist_name': playlist_info.get('name', 'Unknown Playlist'),
                    'spotify_id': playlist_info.get('spotify_playlist_id'),
                    'url': playlist_info.get('url'),
                    'track_count': len(tracks),
                    'tracks': tracks,
                    'extraction_method': playlist_info.get('extraction_method'),
                    'success_rate': playlist_info.get('success_rate')
                })
                
                self.session_stats['files_processed'] += 1
                self.session_stats['playlists_consolidated'] += 1
                self.session_stats['total_tracks'] += len(tracks)
                
            except Exception as e:
                print(f"⚠️ Error processing {json_file.name}: {e}")
        
        self.session_stats['folders_created'] = len(folders)
        return folders
    
    def clean_folder_name(self, category: str) -> str:
        """Clean category name for better folder structure"""
        # Remove common suffixes and clean up
        cleaned = category.replace(' - EDITORIAL URLS', '')
        
        # Map to cleaner names
        folder_mappings = {
            'RAP FOLDER': 'RAP_FOLDER',
            'CHARTS FOLDER': 'CHARTS_FOLDER', 
            'NEW MUSIC FRIDAY & MORE FOLDER': 'NEW_MUSIC_FOLDER',
            'OTHER GENRES': 'OTHER_GENRES'
        }
        
        return folder_mappings.get(cleaned, cleaned.replace(' ', '_').upper())
    
    def create_weekly_json(self, session_folder: str, output_filename: str = None) -> str:
        """Create the consolidated weekly JSON file"""
        print(f"🗂️ CREATING WEEKLY CONSOLIDATED JSON")
        print("=" * 50)
        
        # Get session metadata
        session_metadata = self.load_session_metadata(session_folder)
        
        # Categorize playlists by folders
        folders = self.categorize_playlists(session_folder)
        
        if not folders:
            print("❌ No playlists found to consolidate")
            return None
        
        # Generate output filename if not provided
        if not output_filename:
            session_name = session_metadata.get('session_name', 'Unknown_Session')
            timestamp = datetime.now().strftime('%Y%m%d')
            output_filename = f"weekly_extraction_{timestamp}.json"
        
        # Create consolidated structure
        weekly_data = {
            "extraction_session": {
                "session_name": session_metadata.get('session_name', 'Weekly Consolidation'),
                "extraction_timestamp": session_metadata.get('extraction_timestamp', datetime.now().isoformat()),
                "consolidation_timestamp": datetime.now().isoformat(),
                "method": "Phase 1 Revolutionary System - Weekly Consolidation",
                "source_folder": session_folder,
                "statistics": {
                    "total_folders": self.session_stats['folders_created'],
                    "total_playlists": self.session_stats['playlists_consolidated'],
                    "total_tracks": self.session_stats['total_tracks'],
                    "files_processed": self.session_stats['files_processed']
                }
            },
            "folders": {}
        }
        
        # Add each folder with its playlists
        for folder_name, playlists in folders.items():
            weekly_data["folders"][folder_name] = {
                "folder_name": folder_name,
                "playlist_count": len(playlists),
                "total_tracks_in_folder": sum(p['track_count'] for p in playlists),
                "playlists": {}
            }
            
            # Add each playlist in the folder
            for playlist in playlists:
                playlist_name = playlist['playlist_name']
                weekly_data["folders"][folder_name]["playlists"][playlist_name] = {
                    "playlist_info": {
                        "name": playlist_name,
                        "spotify_id": playlist['spotify_id'],
                        "url": playlist['url'],
                        "track_count": playlist['track_count'],
                        "extraction_method": playlist['extraction_method'],
                        "success_rate": playlist['success_rate']
                    },
                    "tracks": playlist['tracks']
                }
        
        # Save consolidated file
        output_path = os.path.join(session_folder, output_filename)
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(weekly_data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ CONSOLIDATION COMPLETE!")
            print(f"📁 Folders processed: {self.session_stats['folders_created']}")
            print(f"📋 Playlists consolidated: {self.session_stats['playlists_consolidated']}")
            print(f"🎵 Total tracks: {self.session_stats['total_tracks']:,}")
            print(f"💾 Saved to: {output_path}")
            
            return output_path
            
        except Exception as e:
            print(f"❌ Failed to save consolidated file: {e}")
            return None
    
    def display_folder_summary(self, folders: Dict[str, List[Dict]]):
        """Display a summary of the folder structure"""
        print(f"\n📊 FOLDER STRUCTURE SUMMARY:")
        print("=" * 40)
        
        for folder_name, playlists in folders.items():
            total_tracks = sum(p['track_count'] for p in playlists)
            print(f"\n📂 {folder_name}")
            print(f"   📋 Playlists: {len(playlists)}")
            print(f"   🎵 Total tracks: {total_tracks}")
            
            for playlist in playlists:
                print(f"      • {playlist['playlist_name']} ({playlist['track_count']} tracks)")

def main():
    """Main function with command line interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Weekly JSON Consolidator - Phase 1 Revolutionary System')
    parser.add_argument('session_folder', help='Path to session folder containing individual JSON files')
    parser.add_argument('--output-name', help='Custom output filename for consolidated JSON')
    parser.add_argument('--summary-only', action='store_true', help='Only show folder summary, don\'t create file')
    
    args = parser.parse_args()
    
    consolidator = WeeklyConsolidator()
    
    if args.summary_only:
        print("📊 FOLDER SUMMARY MODE")
        folders = consolidator.categorize_playlists(args.session_folder)
        consolidator.display_folder_summary(folders)
        return
    
    # Create consolidated weekly JSON
    output_file = consolidator.create_weekly_json(args.session_folder, args.output_name)
    
    if output_file:
        print(f"\n🎯 NEXT STEPS:")
        print(f"   ✅ Individual JSON files: Available for database integration")
        print(f"   ✅ Consolidated weekly file: Ready for analysis")
        print(f"   📊 Use individual files for database population")
        print(f"   📈 Use weekly file for reporting and analysis")
    else:
        print(f"\n❌ CONSOLIDATION FAILED!")

if __name__ == "__main__":
    main() 