#!/usr/bin/env python3
"""
Reclassify Existing URLs
========================

Reclassifies all existing URLs in the database using our improved 
classification system with proper social media detection.

This will fix the URLs that were misclassified due to the previous
issues with social media pattern matching.
"""

import sqlite3
import logging
import time
from datetime import datetime
from typing import Dict, List
import sys
import os

# Add project paths
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)
sys.path.insert(0, current_dir)

from safe_producer_collector import SafeProducerCollector

class URLReclassifier:
    """Reclassifies existing URLs with improved classification system"""
    
    def __init__(self, db_path: str = "/Users/kooj/Desktop/koojcodes/ARI/data/music_industry_production.db"):
        self.db_path = db_path
        self.setup_logging()
        self.collector = SafeProducerCollector(db_path)
        
    def setup_logging(self):
        """Setup logging for reclassification"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = f"url_reclassification_{timestamp}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"📝 Logging to: {log_file}")
    
    def get_classification_summary_before(self) -> Dict:
        """Get current classification summary"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Overall stats
                cursor.execute("SELECT COUNT(*) FROM producer_urls")
                total_urls = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(DISTINCT producer_name) FROM producer_urls")
                total_producers = cursor.fetchone()[0]
                
                # Category breakdown
                cursor.execute("""
                    SELECT url_category, COUNT(*) as count 
                    FROM producer_urls 
                    GROUP BY url_category 
                    ORDER BY count DESC
                """)
                categories = dict(cursor.fetchall())
                
                # Social media breakdown
                cursor.execute("""
                    SELECT COUNT(*) FROM producer_urls 
                    WHERE url LIKE '%instagram.com%' OR url LIKE '%youtube.com%' 
                    OR url LIKE '%facebook.com%' OR url LIKE '%tiktok.com%' 
                    OR url LIKE '%twitter.com%' OR url LIKE '%x.com%'
                """)
                total_social_urls = cursor.fetchone()[0]
                
                cursor.execute("""
                    SELECT COUNT(*) FROM producer_urls 
                    WHERE url_category = 'social_media'
                """)
                classified_social = cursor.fetchone()[0]
                
                return {
                    'total_urls': total_urls,
                    'total_producers': total_producers,
                    'categories': categories,
                    'total_social_urls': total_social_urls,
                    'classified_social': classified_social,
                    'misclassified_social': total_social_urls - classified_social
                }
        except Exception as e:
            self.logger.error(f"Error getting classification summary: {e}")
            return {}
    
    def reclassify_all_urls(self) -> Dict:
        """Reclassify all URLs in the database"""
        start_time = time.time()
        stats = {
            'total_processed': 0,
            'reclassified': 0,
            'unchanged': 0,
            'errors': 0,
            'social_media_fixed': 0,
            'changes_by_category': {}
        }
        
        self.logger.info("🚀 Starting URL reclassification...")
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get all URLs to reclassify
                cursor.execute("""
                    SELECT id, url, title, snippet, url_category 
                    FROM producer_urls 
                    ORDER BY id
                """)
                urls = cursor.fetchall()
                
                self.logger.info(f"📊 Found {len(urls)} URLs to reclassify")
                
                for i, (url_id, url, title, snippet, old_category) in enumerate(urls, 1):
                    try:
                        # Use our improved classification
                        title = title or ""
                        snippet = snippet or ""
                        
                        classification = self.collector._classify_url_comprehensive(url, title, snippet)
                        new_category = classification['category']
                        
                        if new_category != old_category:
                            # Update the category
                            cursor.execute("""
                                UPDATE producer_urls 
                                SET url_category = ? 
                                WHERE id = ?
                            """, (new_category, url_id))
                            
                            stats['reclassified'] += 1
                            
                            # Track category changes
                            change_key = f"{old_category} -> {new_category}"
                            stats['changes_by_category'][change_key] = stats['changes_by_category'].get(change_key, 0) + 1
                            
                            # Track social media fixes specifically
                            if new_category == 'social_media' and old_category != 'social_media':
                                stats['social_media_fixed'] += 1
                                self.logger.debug(f"🎵 Fixed social media: {url[:80]}...")
                        else:
                            stats['unchanged'] += 1
                        
                        stats['total_processed'] += 1
                        
                        # Progress updates
                        if i % 100 == 0:
                            print(f"🔄 Progress: {i}/{len(urls)} ({i/len(urls)*100:.1f}%) - Reclassified: {stats['reclassified']}")
                    
                    except Exception as e:
                        stats['errors'] += 1
                        self.logger.error(f"Error reclassifying URL {url}: {e}")
                
                # Commit all changes
                conn.commit()
        
        except Exception as e:
            self.logger.error(f"Error during reclassification: {e}")
            stats['errors'] += 1
        
        duration = time.time() - start_time
        stats['duration'] = duration
        
        self.logger.info("✅ Reclassification complete!")
        return stats
    
    def print_reclassification_summary(self, before_stats: Dict, after_stats: Dict, reclassification_stats: Dict):
        """Print comprehensive reclassification summary"""
        print(f"\n{'='*80}")
        print("🔄 URL RECLASSIFICATION SUMMARY")
        print(f"{'='*80}")
        
        print(f"\n📊 PROCESSING RESULTS:")
        print(f"   🔄 URLs processed: {reclassification_stats['total_processed']}")
        print(f"   ✅ Reclassified: {reclassification_stats['reclassified']}")
        print(f"   ⏸️  Unchanged: {reclassification_stats['unchanged']}")
        print(f"   ❌ Errors: {reclassification_stats['errors']}")
        print(f"   ⏱️  Duration: {reclassification_stats['duration']:.1f}s")
        
        print(f"\n🎵 SOCIAL MEDIA FIXES:")
        print(f"   Before: {before_stats.get('classified_social', 0)} URLs classified as social_media")
        print(f"   After:  {after_stats.get('classified_social', 0)} URLs classified as social_media")
        print(f"   Fixed:  {reclassification_stats['social_media_fixed']} URLs promoted to social_media")
        
        print(f"\n📈 CATEGORY CHANGES:")
        for change, count in sorted(reclassification_stats['changes_by_category'].items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"   {change}: {count} URLs")
        
        print(f"\n📊 BEFORE vs AFTER COMPARISON:")
        print(f"{'Category':<20} {'Before':<10} {'After':<10} {'Change':<10}")
        print(f"{'-'*50}")
        
        all_categories = set(before_stats.get('categories', {}).keys()) | set(after_stats.get('categories', {}).keys())
        for category in sorted(all_categories):
            before_count = before_stats.get('categories', {}).get(category, 0)
            after_count = after_stats.get('categories', {}).get(category, 0)
            change = after_count - before_count
            change_str = f"+{change}" if change > 0 else str(change)
            print(f"{category:<20} {before_count:<10} {after_count:<10} {change_str:<10}")

def main():
    print("🔄 URL Reclassification Tool")
    print("=" * 50)
    
    reclassifier = URLReclassifier()
    
    # Get before stats
    print("\n📊 Getting current classification state...")
    before_stats = reclassifier.get_classification_summary_before()
    
    print(f"\n📋 CURRENT STATE:")
    print(f"   Total URLs: {before_stats.get('total_urls', 0)}")
    print(f"   Total Producers: {before_stats.get('total_producers', 0)}")
    print(f"   Social media URLs found: {before_stats.get('total_social_urls', 0)}")
    print(f"   Classified as social_media: {before_stats.get('classified_social', 0)}")
    print(f"   Misclassified social: {before_stats.get('misclassified_social', 0)}")
    
    # Ask for confirmation
    response = input(f"\n🚀 Ready to reclassify {before_stats.get('total_urls', 0)} URLs? (y/N): ")
    if response.lower() != 'y':
        print("❌ Reclassification cancelled.")
        return
    
    # Perform reclassification
    reclassification_stats = reclassifier.reclassify_all_urls()
    
    # Get after stats
    print("\n📊 Getting updated classification state...")
    after_stats = reclassifier.get_classification_summary_before()
    
    # Print summary
    reclassifier.print_reclassification_summary(before_stats, after_stats, reclassification_stats)

if __name__ == "__main__":
    main() 