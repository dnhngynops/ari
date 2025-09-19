#!/usr/bin/env python3
"""
Complete Billboard Hot 100 Genre Analysis
Process all 73 artists from the Billboard Hot 100 playlist
"""

import os
import sys
import json
import time
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional, Any

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from phase3.genre_classification_system import GenreClassificationSystem

class BillboardFullAnalyzer:
    """
    Complete Billboard Hot 100 analysis system
    """
    
    def __init__(self):
        self.genre_system = GenreClassificationSystem()
        self.results = []
        self.start_time = None
        
    def get_billboard_artists(self) -> List[str]:
        """Get all artists from Billboard Hot 100 playlist in database"""
        
        db_path = os.path.join(project_root, 'data', 'music_industry_production.db')
        conn = sqlite3.connect(db_path)
        
        query = """
        SELECT DISTINCT s.artist_name, MAX(s.popularity) as max_popularity
        FROM songs s 
        JOIN playlist_songs_history psh ON s.id = psh.song_id
        JOIN playlist_snapshots ps ON psh.playlist_snapshot_id = ps.id
        JOIN playlists p ON ps.playlist_id = p.id
        WHERE p.name LIKE '%Billboard%'
        GROUP BY s.artist_name 
        ORDER BY max_popularity DESC, s.artist_name
        """
        
        cursor = conn.execute(query)
        artists = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        return artists
    
    def analyze_all_billboard_artists(self) -> List[Dict[str, Any]]:
        """Process all Billboard Hot 100 artists"""
        
        artists = self.get_billboard_artists()
        
        print(f"🎵 BILLBOARD HOT 100 COMPLETE ANALYSIS")
        print("=" * 70)
        print(f"📅 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🎤 Total Artists: {len(artists)}")
        print(f"🎯 Estimated Time: ~{len(artists) * 10} seconds")
        print("=" * 70)
        
        self.start_time = time.time()
        batch_results = []
        successful_count = 0
        failed_count = 0
        
        for i, artist_name in enumerate(artists, 1):
            elapsed = time.time() - self.start_time
            eta = (elapsed / i) * (len(artists) - i) if i > 0 else 0
            
            print(f"\n🎤 [{i:2d}/{len(artists)}] {artist_name}")
            print(f"⏱️  Elapsed: {elapsed/60:.1f}m | ETA: {eta/60:.1f}m")
            print("-" * 50)
            
            try:
                # Get comprehensive genre profile
                profile = self.genre_system.classify_artist(artist_name)
                
                # Extract A&R-relevant data
                ar_summary = self._extract_ar_summary(profile)
                
                batch_results.append({
                    'artist_name': artist_name,
                    'profile': profile,
                    'ar_summary': ar_summary,
                    'processed_at': datetime.now().isoformat(),
                    'success': True
                })
                
                successful_count += 1
                
                # Display quick summary
                print(f"✅ {ar_summary['primary_genre'].upper()} ({ar_summary['confidence_score']:.1%})")
                print(f"🏷️  Tags: {', '.join(ar_summary['secondary_tags'][:3])}")
                
                # Brief pause to respect API limits
                time.sleep(2)
                
            except Exception as e:
                print(f"❌ Error: {e}")
                batch_results.append({
                    'artist_name': artist_name,
                    'error': str(e),
                    'processed_at': datetime.now().isoformat(),
                    'success': False
                })
                failed_count += 1
                
            # Progress checkpoint every 10 artists
            if i % 10 == 0:
                self._save_checkpoint(batch_results, i, len(artists))
        
        self.results = batch_results
        
        # Final summary
        total_time = time.time() - self.start_time
        print(f"\n🎉 BILLBOARD HOT 100 ANALYSIS COMPLETE!")
        print("=" * 70)
        print(f"✅ Successful: {successful_count}/{len(artists)} ({successful_count/len(artists)*100:.1f}%)")
        print(f"❌ Failed: {failed_count}")
        print(f"⏱️  Total Time: {total_time/60:.1f} minutes")
        print(f"⚡ Average per artist: {total_time/len(artists):.1f} seconds")
        
        return batch_results
    
    def _extract_ar_summary(self, profile) -> Dict[str, Any]:
        """Extract A&R summary from genre profile"""
        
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
        }
    
    def _save_checkpoint(self, results: List[Dict], current: int, total: int):
        """Save progress checkpoint"""
        
        checkpoint_data = {
            'progress': f"{current}/{total}",
            'timestamp': datetime.now().isoformat(),
            'results': results
        }
        
        checkpoint_file = f"billboard_checkpoint_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
        filepath = os.path.join(os.path.dirname(__file__), 'data', checkpoint_file)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(checkpoint_data, f, indent=2, default=str)
        
        print(f"💾 Checkpoint saved: {current}/{total} artists processed")
    
    def generate_comprehensive_analysis(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive Billboard Hot 100 analysis"""
        
        successful = [r for r in results if r.get('success', False)]
        
        if not successful:
            return {'error': 'No successful classifications'}
        
        # Primary genre distribution
        primary_genres = {}
        confidence_scores = []
        secondary_tag_counts = {}
        crossover_counts = {}
        market_segments = {}
        
        for result in successful:
            ar_summary = result['ar_summary']
            
            # Primary genres
            genre = ar_summary['primary_genre'] or 'unknown'
            primary_genres[genre] = primary_genres.get(genre, 0) + 1
            
            # Confidence scores
            confidence_scores.append(ar_summary['confidence_score'])
            
            # Secondary tags
            for tag in ar_summary['secondary_tags']:
                secondary_tag_counts[tag] = secondary_tag_counts.get(tag, 0) + 1
            
            # Crossover indicators
            for indicator in ar_summary['crossover_indicators']:
                crossover_counts[indicator] = crossover_counts.get(indicator, 0) + 1
            
            # Market segments
            market = ar_summary['market_segment']
            market_segments[market] = market_segments.get(market, 0) + 1
        
        analysis = {
            'total_artists': len(results),
            'successful_classifications': len(successful),
            'success_rate': len(successful) / len(results) * 100,
            'average_confidence': sum(confidence_scores) / len(confidence_scores) * 100,
            'primary_genre_distribution': dict(sorted(primary_genres.items(), key=lambda x: x[1], reverse=True)),
            'top_secondary_tags': dict(sorted(secondary_tag_counts.items(), key=lambda x: x[1], reverse=True)[:20]),
            'top_crossover_indicators': dict(sorted(crossover_counts.items(), key=lambda x: x[1], reverse=True)[:15]),
            'market_segment_distribution': dict(sorted(market_segments.items(), key=lambda x: x[1], reverse=True)),
            'confidence_brackets': {
                'high_confidence_90_plus': sum(1 for c in confidence_scores if c >= 0.9),
                'medium_confidence_70_89': sum(1 for c in confidence_scores if 0.7 <= c < 0.9),
                'low_confidence_below_70': sum(1 for c in confidence_scores if c < 0.7)
            }
        }
        
        return analysis
    
    def save_final_results(self) -> str:
        """Save complete analysis results"""
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"billboard_hot100_complete_analysis_{timestamp}.json"
        filepath = os.path.join(os.path.dirname(__file__), 'data', filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Generate comprehensive analysis
        analysis = self.generate_comprehensive_analysis(self.results)
        
        complete_results = {
            'analysis_metadata': {
                'analysis_date': datetime.now().isoformat(),
                'total_processing_time_minutes': (time.time() - self.start_time) / 60 if self.start_time else 0,
                'system_version': 'Hierarchical Genre Classification v2.0'
            },
            'summary_analysis': analysis,
            'detailed_results': self.results
        }
        
        with open(filepath, 'w') as f:
            json.dump(complete_results, f, indent=2, default=str)
        
        return filepath
    
    def display_final_summary(self, analysis: Dict[str, Any]):
        """Display comprehensive final summary"""
        
        print(f"\n📊 BILLBOARD HOT 100 - FINAL ANALYSIS REPORT")
        print("=" * 70)
        
        # Overall statistics
        print(f"📈 OVERALL PERFORMANCE:")
        print(f"   Total Artists: {analysis['total_artists']}")
        print(f"   Success Rate: {analysis['success_rate']:.1f}%")
        print(f"   Average Confidence: {analysis['average_confidence']:.1f}%")
        
        # Primary genre distribution
        print(f"\n🎵 PRIMARY GENRE DISTRIBUTION:")
        for genre, count in list(analysis['primary_genre_distribution'].items())[:8]:
            percentage = (count / analysis['successful_classifications']) * 100
            print(f"   {genre.upper()}: {count} artists ({percentage:.1f}%)")
        
        # Top secondary tags
        print(f"\n🏷️  TOP SECONDARY TAGS:")
        for tag, count in list(analysis['top_secondary_tags'].items())[:10]:
            percentage = (count / analysis['successful_classifications']) * 100
            print(f"   {tag}: {count} artists ({percentage:.1f}%)")
        
        # Market segments
        print(f"\n💼 MARKET SEGMENT BREAKDOWN:")
        for market, count in analysis['market_segment_distribution'].items():
            percentage = (count / analysis['successful_classifications']) * 100
            print(f"   {market}: {count} artists ({percentage:.1f}%)")
        
        # Confidence distribution
        print(f"\n📊 CONFIDENCE DISTRIBUTION:")
        conf = analysis['confidence_brackets']
        total = analysis['successful_classifications']
        print(f"   High (90%+): {conf['high_confidence_90_plus']} ({conf['high_confidence_90_plus']/total*100:.1f}%)")
        print(f"   Medium (70-89%): {conf['medium_confidence_70_89']} ({conf['medium_confidence_70_89']/total*100:.1f}%)")
        print(f"   Low (<70%): {conf['low_confidence_below_70']} ({conf['low_confidence_below_70']/total*100:.1f}%)")
        
        print("\n" + "=" * 70)

def main():
    """Main analysis function"""
    
    print("🎵 Starting Billboard Hot 100 Complete Genre Analysis")
    print("🎯 This will process ALL artists from your Billboard playlist")
    print("⏱️  Estimated time: ~12-15 minutes for 73 artists")
    
    input("\nPress Enter to begin analysis...")
    
    analyzer = BillboardFullAnalyzer()
    
    # Process all artists
    results = analyzer.analyze_all_billboard_artists()
    
    # Generate and display analysis
    analysis = analyzer.generate_comprehensive_analysis(results)
    analyzer.display_final_summary(analysis)
    
    # Save results
    results_file = analyzer.save_final_results()
    print(f"\n💾 Complete results saved: {results_file}")
    
    print("\n🎉 BILLBOARD HOT 100 ANALYSIS COMPLETE!")
    print("Ready for A&R team review and decision-making! 🎯")

if __name__ == "__main__":
    main() 