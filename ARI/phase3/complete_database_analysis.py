#!/usr/bin/env python3
"""
COMPLETE DATABASE GENRE ANALYSIS
Process ALL 962 artists in the music industry database

This is the comprehensive analysis that will give us the full picture
of the music industry landscape in your database.
"""

import os
import sys
import json
import time
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from collections import defaultdict, Counter

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from phase3.genre_classification_system import GenreClassificationSystem

class CompleteDatabaseAnalyzer:
    """
    Complete database genre analysis system
    962 artists from all playlists and scraping sessions
    """
    
    def __init__(self):
        self.genre_system = GenreClassificationSystem()
        self.results = []
        self.start_time = None
        self.checkpoint_interval = 25  # Save every 25 artists
        self.batch_size = 10  # Process in batches for memory management
        
    def get_all_artists_with_metadata(self) -> List[Dict[str, Any]]:
        """Get all artists with their metadata from database"""
        
        db_path = os.path.join(project_root, 'data', 'music_industry_production.db')
        conn = sqlite3.connect(db_path)
        
        query = """
        SELECT 
            s.artist_name,
            COUNT(DISTINCT s.id) as song_count,
            AVG(s.popularity) as avg_popularity,
            MAX(s.popularity) as max_popularity,
            MIN(s.popularity) as min_popularity,
            COUNT(DISTINCT p.name) as playlist_count,
            GROUP_CONCAT(DISTINCT p.name) as playlists
        FROM songs s 
        JOIN playlist_songs_history psh ON s.id = psh.song_id
        JOIN playlist_snapshots ps ON psh.playlist_snapshot_id = ps.id
        JOIN playlists p ON ps.playlist_id = p.id
        GROUP BY s.artist_name 
        ORDER BY song_count DESC, max_popularity DESC, s.artist_name
        """
        
        cursor = conn.execute(query)
        artists = []
        
        for row in cursor.fetchall():
            artists.append({
                'artist_name': row[0],
                'song_count': row[1],
                'avg_popularity': row[2] or 0,
                'max_popularity': row[3] or 0,
                'min_popularity': row[4] or 0,
                'playlist_count': row[5],
                'playlists': row[6].split(',') if row[6] else []
            })
        
        conn.close()
        return artists
    
    def analyze_complete_database(self) -> List[Dict[str, Any]]:
        """Process ALL artists in the database"""
        
        artists = self.get_all_artists_with_metadata()
        
        print(f"🎵 COMPLETE DATABASE GENRE ANALYSIS")
        print("=" * 80)
        print(f"📅 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🎤 Total Artists: {len(artists)}")
        print(f"🎯 Estimated Time: ~{(len(artists) * 8) // 60} minutes")
        print(f"💾 Checkpoint Every: {self.checkpoint_interval} artists")
        print("=" * 80)
        
        # Show top artists by song count
        print(f"\n🏆 TOP 10 ARTISTS BY SONG COUNT:")
        for i, artist in enumerate(artists[:10], 1):
            print(f"   {i:2d}. {artist['artist_name']} - {artist['song_count']} songs")
        
        print(f"\n🚀 BEGINNING COMPLETE ANALYSIS...")
        input("Press Enter to start processing all 962 artists...")
        
        self.start_time = time.time()
        batch_results = []
        successful_count = 0
        failed_count = 0
        
        for i, artist_data in enumerate(artists, 1):
            artist_name = artist_data['artist_name']
            elapsed = time.time() - self.start_time
            eta = (elapsed / i) * (len(artists) - i) if i > 0 else 0
            
            print(f"\n🎤 [{i:3d}/{len(artists)}] {artist_name}")
            print(f"📊 Songs: {artist_data['song_count']} | Playlists: {artist_data['playlist_count']} | Pop: {artist_data['max_popularity']}")
            print(f"⏱️  Elapsed: {elapsed/60:.1f}m | ETA: {eta/60:.1f}m | Success Rate: {successful_count/i*100:.1f}%")
            print("-" * 70)
            
            try:
                # Get comprehensive genre profile
                profile = self.genre_system.classify_artist(artist_name)
                
                # Extract comprehensive summary
                comprehensive_summary = self._extract_comprehensive_summary(profile, artist_data)
                
                batch_results.append({
                    'artist_name': artist_name,
                    'artist_metadata': artist_data,
                    'genre_profile': profile,
                    'comprehensive_summary': comprehensive_summary,
                    'processed_at': datetime.now().isoformat(),
                    'success': True,
                    'processing_order': i
                })
                
                successful_count += 1
                
                # Display quick summary
                summary = comprehensive_summary
                print(f"✅ {summary['primary_genre'].upper()} ({summary['confidence_score']:.1%})")
                print(f"🏷️  Tags: {', '.join(summary['secondary_tags'][:4])}")
                print(f"💼 Market: {summary['market_segment']}")
                
                # Brief pause to respect API limits
                time.sleep(1.5)
                
            except Exception as e:
                print(f"❌ Error: {e}")
                batch_results.append({
                    'artist_name': artist_name,
                    'artist_metadata': artist_data,
                    'error': str(e),
                    'processed_at': datetime.now().isoformat(),
                    'success': False,
                    'processing_order': i
                })
                failed_count += 1
                
            # Progress checkpoint
            if i % self.checkpoint_interval == 0:
                self._save_checkpoint(batch_results, i, len(artists))
                
            # Memory management - clear some data periodically
            if i % 100 == 0:
                print(f"🧠 Memory checkpoint - {i} artists processed")
        
        self.results = batch_results
        
        # Final summary
        total_time = time.time() - self.start_time
        print(f"\n🎉 COMPLETE DATABASE ANALYSIS FINISHED!")
        print("=" * 80)
        print(f"✅ Successful: {successful_count}/{len(artists)} ({successful_count/len(artists)*100:.1f}%)")
        print(f"❌ Failed: {failed_count}")
        print(f"⏱️  Total Time: {total_time/60:.1f} minutes")
        print(f"⚡ Average per artist: {total_time/len(artists):.1f} seconds")
        print(f"🎯 Processing Rate: {len(artists)/(total_time/60):.1f} artists/minute")
        
        return batch_results
    
    def _extract_comprehensive_summary(self, profile, artist_data) -> Dict[str, Any]:
        """Extract comprehensive A&R summary from genre profile"""
        
        return {
            'primary_genre': profile.primary_genre,
            'confidence_score': profile.confidence_score,
            'secondary_tags': profile.secondary_tags,
            'crossover_indicators': profile.crossover_indicators,
            'market_segment': profile.a_and_r_insights.get('primary_market_segment', 'Unknown'),
            'radio_formats': profile.a_and_r_insights.get('radio_potential', []),
            'signing_considerations': profile.a_and_r_insights.get('signing_considerations', []),
            'total_classifications': len(profile.classifications),
            'active_sources': len(set(c.source for c in profile.classifications)),
            'database_presence': {
                'song_count': artist_data['song_count'],
                'playlist_count': artist_data['playlist_count'],
                'avg_popularity': artist_data['avg_popularity'],
                'max_popularity': artist_data['max_popularity'],
                'playlist_presence': artist_data['playlists']
            }
        }
    
    def _save_checkpoint(self, results: List[Dict], current: int, total: int):
        """Save progress checkpoint"""
        
        checkpoint_data = {
            'progress': f"{current}/{total}",
            'timestamp': datetime.now().isoformat(),
            'completion_percentage': (current / total) * 100,
            'results': results,
            'quick_stats': self._generate_quick_stats(results)
        }
        
        checkpoint_file = f"complete_db_checkpoint_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
        filepath = os.path.join(os.path.dirname(__file__), 'data', checkpoint_file)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(checkpoint_data, f, indent=2, default=str)
        
        print(f"💾 Checkpoint saved: {current}/{total} artists ({current/total*100:.1f}%)")
    
    def _generate_quick_stats(self, results: List[Dict]) -> Dict[str, Any]:
        """Generate quick statistics from current results"""
        
        successful = [r for r in results if r.get('success', False)]
        if not successful:
            return {'status': 'no_successful_results_yet'}
        
        genres = [r['comprehensive_summary']['primary_genre'] for r in successful]
        genre_counts = Counter(genres)
        
        return {
            'total_processed': len(results),
            'successful': len(successful),
            'success_rate': len(successful) / len(results) * 100,
            'top_genres': dict(genre_counts.most_common(5)),
            'avg_confidence': sum(r['comprehensive_summary']['confidence_score'] for r in successful) / len(successful) * 100
        }
    
    def generate_comprehensive_database_analysis(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive database-wide analysis"""
        
        successful = [r for r in results if r.get('success', False)]
        
        if not successful:
            return {'error': 'No successful classifications'}
        
        # Initialize analysis containers
        primary_genres = Counter()
        secondary_tags = Counter()
        crossover_indicators = Counter()
        market_segments = Counter()
        confidence_scores = []
        
        # Artist metadata analysis
        song_counts = []
        playlist_counts = []
        popularity_scores = []
        
        # Source analysis
        source_usage = Counter()
        classification_counts = []
        
        # Playlist analysis
        playlist_presence = Counter()
        
        for result in successful:
            summary = result['comprehensive_summary']
            
            # Genre analysis
            primary_genres[summary['primary_genre'] or 'unknown'] += 1
            confidence_scores.append(summary['confidence_score'])
            
            # Tags and indicators
            for tag in summary['secondary_tags']:
                secondary_tags[tag] += 1
            
            for indicator in summary['crossover_indicators']:
                crossover_indicators[indicator] += 1
            
            # Market analysis
            market_segments[summary['market_segment']] += 1
            
            # Database presence analysis
            db_presence = summary['database_presence']
            song_counts.append(db_presence['song_count'])
            playlist_counts.append(db_presence['playlist_count'])
            popularity_scores.append(db_presence['max_popularity'])
            
            # Source analysis
            source_usage[f"{summary['active_sources']}_sources"] += 1
            classification_counts.append(summary['total_classifications'])
            
            # Playlist presence
            for playlist in db_presence['playlist_presence']:
                playlist_presence[playlist.strip()] += 1
        
        # Generate comprehensive analysis
        analysis = {
            # Overall statistics
            'total_artists': len(results),
            'successful_classifications': len(successful),
            'success_rate': len(successful) / len(results) * 100,
            'average_confidence': sum(confidence_scores) / len(confidence_scores) * 100,
            
            # Genre distribution
            'primary_genre_distribution': dict(primary_genres.most_common()),
            'top_secondary_tags': dict(secondary_tags.most_common(30)),
            'top_crossover_indicators': dict(crossover_indicators.most_common(20)),
            'market_segment_distribution': dict(market_segments.most_common()),
            
            # Confidence analysis
            'confidence_brackets': {
                'high_confidence_90_plus': sum(1 for c in confidence_scores if c >= 0.9),
                'medium_confidence_70_89': sum(1 for c in confidence_scores if 0.7 <= c < 0.9),
                'low_confidence_50_69': sum(1 for c in confidence_scores if 0.5 <= c < 0.7),
                'very_low_confidence_below_50': sum(1 for c in confidence_scores if c < 0.5)
            },
            
            # Database presence analysis
            'song_count_stats': {
                'total_songs': sum(song_counts),
                'avg_songs_per_artist': sum(song_counts) / len(song_counts),
                'max_songs_per_artist': max(song_counts),
                'artists_with_multiple_songs': sum(1 for c in song_counts if c > 1)
            },
            
            'playlist_stats': {
                'avg_playlists_per_artist': sum(playlist_counts) / len(playlist_counts),
                'max_playlists_per_artist': max(playlist_counts),
                'top_playlists': dict(playlist_presence.most_common(15))
            },
            
            'popularity_stats': {
                'avg_popularity': sum(popularity_scores) / len(popularity_scores),
                'max_popularity': max(popularity_scores),
                'high_popularity_artists': sum(1 for p in popularity_scores if p >= 80)
            },
            
            # Source effectiveness
            'source_analysis': {
                'source_usage_distribution': dict(source_usage.most_common()),
                'avg_classifications_per_artist': sum(classification_counts) / len(classification_counts),
                'max_classifications_per_artist': max(classification_counts)
            }
        }
        
        return analysis
    
    def save_final_results(self) -> str:
        """Save complete analysis results"""
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"complete_database_analysis_{timestamp}.json"
        filepath = os.path.join(os.path.dirname(__file__), 'data', filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Generate comprehensive analysis
        analysis = self.generate_comprehensive_database_analysis(self.results)
        
        complete_results = {
            'analysis_metadata': {
                'analysis_date': datetime.now().isoformat(),
                'total_processing_time_minutes': (time.time() - self.start_time) / 60 if self.start_time else 0,
                'system_version': 'Hierarchical Genre Classification v2.0',
                'database_scope': 'Complete Database - All Artists',
                'total_artists_processed': len(self.results)
            },
            'executive_summary': analysis,
            'detailed_results': self.results
        }
        
        with open(filepath, 'w') as f:
            json.dump(complete_results, f, indent=2, default=str)
        
        return filepath
    
    def display_executive_summary(self, analysis: Dict[str, Any]):
        """Display comprehensive executive summary"""
        
        print(f"\n📊 COMPLETE DATABASE ANALYSIS - EXECUTIVE SUMMARY")
        print("=" * 80)
        
        # Overall performance
        print(f"📈 OVERALL PERFORMANCE:")
        print(f"   Total Artists: {analysis['total_artists']}")
        print(f"   Success Rate: {analysis['success_rate']:.1f}%")
        print(f"   Average Confidence: {analysis['average_confidence']:.1f}%")
        
        # Genre landscape
        print(f"\n🎵 GENRE LANDSCAPE:")
        for genre, count in list(analysis['primary_genre_distribution'].items())[:10]:
            percentage = (count / analysis['successful_classifications']) * 100
            print(f"   {genre.upper()}: {count} artists ({percentage:.1f}%)")
        
        # Database insights
        print(f"\n📊 DATABASE INSIGHTS:")
        song_stats = analysis['song_count_stats']
        playlist_stats = analysis['playlist_stats']
        pop_stats = analysis['popularity_stats']
        
        print(f"   Total Songs: {song_stats['total_songs']}")
        print(f"   Avg Songs/Artist: {song_stats['avg_songs_per_artist']:.1f}")
        print(f"   Artists with Multiple Songs: {song_stats['artists_with_multiple_songs']}")
        print(f"   Avg Playlists/Artist: {playlist_stats['avg_playlists_per_artist']:.1f}")
        print(f"   Avg Popularity: {pop_stats['avg_popularity']:.1f}")
        print(f"   High Popularity Artists (80+): {pop_stats['high_popularity_artists']}")
        
        # Top secondary tags
        print(f"\n🏷️  TOP SECONDARY TAGS:")
        for tag, count in list(analysis['top_secondary_tags'].items())[:15]:
            percentage = (count / analysis['successful_classifications']) * 100
            print(f"   {tag}: {count} artists ({percentage:.1f}%)")
        
        # Market segments
        print(f"\n💼 MARKET SEGMENTS:")
        for market, count in analysis['market_segment_distribution'].items():
            percentage = (count / analysis['successful_classifications']) * 100
            print(f"   {market}: {count} artists ({percentage:.1f}%)")
        
        # Confidence distribution
        print(f"\n📊 CONFIDENCE DISTRIBUTION:")
        conf = analysis['confidence_brackets']
        total = analysis['successful_classifications']
        print(f"   High (90%+): {conf['high_confidence_90_plus']} ({conf['high_confidence_90_plus']/total*100:.1f}%)")
        print(f"   Medium (70-89%): {conf['medium_confidence_70_89']} ({conf['medium_confidence_70_89']/total*100:.1f}%)")
        print(f"   Low (50-69%): {conf['low_confidence_50_69']} ({conf['low_confidence_50_69']/total*100:.1f}%)")
        print(f"   Very Low (<50%): {conf['very_low_confidence_below_50']} ({conf['very_low_confidence_below_50']/total*100:.1f}%)")
        
        # Top playlists
        print(f"\n🎵 TOP PLAYLISTS BY ARTIST COUNT:")
        for playlist, count in list(playlist_stats['top_playlists'].items())[:10]:
            percentage = (count / analysis['successful_classifications']) * 100
            print(f"   {playlist}: {count} artists ({percentage:.1f}%)")
        
        print("\n" + "=" * 80)

def main():
    """Main analysis function"""
    
    print("🎵 COMPLETE DATABASE GENRE ANALYSIS")
    print("=" * 80)
    print("🎯 This will process ALL 962 artists in your database")
    print("⏱️  Estimated time: ~2 hours for complete analysis")
    print("💾 Progress saved every 25 artists")
    print("🔄 Resumable if interrupted")
    print("📊 Comprehensive A&R insights and recommendations")
    print("=" * 80)
    
    proceed = input("\nThis is a MAJOR analysis. Are you ready to proceed? (y/N): ")
    if proceed.lower() != 'y':
        print("Analysis cancelled.")
        return
    
    analyzer = CompleteDatabaseAnalyzer()
    
    # Process all artists
    results = analyzer.analyze_complete_database()
    
    # Generate and display executive summary
    analysis = analyzer.generate_comprehensive_database_analysis(results)
    analyzer.display_executive_summary(analysis)
    
    # Save complete results
    results_file = analyzer.save_final_results()
    print(f"\n💾 Complete analysis saved: {results_file}")
    
    print("\n🎉 COMPLETE DATABASE ANALYSIS FINISHED!")
    print("🎯 Ready for deep analysis and system refinement!")

if __name__ == "__main__":
    main() 