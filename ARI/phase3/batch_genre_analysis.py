#!/usr/bin/env python3
"""
Batch Genre Analysis for A&R Teams
Billboard Hot 100 Artist Analysis - Batch Processing
"""

import os
import sys
import json
import time
from datetime import datetime
from typing import Dict, List, Optional, Any

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from phase3.genre_classification_system import GenreClassificationSystem

class ARBatchProcessor:
    """
    A&R-focused batch processing for genre classification
    """
    
    def __init__(self):
        self.genre_system = GenreClassificationSystem()
        self.results = []
        
    def analyze_artist_batch(self, artist_names: List[str]) -> List[Dict[str, Any]]:
        """Analyze a batch of artists for A&R insights"""
        
        print(f"🎵 A&R BATCH ANALYSIS: {len(artist_names)} ARTISTS")
        print("=" * 60)
        print(f"📅 Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🎯 Target: Billboard Hot 100 Artists")
        print("=" * 60)
        
        batch_results = []
        
        for i, artist_name in enumerate(artist_names, 1):
            print(f"\n🎤 [{i}/{len(artist_names)}] ANALYZING: {artist_name}")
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
                    'processed_at': datetime.now().isoformat()
                })
                
                # Display quick summary
                self._display_quick_summary(profile, ar_summary)
                
                # Brief pause between artists
                time.sleep(1)
                
            except Exception as e:
                print(f"❌ Error analyzing {artist_name}: {e}")
                batch_results.append({
                    'artist_name': artist_name,
                    'error': str(e),
                    'processed_at': datetime.now().isoformat()
                })
        
        self.results.extend(batch_results)
        return batch_results
    
    def _extract_ar_summary(self, profile) -> Dict[str, Any]:
        """Extract A&R-relevant summary from hierarchical genre profile"""
        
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
            'playlist_strategy': profile.a_and_r_insights.get('playlist_strategy', 'Unknown'),
            'target_demographic': profile.a_and_r_insights.get('target_demographic', 'Unknown')
        }
    
    def _display_quick_summary(self, profile, ar_summary: Dict[str, Any]):
        """Display quick A&R summary for each artist"""
        
        print(f"   🎯 Primary Genre: {(ar_summary['primary_genre'] or 'Unknown').upper()}")
        print(f"   📊 Confidence: {ar_summary['confidence_score']:.1%}")
        print(f"   🏷️  Secondary Tags: {', '.join(ar_summary['secondary_tags'][:4]) if ar_summary['secondary_tags'] else 'None'}")
        print(f"   🔄 Crossover: {', '.join(ar_summary['crossover_indicators'][:3]) if ar_summary['crossover_indicators'] else 'None'}")
        print(f"   💼 Market: {ar_summary['market_segment']}")
        print(f"   📻 Radio: {', '.join(ar_summary['radio_formats'][:2]) if ar_summary['radio_formats'] else 'Unknown'}")
        print(f"   ⚡ Priority: {', '.join(ar_summary['signing_considerations'][:2]) if ar_summary['signing_considerations'] else 'Unknown'}")
        print(f"   📋 Data: {ar_summary['active_sources']}/{ar_summary['total_classifications']} sources/classifications")
    
    def generate_ar_report(self, batch_results: List[Dict[str, Any]]) -> str:
        """Generate comprehensive A&R report"""
        
        report = []
        report.append("🎯 A&R BATCH ANALYSIS REPORT")
        report.append("=" * 60)
        report.append(f"📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"🎵 Artists Analyzed: {len(batch_results)}")
        report.append("")
        
        # Summary statistics
        successful_analyses = [r for r in batch_results if 'profile' in r]
        
        if successful_analyses:
            avg_confidence = sum(r['ar_summary']['confidence_score'] for r in successful_analyses) / len(successful_analyses)
            most_common_genre = max(
                set(r['ar_summary']['primary_genre'] for r in successful_analyses if r['ar_summary']['primary_genre']),
                key=lambda x: sum(1 for r in successful_analyses if r['ar_summary']['primary_genre'] == x),
                default="Unknown"
            )
            
            report.append("📊 BATCH STATISTICS:")
            report.append(f"   ✅ Successful Classifications: {len(successful_analyses)}/{len(batch_results)}")
            report.append(f"   🎯 Average Confidence: {avg_confidence:.1%}")
            report.append(f"   🏆 Most Common Genre: {most_common_genre}")
            report.append("")
        
        # Individual artist analysis
        report.append("🎤 INDIVIDUAL ARTIST ANALYSIS:")
        report.append("-" * 40)
        
        for i, result in enumerate(batch_results, 1):
            artist_name = result['artist_name']
            
            if 'profile' in result:
                ar_summary = result['ar_summary']
                report.append(f"[{i}] {artist_name}")
                report.append(f"    Genre: {ar_summary['primary_genre']} ({ar_summary['confidence_score']:.1%})")
                report.append(f"    Market: {ar_summary['market_segment']}")
                report.append(f"    Crossover: {', '.join(ar_summary['crossover_indicators'][:3])}")
                report.append(f"    Radio: {', '.join(ar_summary['radio_formats'][:2])}")
                report.append(f"    Priority: {', '.join(ar_summary['signing_considerations'][:2])}")
                report.append("")
            else:
                report.append(f"[{i}] {artist_name}")
                report.append(f"    ❌ Analysis failed: {result.get('error', 'Unknown error')}")
                report.append("")
        
        return "\n".join(report)
    
    def save_results(self, filename: Optional[str] = None) -> str:
        """Save batch results to JSON file"""
        
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"ar_batch_analysis_{timestamp}.json"
        
        filepath = os.path.join(os.path.dirname(__file__), 'data', filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(self.results, f, indent=2, default=str)
        
        return filepath

    def _display_batch_summary(self, results: List[Dict[str, Any]]):
        """Display comprehensive batch analysis summary"""
        
        print(f"\n🎯 BATCH ANALYSIS SUMMARY")
        print("=" * 50)
        
        # Success rate - successful results have 'profile' key
        successful = [r for r in results if 'profile' in r]
        print(f"✅ Success Rate: {len(successful)}/{len(results)} ({len(successful)/len(results)*100:.1f}%)")
        
        if not successful:
            print("❌ No successful classifications to analyze")
            return
        
        # Primary genre distribution
        primary_genres = {}
        confidence_scores = []
        secondary_tag_counts = {}
        crossover_counts = {}
        
        for result in successful:
            ar_summary = result['ar_summary']
            
            # Primary genre distribution
            primary_genre = ar_summary['primary_genre'] or 'unknown'
            primary_genres[primary_genre] = primary_genres.get(primary_genre, 0) + 1
            
            # Confidence scores
            confidence_scores.append(ar_summary['confidence_score'])
            
            # Secondary tags
            for tag in ar_summary['secondary_tags']:
                secondary_tag_counts[tag] = secondary_tag_counts.get(tag, 0) + 1
            
            # Crossover indicators
            for indicator in ar_summary['crossover_indicators']:
                crossover_counts[indicator] = crossover_counts.get(indicator, 0) + 1
        
        # Primary Genre Distribution
        print(f"\n🎵 PRIMARY GENRE DISTRIBUTION:")
        for genre, count in sorted(primary_genres.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / len(successful)) * 100
            print(f"   {genre.upper()}: {count} artists ({percentage:.1f}%)")
        
        # Confidence Statistics
        if confidence_scores:
            avg_confidence = sum(confidence_scores) / len(confidence_scores)
            print(f"\n📊 CONFIDENCE STATISTICS:")
            print(f"   Average Confidence: {avg_confidence:.1%}")
            print(f"   High Confidence (>90%): {sum(1 for c in confidence_scores if c > 0.9)} artists")
            print(f"   Medium Confidence (70-90%): {sum(1 for c in confidence_scores if 0.7 <= c <= 0.9)} artists")
            print(f"   Low Confidence (<70%): {sum(1 for c in confidence_scores if c < 0.7)} artists")
        
        # Top Secondary Tags
        if secondary_tag_counts:
            print(f"\n🏷️  TOP SECONDARY TAGS:")
            top_tags = sorted(secondary_tag_counts.items(), key=lambda x: x[1], reverse=True)[:10]
            for tag, count in top_tags:
                percentage = (count / len(successful)) * 100
                print(f"   {tag}: {count} artists ({percentage:.1f}%)")
        
        # Top Crossover Indicators
        if crossover_counts:
            print(f"\n🔄 TOP CROSSOVER INDICATORS:")
            top_crossover = sorted(crossover_counts.items(), key=lambda x: x[1], reverse=True)[:8]
            for indicator, count in top_crossover:
                percentage = (count / len(successful)) * 100
                print(f"   {indicator}: {count} artists ({percentage:.1f}%)")
        
        # A&R Insights
        print(f"\n💼 A&R INSIGHTS:")
        high_priority_artists = [r for r in successful 
                               if any('High' in str(consideration) for consideration in r['ar_summary']['signing_considerations'])]
        print(f"   High Priority Artists: {len(high_priority_artists)}/{len(successful)} ({len(high_priority_artists)/len(successful)*100:.1f}%)")
        
        mainstream_potential = [r for r in successful 
                              if any('crossover' in str(indicator).lower() for indicator in r['ar_summary']['crossover_indicators'])]
        print(f"   Mainstream Crossover Potential: {len(mainstream_potential)}/{len(successful)} ({len(mainstream_potential)/len(successful)*100:.1f}%)")
        
        print("\n" + "=" * 50)

def main():
    """Main batch processing function"""
    
    # Billboard Hot 100 test artists
    billboard_artists = [
        "Billie Eilish",
        "Sabrina Carpenter", 
        "Lady Gaga",
        "Gracie Abrams",
        "Drake"
    ]
    
    print("🎵 STARTING A&R BATCH PROCESSING")
    print("🎯 Target: Billboard Hot 100 Artists")
    print(f"📋 Artists: {', '.join(billboard_artists)}")
    print()
    
    # Initialize processor
    processor = ARBatchProcessor()
    
    # Run batch analysis
    batch_results = processor.analyze_artist_batch(billboard_artists)
    
    # Display batch summary with hierarchical genre statistics
    processor._display_batch_summary(batch_results)
    
    # Generate comprehensive report
    print("\n" + "=" * 60)
    print("📊 GENERATING A&R COMPREHENSIVE REPORT")
    print("=" * 60)
    
    report = processor.generate_ar_report(batch_results)
    print(report)
    
    # Save results
    results_file = processor.save_results()
    print(f"\n💾 Results saved to: {results_file}")
    
    print("\n🎉 BATCH PROCESSING COMPLETE!")
    print("🎯 Ready for A&R review and system refinement")

if __name__ == "__main__":
    main() 