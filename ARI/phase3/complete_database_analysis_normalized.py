#!/usr/bin/env python3
"""
COMPLETE DATABASE GENRE ANALYSIS - NORMALIZED VERSION
Process ALL 1,071 unique artists from the normalized database

This version works with the normalized database structure:
- artists table (unique artists)
- song_artists junction table (many-to-many relationships)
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

class NormalizedDatabaseAnalyzer:
    """
    Complete normalized database genre analysis system
    1,071 unique artists from the normalized database structure
    """
    
    def __init__(self):
        self.genre_system = GenreClassificationSystem()
        self.results = []
        self.start_time = None
        self.checkpoint_interval = 25  # Save every 25 artists
        
    def get_all_artists_with_metadata(self) -> List[Dict[str, Any]]:
        """Get all artists with their metadata from normalized database"""
        
        db_path = os.path.join(project_root, 'data', 'music_industry_production.db')
        conn = sqlite3.connect(db_path)
        
        query = """
        SELECT 
            a.id,
            a.name as artist_name,
            a.normalized_name,
            COUNT(DISTINCT sa.song_id) as song_count,
            AVG(s.popularity) as avg_popularity,
            MAX(s.popularity) as max_popularity,
            MIN(s.popularity) as min_popularity,
            COUNT(DISTINCT p.id) as playlist_count,
            GROUP_CONCAT(DISTINCT p.name) as playlists,
            SUM(CASE WHEN sa.is_primary_artist = 1 THEN 1 ELSE 0 END) as primary_songs,
            SUM(CASE WHEN sa.is_primary_artist = 0 THEN 1 ELSE 0 END) as featured_songs,
            COUNT(DISTINCT sa2.artist_id) as unique_collaborators
        FROM artists a
        JOIN song_artists sa ON a.id = sa.artist_id
        JOIN songs s ON sa.song_id = s.id
        JOIN playlist_songs_history psh ON s.id = psh.song_id
        JOIN playlist_snapshots ps ON psh.playlist_snapshot_id = ps.id
        JOIN playlists p ON ps.playlist_id = p.id
        LEFT JOIN song_artists sa2 ON sa.song_id = sa2.song_id AND sa2.artist_id != a.id
        GROUP BY a.id, a.name, a.normalized_name
        ORDER BY song_count DESC, max_popularity DESC, a.name
        """
        
        cursor = conn.execute(query)
        artists = []
        
        for row in cursor.fetchall():
            artists.append({
                'artist_id': row[0],
                'artist_name': row[1],
                'normalized_name': row[2],
                'song_count': row[3],
                'avg_popularity': row[4] or 0,
                'max_popularity': row[5] or 0,
                'min_popularity': row[6] or 0,
                'playlist_count': row[7],
                'playlists': row[8].split(',') if row[8] else [],
                'primary_songs': row[9],
                'featured_songs': row[10],
                'unique_collaborators': row[11]
            })
        
        conn.close()
        return artists
    
    def get_artist_collaboration_details(self, artist_id: int) -> Dict[str, Any]:
        """Get detailed collaboration information for an artist"""
        
        db_path = os.path.join(project_root, 'data', 'music_industry_production.db')
        conn = sqlite3.connect(db_path)
        
        # Get top collaborators
        query = """
        SELECT 
            a2.name as collaborator_name,
            COUNT(*) as collaboration_count,
            GROUP_CONCAT(DISTINCT s.title) as song_titles
        FROM song_artists sa1
        JOIN song_artists sa2 ON sa1.song_id = sa2.song_id AND sa1.artist_id != sa2.artist_id
        JOIN artists a2 ON sa2.artist_id = a2.id
        JOIN songs s ON sa1.song_id = s.id
        WHERE sa1.artist_id = ?
        GROUP BY a2.id, a2.name
        ORDER BY collaboration_count DESC
        LIMIT 10
        """
        
        cursor = conn.execute(query, (artist_id,))
        collaborators = []
        
        for row in cursor.fetchall():
            collaborators.append({
                'name': row[0],
                'collaboration_count': row[1],
                'song_titles': row[2].split(',') if row[2] else []
            })
        
        conn.close()
        
        return {
            'top_collaborators': collaborators,
            'total_collaborations': sum(c['collaboration_count'] for c in collaborators)
        }
    
    def analyze_complete_normalized_database(self) -> List[Dict[str, Any]]:
        """Process ALL artists in the normalized database"""
        
        artists = self.get_all_artists_with_metadata()
        
        print(f"🎵 COMPLETE NORMALIZED DATABASE GENRE ANALYSIS")
        print("=" * 80)
        print(f"📅 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🎤 Total Unique Artists: {len(artists)}")
        print(f"🎯 Estimated Time: ~{(len(artists) * 7) // 60} minutes")
        print(f"💾 Checkpoint Every: {self.checkpoint_interval} artists")
        print(f"🔄 Database Structure: Normalized (artists + song_artists tables)")
        print("=" * 80)
        
        # Show top artists by song count
        print(f"\n🏆 TOP 10 ARTISTS BY SONG COUNT:")
        for i, artist in enumerate(artists[:10], 1):
            print(f"   {i:2d}. {artist['artist_name']} - {artist['song_count']} songs ({artist['primary_songs']} primary, {artist['featured_songs']} featured)")
        
        # Show collaboration statistics
        collaboration_stats = {
            'highly_collaborative': len([a for a in artists if a['unique_collaborators'] > 10]),
            'moderately_collaborative': len([a for a in artists if 3 <= a['unique_collaborators'] <= 10]),
            'solo_focused': len([a for a in artists if a['unique_collaborators'] < 3])
        }
        
        print(f"\n🤝 COLLABORATION STATISTICS:")
        print(f"   Highly Collaborative (10+ collaborators): {collaboration_stats['highly_collaborative']}")
        print(f"   Moderately Collaborative (3-10 collaborators): {collaboration_stats['moderately_collaborative']}")
        print(f"   Solo Focused (<3 collaborators): {collaboration_stats['solo_focused']}")
        
        print(f"\n🚀 BEGINNING COMPLETE NORMALIZED ANALYSIS...")
        input("Press Enter to start processing all 1,071 unique artists...")
        
        self.start_time = time.time()
        batch_results = []
        successful_count = 0
        failed_count = 0
        
        for i, artist_data in enumerate(artists, 1):
            artist_name = artist_data['artist_name']
            elapsed = time.time() - self.start_time
            eta = (elapsed / i) * (len(artists) - i) if i > 0 else 0
            
            print(f"\n🎤 [{i:4d}/{len(artists)}] {artist_name}")
            print(f"📊 Songs: {artist_data['song_count']} | Primary: {artist_data['primary_songs']} | Featured: {artist_data['featured_songs']}")
            print(f"🤝 Collaborators: {artist_data['unique_collaborators']} | Playlists: {artist_data['playlist_count']} | Pop: {artist_data['max_popularity']}")
            print(f"⏱️  Elapsed: {elapsed/60:.1f}m | ETA: {eta/60:.1f}m | Success: {successful_count/i*100:.1f}%")
            print("-" * 80)
            
            try:
                # Get collaboration details
                collaboration_details = self.get_artist_collaboration_details(artist_data['artist_id'])
                
                # Get comprehensive genre profile
                profile = self.genre_system.classify_artist(artist_name)
                
                # Extract comprehensive summary
                comprehensive_summary = self._extract_comprehensive_summary(profile, artist_data, collaboration_details)
                
                batch_results.append({
                    'artist_id': artist_data['artist_id'],
                    'artist_name': artist_name,
                    'artist_metadata': artist_data,
                    'collaboration_details': collaboration_details,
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
                print(f"🤝 Top Collaborator: {collaboration_details['top_collaborators'][0]['name'] if collaboration_details['top_collaborators'] else 'None'}")
                
                # Brief pause to respect API limits
                time.sleep(1.5)
                
            except Exception as e:
                print(f"❌ Error: {e}")
                batch_results.append({
                    'artist_id': artist_data['artist_id'],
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
                
            # Memory management
            if i % 100 == 0:
                print(f"🧠 Memory checkpoint - {i} artists processed")
        
        self.results = batch_results
        
        # Final summary
        total_time = time.time() - self.start_time
        print(f"\n🎉 COMPLETE NORMALIZED DATABASE ANALYSIS FINISHED!")
        print("=" * 80)
        print(f"✅ Successful: {successful_count}/{len(artists)} ({successful_count/len(artists)*100:.1f}%)")
        print(f"❌ Failed: {failed_count}")
        print(f"⏱️  Total Time: {total_time/60:.1f} minutes")
        print(f"⚡ Average per artist: {total_time/len(artists):.1f} seconds")
        print(f"🎯 Processing Rate: {len(artists)/(total_time/60):.1f} artists/minute")
        
        return batch_results
    
    def _extract_comprehensive_summary(self, profile, artist_data, collaboration_details) -> Dict[str, Any]:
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
                'primary_songs': artist_data['primary_songs'],
                'featured_songs': artist_data['featured_songs'],
                'playlist_count': artist_data['playlist_count'],
                'avg_popularity': artist_data['avg_popularity'],
                'max_popularity': artist_data['max_popularity'],
                'playlist_presence': artist_data['playlists']
            },
            'collaboration_profile': {
                'unique_collaborators': artist_data['unique_collaborators'],
                'total_collaborations': collaboration_details['total_collaborations'],
                'top_collaborators': [c['name'] for c in collaboration_details['top_collaborators'][:5]],
                'collaboration_ratio': artist_data['featured_songs'] / artist_data['song_count'] if artist_data['song_count'] > 0 else 0
            }
        }
    
    def _save_checkpoint(self, results: List[Dict], current: int, total: int):
        """Save progress checkpoint"""
        
        checkpoint_data = {
            'progress': f"{current}/{total}",
            'timestamp': datetime.now().isoformat(),
            'completion_percentage': (current / total) * 100,
            'database_version': 'normalized',
            'results': results,
            'quick_stats': self._generate_quick_stats(results)
        }
        
        checkpoint_file = f"normalized_db_checkpoint_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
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
        
        # Collaboration statistics
        collab_ratios = [r['comprehensive_summary']['collaboration_profile']['collaboration_ratio'] for r in successful]
        avg_collab_ratio = sum(collab_ratios) / len(collab_ratios) if collab_ratios else 0
        
        return {
            'total_processed': len(results),
            'successful': len(successful),
            'success_rate': len(successful) / len(results) * 100,
            'top_genres': dict(genre_counts.most_common(5)),
            'avg_confidence': sum(r['comprehensive_summary']['confidence_score'] for r in successful) / len(successful) * 100,
            'avg_collaboration_ratio': avg_collab_ratio * 100,
            'highly_collaborative_artists': len([r for r in successful if r['comprehensive_summary']['collaboration_profile']['unique_collaborators'] > 10])
        }
    
    def generate_comprehensive_normalized_analysis(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive normalized database analysis"""
        
        successful = [r for r in results if r.get('success', False)]
        
        if not successful:
            return {'error': 'No successful classifications'}
        
        # Initialize analysis containers
        primary_genres = Counter()
        secondary_tags = Counter()
        crossover_indicators = Counter()
        market_segments = Counter()
        confidence_scores = []
        
        # Normalized database specific metrics
        song_counts = []
        primary_songs = []
        featured_songs = []
        collaboration_ratios = []
        unique_collaborators = []
        
        # Collaboration analysis
        all_collaborators = Counter()
        collaboration_networks = {}
        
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
            
            # Normalized database metrics
            db_presence = summary['database_presence']
            song_counts.append(db_presence['song_count'])
            primary_songs.append(db_presence['primary_songs'])
            featured_songs.append(db_presence['featured_songs'])
            
            # Collaboration analysis
            collab_profile = summary['collaboration_profile']
            collaboration_ratios.append(collab_profile['collaboration_ratio'])
            unique_collaborators.append(collab_profile['unique_collaborators'])
            
            # Track collaboration networks
            artist_name = result['artist_name']
            collaboration_networks[artist_name] = collab_profile['top_collaborators']
            
            for collaborator in collab_profile['top_collaborators']:
                all_collaborators[collaborator] += 1
        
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
            
            # Normalized database insights
            'song_distribution': {
                'total_songs': sum(song_counts),
                'total_primary_songs': sum(primary_songs),
                'total_featured_songs': sum(featured_songs),
                'avg_songs_per_artist': sum(song_counts) / len(song_counts),
                'avg_primary_songs_per_artist': sum(primary_songs) / len(primary_songs),
                'avg_featured_songs_per_artist': sum(featured_songs) / len(featured_songs),
                'primary_to_featured_ratio': sum(primary_songs) / sum(featured_songs) if sum(featured_songs) > 0 else float('inf')
            },
            
            # Collaboration insights
            'collaboration_insights': {
                'avg_collaboration_ratio': sum(collaboration_ratios) / len(collaboration_ratios) * 100,
                'avg_unique_collaborators': sum(unique_collaborators) / len(unique_collaborators),
                'max_collaborators': max(unique_collaborators),
                'highly_collaborative_artists': len([c for c in unique_collaborators if c > 10]),
                'solo_focused_artists': len([c for c in unique_collaborators if c < 3]),
                'top_collaborators_across_database': dict(all_collaborators.most_common(20))
            },
            
            # Confidence analysis
            'confidence_brackets': {
                'high_confidence_90_plus': sum(1 for c in confidence_scores if c >= 0.9),
                'medium_confidence_70_89': sum(1 for c in confidence_scores if 0.7 <= c < 0.9),
                'low_confidence_50_69': sum(1 for c in confidence_scores if 0.5 <= c < 0.7),
                'very_low_confidence_below_50': sum(1 for c in confidence_scores if c < 0.5)
            }
        }
        
        return analysis
    
    def save_final_results(self) -> str:
        """Save complete analysis results"""
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"normalized_complete_analysis_{timestamp}.json"
        filepath = os.path.join(os.path.dirname(__file__), 'data', filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Generate comprehensive analysis
        analysis = self.generate_comprehensive_normalized_analysis(self.results)
        
        complete_results = {
            'analysis_metadata': {
                'analysis_date': datetime.now().isoformat(),
                'total_processing_time_minutes': (time.time() - self.start_time) / 60 if self.start_time else 0,
                'system_version': 'Hierarchical Genre Classification v2.0',
                'database_version': 'Normalized (artists + song_artists tables)',
                'total_unique_artists_processed': len(self.results)
            },
            'executive_summary': analysis,
            'detailed_results': self.results
        }
        
        with open(filepath, 'w') as f:
            json.dump(complete_results, f, indent=2, default=str)
        
        return filepath
    
    def display_executive_summary(self, analysis: Dict[str, Any]):
        """Display comprehensive executive summary"""
        
        print(f"\n📊 NORMALIZED DATABASE ANALYSIS - EXECUTIVE SUMMARY")
        print("=" * 80)
        
        # Overall performance
        print(f"📈 OVERALL PERFORMANCE:")
        print(f"   Total Unique Artists: {analysis['total_artists']}")
        print(f"   Success Rate: {analysis['success_rate']:.1f}%")
        print(f"   Average Confidence: {analysis['average_confidence']:.1f}%")
        
        # Genre landscape
        print(f"\n🎵 GENRE LANDSCAPE:")
        for genre, count in list(analysis['primary_genre_distribution'].items())[:10]:
            percentage = (count / analysis['successful_classifications']) * 100
            print(f"   {genre.upper()}: {count} artists ({percentage:.1f}%)")
        
        # Song distribution insights
        print(f"\n📊 SONG DISTRIBUTION (NORMALIZED):")
        song_dist = analysis['song_distribution']
        print(f"   Total Songs: {song_dist['total_songs']}")
        print(f"   Primary Songs: {song_dist['total_primary_songs']}")
        print(f"   Featured Songs: {song_dist['total_featured_songs']}")
        print(f"   Avg Songs/Artist: {song_dist['avg_songs_per_artist']:.1f}")
        print(f"   Primary:Featured Ratio: {song_dist['primary_to_featured_ratio']:.1f}:1")
        
        # Collaboration insights
        print(f"\n🤝 COLLABORATION INSIGHTS:")
        collab = analysis['collaboration_insights']
        print(f"   Avg Collaboration Ratio: {collab['avg_collaboration_ratio']:.1f}%")
        print(f"   Avg Unique Collaborators: {collab['avg_unique_collaborators']:.1f}")
        print(f"   Highly Collaborative Artists: {collab['highly_collaborative_artists']}")
        print(f"   Solo-Focused Artists: {collab['solo_focused_artists']}")
        
        # Top collaborators
        print(f"\n🎤 TOP COLLABORATORS ACROSS DATABASE:")
        for collaborator, count in list(collab['top_collaborators_across_database'].items())[:10]:
            print(f"   {collaborator}: {count} collaborations")
        
        # Market segments
        print(f"\n💼 MARKET SEGMENTS:")
        for market, count in list(analysis['market_segment_distribution'].items())[:8]:
            percentage = (count / analysis['successful_classifications']) * 100
            print(f"   {market}: {count} artists ({percentage:.1f}%)")
        
        print("\n" + "=" * 80)

def main():
    """Main analysis function"""
    
    print("🎵 COMPLETE NORMALIZED DATABASE GENRE ANALYSIS")
    print("=" * 80)
    print("🎯 This will process ALL 1,071 unique artists from the normalized database")
    print("⏱️  Estimated time: ~2 hours for complete analysis")
    print("💾 Progress saved every 25 artists")
    print("🔄 Resumable if interrupted")
    print("📊 Includes collaboration analysis and A&R insights")
    print("🎪 Works with normalized database structure")
    print("=" * 80)
    
    proceed = input("\nThis is a MAJOR analysis. Are you ready to proceed? (y/N): ")
    if proceed.lower() != 'y':
        print("Analysis cancelled.")
        return
    
    analyzer = NormalizedDatabaseAnalyzer()
    
    # Process all artists
    results = analyzer.analyze_complete_normalized_database()
    
    # Generate and display executive summary
    analysis = analyzer.generate_comprehensive_normalized_analysis(results)
    analyzer.display_executive_summary(analysis)
    
    # Save complete results
    results_file = analyzer.save_final_results()
    print(f"\n💾 Complete analysis saved: {results_file}")
    
    print("\n🎉 COMPLETE NORMALIZED DATABASE ANALYSIS FINISHED!")
    print("🎯 Ready for deep analysis and system refinement!")

if __name__ == "__main__":
    main() 