#!/usr/bin/env python3
"""
Normalized Database Analysis - Uses Proper Database Structure
Uses the normalized database structure (artists → song_artists) for genre classification.
"""

import os
import sys
import sqlite3
import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from phase3.genre_classification_system import GenreClassificationSystem

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class NormalizedDatabaseAnalyzer:
    """
    Normalized Database Analyzer that uses the proper database structure
    """
    
    def __init__(self):
        self.db_path = os.path.join(project_root, "data", "music_industry_production.db")
        self.genre_system = GenreClassificationSystem()
        self.checkpoint_interval = 25
        self.results = []
        
    def get_all_unique_artists(self) -> List[Dict[str, Any]]:
        """Get all unique artists using the properly normalized database structure"""
        
        conn = sqlite3.connect(self.db_path)
        
        # Query from the normalized tables (artists, song_artists) instead of comma-separated songs.artist_name
        query = """
        SELECT 
            a.name as artist_name,
            COUNT(DISTINCT s.id) as song_count,
            AVG(s.popularity) as avg_popularity,
            MAX(s.popularity) as max_popularity,
            MIN(s.popularity) as min_popularity,
            COUNT(DISTINCT p.name) as playlist_count,
            GROUP_CONCAT(DISTINCT p.name) as playlists
        FROM artists a
        JOIN song_artists sa ON a.id = sa.artist_id
        JOIN songs s ON sa.song_id = s.id
        JOIN playlist_songs_history psh ON s.id = psh.song_id
        JOIN playlist_snapshots ps ON psh.playlist_snapshot_id = ps.id
        JOIN playlists p ON ps.playlist_id = p.id
        GROUP BY a.id, a.name
        ORDER BY song_count DESC, max_popularity DESC, a.name
        """
        
        cursor = conn.execute(query)
        raw_artists = cursor.fetchall()
        conn.close()
        
        # Convert to final format - no need to split comma-separated artists anymore!
        final_artists = []
        for row in raw_artists:
            artist_name = row[0]
            song_count = row[1]
            avg_popularity = row[2] or 0
            max_popularity = row[3] or 0
            min_popularity = row[4] or 0
            playlist_count = row[5]
            playlists = row[6].split(',') if row[6] else []
            
            final_artists.append({
                'artist_name': artist_name,
                'song_count': song_count,
                'avg_popularity': avg_popularity,
                'max_popularity': max_popularity,
                'min_popularity': min_popularity,
                'playlist_count': playlist_count,
                'playlists': playlists
            })
        
        return final_artists
    
    def analyze_fixed_database(self) -> List[Dict[str, Any]]:
        """Process ALL unique artists with proper comma-separated handling"""
        
        artists = self.get_all_unique_artists()
        
        print(f"🎵 NORMALIZED DATABASE GENRE ANALYSIS")
        print("=" * 80)
        print(f"📅 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🎤 Total Individual Artists: {len(artists)}")
        print(f"✅ Using properly normalized database structure (artists → song_artists)")
        print(f"🎯 Estimated Time: ~{(len(artists) * 8) // 60} minutes")
        print(f"💾 Checkpoint Every: {self.checkpoint_interval} artists")
        print("=" * 80)
        
        results = []
        start_time = time.time()
        
        for i, artist in enumerate(artists, 1):
            artist_name = artist['artist_name']
            
            try:
                # Show progress
                elapsed = time.time() - start_time
                rate = i / elapsed * 60 if elapsed > 0 else 0
                eta = (len(artists) - i) / rate if rate > 0 else 0
                
                print(f"🎤 [{i}/{len(artists)}] {artist_name}")
                print(f"📊 Songs: {artist['song_count']} | Playlists: {artist['playlist_count']} | Pop: {artist['max_popularity']:.0f}")
                print(f"⏱️  Elapsed: {elapsed/60:.1f}m | ETA: {eta:.1f}m | Success Rate: {len([r for r in results if r.get('genre') != 'UNKNOWN'])/len(results)*100:.1f}%" if results else "⏱️  Elapsed: {elapsed/60:.1f}m | ETA: {eta:.1f}m")
                print("-" * 70)
                
                # Classify genre for this individual artist
                genre_profile = self.genre_system.classify_artist(artist_name)
                
                # Extract comprehensive summary
                result = self._extract_comprehensive_summary(genre_profile, artist)
                results.append(result)
                
                # Save checkpoint
                if i % self.checkpoint_interval == 0:
                    self._save_checkpoint(results, i, len(artists))
                
            except Exception as e:
                print(f"❌ Error processing {artist_name}: {str(e)}")
                logger.error(f"Error processing {artist_name}: {str(e)}")
                
                # Add failed result
                results.append({
                    'artist_name': artist_name,
                    'genre': 'UNKNOWN',
                    'confidence': 0,
                    'tags': [],
                    'market_segment': 'Unknown',
                    'error': str(e),
                    **artist
                })
        
        # Generate final analysis
        final_analysis = self.generate_comprehensive_database_analysis(results)
        
        # Save final results
        results_file = self.save_final_results(results, final_analysis)
        
        # Display summary
        self.display_executive_summary(final_analysis)
        
        return results
    
    def _extract_comprehensive_summary(self, profile, artist_data) -> Dict[str, Any]:
        """Extract comprehensive summary for an artist"""
        
        # Get primary genre and confidence from ArtistGenreProfile
        primary_genre = profile.primary_genre or 'UNKNOWN'
        confidence = profile.confidence_score or 0
        
        # Get all tags from secondary_tags
        all_tags = profile.secondary_tags or []
        
        # Market segment classification
        market_segment = self._classify_market_segment(primary_genre, all_tags)
        
        return {
            'artist_name': artist_data['artist_name'],
            'genre': primary_genre,
            'confidence': confidence,
            'tags': all_tags,
            'market_segment': market_segment,
            'song_count': artist_data['song_count'],
            'avg_popularity': artist_data['avg_popularity'],
            'max_popularity': artist_data['max_popularity'],
            'min_popularity': artist_data['min_popularity'],
            'playlist_count': artist_data['playlist_count'],
            'playlists': artist_data['playlists'],
            'full_profile': self._serialize_profile(profile)  # Convert dataclass to JSON-serializable dict
        }
    
    def _serialize_profile(self, profile) -> Dict[str, Any]:
        """Convert ArtistGenreProfile dataclass to JSON-serializable dictionary"""
        try:
            # Convert dataclass to dict
            profile_dict = {
                'artist_name': profile.artist_name,
                'artist_id': profile.artist_id,
                'confidence_score': profile.confidence_score,
                'primary_genre': profile.primary_genre,
                'secondary_tags': profile.secondary_tags,
                'crossover_indicators': profile.crossover_indicators,
                'a_and_r_insights': profile.a_and_r_insights,
                'source_data': profile.source_data,
                'last_updated': profile.last_updated.isoformat() if profile.last_updated else None,
                'classifications': []
            }
            
            # Convert GenreClassification objects to dictionaries
            for classification in profile.classifications:
                classification_dict = {
                    'name': classification.name,
                    'confidence': classification.confidence,
                    'source': classification.source,
                    'source_id': classification.source_id,
                    'category': classification.category,
                    'timestamp': classification.timestamp.isoformat() if classification.timestamp else None,
                    'metadata': classification.metadata
                }
                profile_dict['classifications'].append(classification_dict)
            
            return profile_dict
        except Exception as e:
            # Fallback to basic info if serialization fails
            return {
                'artist_name': getattr(profile, 'artist_name', 'Unknown'),
                'primary_genre': getattr(profile, 'primary_genre', 'UNKNOWN'),
                'confidence_score': getattr(profile, 'confidence_score', 0),
                'error': f"Serialization error: {str(e)}"
            }

    def _classify_market_segment(self, genre: str, tags: List[str]) -> str:
        """Classify market segment based on genre and tags"""
        
        if genre == 'HIP-HOP':
            return 'Hip-hop core market'
        elif genre == 'POP':
            return 'Mainstream pop market'
        elif genre == 'COUNTRY':
            return 'Country music market'
        elif genre == 'ROCK':
            return 'Traditional rock market'
        elif genre == 'ALTERNATIVE':
            return 'Alternative with mainstream potential'
        elif genre == 'R&B':
            return 'R&B/Soul market'
        elif genre == 'ELECTRONIC':
            return 'Electronic/Dance market'
        elif genre == 'LATIN':
            return 'Latin music market'
        elif genre == 'FOLK':
            return 'Folk/Americana market'
        elif genre == 'JAZZ':
            return 'Jazz/Contemporary market'
        elif genre == 'OTHER':
            return 'Specialty/Experimental market'
        else:
            return 'Unknown'
    
    def _save_checkpoint(self, results: List[Dict], current: int, total: int):
        """Save checkpoint"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M')
        checkpoint_file = os.path.join(project_root, "phase3", "data", f"normalized_db_checkpoint_{timestamp}.json")
        
        with open(checkpoint_file, 'w') as f:
            json.dump({
                'checkpoint_info': {
                    'current': current,
                    'total': total,
                    'timestamp': timestamp,
                    'progress': current / total * 100
                },
                'results': results
            }, f, indent=2)
        
        print(f"💾 Checkpoint saved: {current}/{total} artists ({current/total*100:.1f}%)")
    
    def generate_comprehensive_database_analysis(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive analysis of all results"""
        
        # Count successful classifications
        successful = [r for r in results if r.get('genre') != 'UNKNOWN']
        failed = [r for r in results if r.get('genre') == 'UNKNOWN']
        
        # Genre distribution
        genre_counts = {}
        for result in results:
            genre = result.get('genre', 'UNKNOWN')
            genre_counts[genre] = genre_counts.get(genre, 0) + 1
        
        # Market segment analysis
        market_segments = {}
        for result in results:
            segment = result.get('market_segment', 'Unknown')
            market_segments[segment] = market_segments.get(segment, 0) + 1
        
        # Tag analysis
        tag_counts = {}
        for result in successful:
            for tag in result.get('tags', []):
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        # Confidence distribution
        confidence_distribution = {
            'high': len([r for r in successful if r.get('confidence', 0) >= 90]),
            'medium': len([r for r in successful if 70 <= r.get('confidence', 0) < 90]),
            'low': len([r for r in successful if 50 <= r.get('confidence', 0) < 70]),
            'very_low': len([r for r in successful if r.get('confidence', 0) < 50])
        }
        
        # Calculate averages
        avg_confidence = sum(r.get('confidence', 0) for r in successful) / len(successful) if successful else 0
        avg_songs_per_artist = sum(r.get('song_count', 0) for r in results) / len(results) if results else 0
        avg_popularity = sum(r.get('avg_popularity', 0) for r in results) / len(results) if results else 0
        
        return {
            'summary': {
                'total_artists': len(results),
                'successful_classifications': len(successful),
                'failed_classifications': len(failed),
                'success_rate': len(successful) / len(results) * 100 if results else 0,
                'avg_confidence': avg_confidence,
                'avg_songs_per_artist': avg_songs_per_artist,
                'avg_popularity': avg_popularity
            },
            'genre_distribution': dict(sorted(genre_counts.items(), key=lambda x: x[1], reverse=True)),
            'market_segments': dict(sorted(market_segments.items(), key=lambda x: x[1], reverse=True)),
            'top_tags': dict(sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:15]),
            'confidence_distribution': confidence_distribution,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def save_final_results(self, results: List[Dict], analysis: Dict[str, Any]) -> str:
        """Save final results to file"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        results_file = os.path.join(project_root, "phase3", "data", f"normalized_complete_analysis_{timestamp}.json")
        
        with open(results_file, 'w') as f:
            json.dump({
                'analysis': analysis,
                'results': results,
                'metadata': {
                    'timestamp': timestamp,
                    'total_artists': len(results),
                    'version': 'normalized_database_structure'
                }
            }, f, indent=2)
        
        print(f"💾 Complete analysis saved: {results_file}")
        return results_file
    
    def display_executive_summary(self, analysis: Dict[str, Any]):
        """Display executive summary"""
        
        print(f"🎉 NORMALIZED DATABASE ANALYSIS FINISHED!")
        print("=" * 80)
        
        summary = analysis['summary']
        print(f"✅ Successful: {summary['successful_classifications']}/{summary['total_artists']} ({summary['success_rate']:.1f}%)")
        print(f"❌ Failed: {summary['failed_classifications']}")
        print(f"⚡ Average Confidence: {summary['avg_confidence']:.1f}%")
        print(f"🎵 Average Songs per Artist: {summary['avg_songs_per_artist']:.1f}")
        print(f"📊 Average Popularity: {summary['avg_popularity']:.1f}")
        
        print(f"\n🎵 GENRE DISTRIBUTION:")
        for genre, count in analysis['genre_distribution'].items():
            percentage = count / summary['total_artists'] * 100
            print(f"   {genre}: {count} artists ({percentage:.1f}%)")
        
        print(f"\n💼 MARKET SEGMENTS:")
        for segment, count in analysis['market_segments'].items():
            percentage = count / summary['total_artists'] * 100
            print(f"   {segment}: {count} artists ({percentage:.1f}%)")
        
        print("=" * 80)
        print(f"🎯 Normalized database structure successfully utilized!")

def main():
    """Main execution function"""
    
    analyzer = NormalizedDatabaseAnalyzer()
    
    print("🎵 Starting Normalized Database Analysis...")
    print("✅ Using properly normalized database structure (artists → song_artists)")
    print("=" * 80)
    
    try:
        results = analyzer.analyze_fixed_database()
        print(f"✅ Analysis complete! Processed {len(results)} unique artists")
        
    except KeyboardInterrupt:
        print("\n⚠️  Analysis interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error during analysis: {str(e)}")
        logger.error(f"Error during analysis: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main() 