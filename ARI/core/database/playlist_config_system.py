#!/usr/bin/env python3
"""
Playlist Configuration System
Manage playlist collections with smart categorization and scheduling
"""

import json
import os
from typing import Dict, List
from dataclasses import asdict
from phase1.scrapers.enhanced_playlist_framework import PlaylistConfig, PlaylistType, PlaylistCategorizer

class PlaylistConfigManager:
    """Manage playlist configurations with JSON files"""
    
    def __init__(self, config_file: str = "playlist_configs.json"):
        self.config_file = config_file
        self.configs: Dict[str, PlaylistConfig] = {}
        self.load_configs()
    
    def create_sample_config(self):
        """Create a sample configuration file"""
        sample_configs = {
            # Chart-based playlists (weekly updates, moderate changes)
            "charts": [
                {
                    "name": "Today's Top Hits",
                    "spotify_id": "37i9dQZF1DXcBWIGoYBM5M",
                    "url": "https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M",
                    "playlist_type": "chart_based",
                    "expected_size": 50,
                    "update_frequency": "weekly",
                    "max_change_threshold": 0.3,
                    "min_change_threshold": 0.05,
                    "description": "Spotify's flagship chart playlist"
                },
                {
                    "name": "Global Top 50",
                    "spotify_id": "37i9dQZF1DXcBWIGoYBM5M",
                    "url": "https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M",
                    "playlist_type": "chart_based",
                    "expected_size": 50,
                    "update_frequency": "weekly",
                    "max_change_threshold": 0.25,
                    "min_change_threshold": 0.05,
                    "description": "Global music charts"
                }
            ],
            
            # Editorial playlists (high refresh rate)
            "editorial": [
                {
                    "name": "New Music Friday",
                    "spotify_id": "37i9dQZF1DX0XUsuxWHRQd",
                    "url": "https://open.spotify.com/playlist/37i9dQZF1DX0XUsuxWHRQd",
                    "playlist_type": "editorial",
                    "expected_size": 100,
                    "update_frequency": "weekly",
                    "max_change_threshold": 0.8,
                    "min_change_threshold": 0.4,
                    "description": "Weekly new releases"
                },
                {
                    "name": "Fresh Finds",
                    "spotify_id": "37i9dQZF1DWWGFQLoP9qlv",
                    "url": "https://open.spotify.com/playlist/37i9dQZF1DWWGFQLoP9qlv",
                    "playlist_type": "editorial",
                    "expected_size": 50,
                    "update_frequency": "weekly",
                    "max_change_threshold": 0.9,
                    "min_change_threshold": 0.5,
                    "description": "Emerging artists and songs"
                }
            ],
            
            # Viral/Trending (daily updates, moderate changes)
            "viral": [
                {
                    "name": "Viral 50 - Global",
                    "spotify_id": "37i9dQZF1DX2L0iB23Enbq",
                    "url": "https://open.spotify.com/playlist/37i9dQZF1DX2L0iB23Enbq",
                    "playlist_type": "viral_trending",
                    "expected_size": 50,
                    "update_frequency": "daily",
                    "max_change_threshold": 0.4,
                    "min_change_threshold": 0.1,
                    "description": "Most viral tracks globally"
                }
            ],
            
            # Genre-focused (weekly updates, low-moderate changes)
            "genre": [
                {
                    "name": "Hip Hop Central",
                    "spotify_id": "37i9dQZF1DX0XUsuxWHRQd",
                    "url": "https://open.spotify.com/playlist/37i9dQZF1DX0XUsuxWHRQd",
                    "playlist_type": "genre_focused",
                    "expected_size": 75,
                    "update_frequency": "weekly",
                    "max_change_threshold": 0.25,
                    "min_change_threshold": 0.05,
                    "description": "Best of hip hop"
                },
                {
                    "name": "Pop Rising",
                    "spotify_id": "37i9dQZF1DXaXB8fQg7xif",
                    "url": "https://open.spotify.com/playlist/37i9dQZF1DXaXB8fQg7xif",
                    "playlist_type": "genre_focused",
                    "expected_size": 50,
                    "update_frequency": "weekly",
                    "max_change_threshold": 0.3,
                    "min_change_threshold": 0.1,
                    "description": "Emerging pop artists"
                }
            ]
        }
        
        # Save sample config
        with open("sample_playlist_configs.json", 'w') as f:
            json.dump(sample_configs, f, indent=2)
        
        print(f"✅ Created sample configuration: sample_playlist_configs.json")
        print("📝 Edit this file to customize your playlist collection")
        
        return sample_configs
    
    def load_configs(self):
        """Load configurations from JSON file"""
        if not os.path.exists(self.config_file):
            print(f"⚠️ Configuration file {self.config_file} not found")
            return
        
        try:
            with open(self.config_file, 'r') as f:
                data = json.load(f)
            
            # Parse configurations
            for category, playlists in data.items():
                for playlist_data in playlists:
                    config = PlaylistConfig(
                        name=playlist_data['name'],
                        spotify_id=playlist_data['spotify_id'],
                        playlist_type=PlaylistType(playlist_data['playlist_type']),
                        expected_size=playlist_data['expected_size'],
                        update_frequency=playlist_data['update_frequency'],
                        max_change_threshold=playlist_data['max_change_threshold'],
                        min_change_threshold=playlist_data['min_change_threshold'],
                        description=playlist_data.get('description', '')
                    )
                    self.configs[playlist_data['spotify_id']] = config
            
            print(f"✅ Loaded {len(self.configs)} playlist configurations")
            
        except Exception as e:
            print(f"❌ Error loading configurations: {e}")
    
    def save_configs(self):
        """Save configurations to JSON file"""
        # Group by category
        data = {
            'charts': [],
            'editorial': [],
            'viral': [],
            'genre': [],
            'discovery': [],
            'unknown': []
        }
        
        category_map = {
            PlaylistType.CHART_BASED: 'charts',
            PlaylistType.EDITORIAL: 'editorial',
            PlaylistType.VIRAL_TRENDING: 'viral',
            PlaylistType.GENRE_FOCUSED: 'genre',
            PlaylistType.DISCOVERY: 'discovery',
            PlaylistType.UNKNOWN: 'unknown'
        }
        
        for config in self.configs.values():
            category = category_map[core.config.playlist_type]
            config_dict = asdict(config)
            config_dict['playlist_type'] = core.config.playlist_type.value
            config_dict['url'] = f"https://open.spotify.com/playlist/{core.config.spotify_id}"
            data[category].append(config_dict)
        
        # Remove empty categories
        data = {k: v for k, v in data.items() if v}
        
        with open(self.config_file, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"✅ Saved configurations to {self.config_file}")
    
    def add_playlist(self, url: str, custom_config: PlaylistConfig = None):
        """Add a playlist with auto-categorization or custom config"""
        from phase1.scrapers.enhanced_playlist_framework import EnhancedTimeSeriesManager
        
        playlist_id = url.split("/")[-1].split("?")[0]
        
        if custom_config:
            self.configs[playlist_id] = custom_config
        else:
            # Get playlist info and auto-categorize
            manager = EnhancedTimeSeriesManager()
            playlist_info = manager.scraper.get_playlist_info(playlist_id)
            
            if playlist_info:
                config = PlaylistCategorizer.get_default_config(
                    playlist_info['name'], 
                    playlist_info['spotify_id']
                )
                self.configs[playlist_id] = config
                print(f"✅ Auto-categorized '{playlist_info['name']}' as {core.config.playlist_type.value}")
            else:
                print(f"❌ Could not get info for playlist: {url}")
                return False
        
        return True
    
    def get_all_urls(self) -> List[str]:
        """Get all playlist URLs"""
        return [f"https://open.spotify.com/playlist/{spotify_id}" 
                for spotify_id in self.configs.keys()]
    
    def get_urls_by_frequency(self, frequency: str) -> List[str]:
        """Get URLs for playlists with specific update frequency"""
        return [f"https://open.spotify.com/playlist/{spotify_id}"
                for spotify_id, config in self.configs.items()
                if core.config.update_frequency == frequency]
    
    def get_urls_by_type(self, playlist_type: PlaylistType) -> List[str]:
        """Get URLs for playlists of specific type"""
        return [f"https://open.spotify.com/playlist/{spotify_id}"
                for spotify_id, config in self.configs.items()
                if core.config.playlist_type == playlist_type]
    
    def show_summary(self):
        """Show summary of configured playlists"""
        if not self.configs:
            print("📭 No playlists configured")
            return
        
        print(f"📊 PLAYLIST COLLECTION SUMMARY")
        print("=" * 50)
        print(f"Total playlists: {len(self.configs)}")
        
        # Group by type
        by_type = {}
        by_frequency = {}
        
        for config in self.configs.values():
            type_name = core.config.playlist_type.value
            freq = core.config.update_frequency
            
            if type_name not in by_type:
                by_type[type_name] = []
            by_type[type_name].append(config)
            
            if freq not in by_frequency:
                by_frequency[freq] = []
            by_frequency[freq].append(config)
        
        print(f"\n📋 By Type:")
        for type_name, configs in by_type.items():
            print(f"   {type_name}: {len(configs)} playlists")
            for config in configs:
                print(f"     • {core.config.name}")
        
        print(f"\n🕒 By Update Frequency:")
        for freq, configs in by_frequency.items():
            print(f"   {freq}: {len(configs)} playlists")

def main():
    """Main configuration management interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Playlist Configuration Manager')
    parser.add_argument('--create-sample', action='store_true', help='Create sample configuration')
    parser.add_argument('--summary', action='store_true', help='Show collection summary')
    parser.add_argument('--add', help='Add playlist URL')
    parser.add_argument('--daily', action='store_true', help='List daily update playlists')
    parser.add_argument('--weekly', action='store_true', help='List weekly update playlists')
    
    args = parser.parse_args()
    
    manager = PlaylistConfigManager()
    
    if args.create_sample:
        manager.create_sample_config()
    elif args.summary:
        manager.show_summary()
    elif args.add:
        success = manager.add_playlist(args.add)
        if success:
            manager.save_configs()
    elif args.daily:
        urls = manager.get_urls_by_frequency('daily')
        print(f"📅 Daily update playlists ({len(urls)}):")
        for url in urls:
            print(f"   {url}")
    elif args.weekly:
        urls = manager.get_urls_by_frequency('weekly')
        print(f"📅 Weekly update playlists ({len(urls)}):")
        for url in urls:
            print(f"   {url}")
    else:
        print("🎵 Playlist Configuration Manager")
        print("Use --help to see available options")

if __name__ == "__main__":
    main()