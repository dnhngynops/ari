"""
Merge Temporary Databases - Merge temp producer databases into main database

This script merges the temporary producer databases (created during batch URL collection)
into the main database so we can access all the collected URLs for data extraction.

Temporary databases found:
- temp_producer_data_dann_huff.db
- temp_producer_data_julian_bunetta.db
- temp_producer_data_metro_boomin.db
- temp_producer_data_charlie_handsome.db
- temp_producer_data_joey_moi.db
"""

import sqlite3
import os
import json
from datetime import datetime
from typing import Dict, List

# Database paths
MAIN_DB_PATH = "../data/music_industry_production.db"
TEMP_DB_DIR = "../data/"

class DatabaseMerger:
    """Merge temporary producer databases into main database"""
    
    def __init__(self):
        self.main_db_path = MAIN_DB_PATH
        self.temp_db_dir = TEMP_DB_DIR
        
    def find_temp_databases(self) -> List[str]:
        """Find all temporary producer databases"""
        temp_dbs = []
        
        for filename in os.listdir(self.temp_db_dir):
            if filename.startswith("temp_producer_data_") and filename.endswith(".db"):
                temp_dbs.append(os.path.join(self.temp_db_dir, filename))
        
        return temp_dbs
    
    def analyze_temp_database(self, temp_db_path: str) -> Dict:
        """Analyze what's in a temporary database"""
        producer_name = os.path.basename(temp_db_path).replace("temp_producer_data_", "").replace(".db", "").replace("_", " ").title()
        
        try:
            with sqlite3.connect(temp_db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                # Check producer_urls table
                cursor.execute("SELECT COUNT(*) as count FROM producer_urls")
                url_count = cursor.fetchone()['count']
                
                # Get URL categories
                cursor.execute("SELECT url_category, COUNT(*) as count FROM producer_urls GROUP BY url_category")
                categories = {}
                for row in cursor.fetchall():
                    categories[row['url_category']] = row['count']
                
                # Get producer name from data
                cursor.execute("SELECT DISTINCT producer_name FROM producer_urls LIMIT 1")
                actual_producer_name = cursor.fetchone()
                if actual_producer_name:
                    actual_producer_name = actual_producer_name['producer_name']
                
                return {
                    'temp_db_path': temp_db_path,
                    'inferred_producer': producer_name,
                    'actual_producer': actual_producer_name,
                    'url_count': url_count,
                    'categories': categories,
                    'status': 'ready_to_merge'
                }
                
        except Exception as e:
            return {
                'temp_db_path': temp_db_path,
                'inferred_producer': producer_name,
                'error': str(e),
                'status': 'error'
            }
    
    def merge_temp_database(self, temp_db_path: str) -> Dict:
        """Merge a single temporary database into the main database"""
        result = {
            'temp_db_path': temp_db_path,
            'urls_merged': 0,
            'sessions_merged': 0,
            'ai_summaries_merged': 0,
            'errors': []
        }
        
        try:
            # First, analyze the temp database
            analysis = self.analyze_temp_database(temp_db_path)
            if analysis['status'] == 'error':
                result['errors'].append(f"Failed to analyze temp database: {analysis['error']}")
                return result
            
            producer_name = analysis['actual_producer']
            
            # Connect to both databases
            with sqlite3.connect(temp_db_path) as temp_conn:
                temp_conn.row_factory = sqlite3.Row
                temp_cursor = temp_conn.cursor()
                
                with sqlite3.connect(self.main_db_path) as main_conn:
                    main_cursor = main_conn.cursor()
                    
                    # Merge producer_urls
                    temp_cursor.execute("SELECT * FROM producer_urls")
                    urls = temp_cursor.fetchall()
                    
                    for url in urls:
                        try:
                            main_cursor.execute("""
                                INSERT OR IGNORE INTO producer_urls
                                (producer_name, url, url_category, url_subcategory, title, snippet, 
                                 search_query, confidence_score, verified, active, metadata, capture_date)
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """, (
                                url['producer_name'],
                                url['url'],
                                url['url_category'],
                                url['url_subcategory'],
                                url['title'],
                                url['snippet'],
                                url['search_query'],
                                url['confidence_score'],
                                url['verified'],
                                url['active'],
                                url['metadata'],
                                url['capture_date']
                            ))
                            result['urls_merged'] += 1
                        except Exception as e:
                            result['errors'].append(f"Error merging URL {url['url']}: {e}")
                    
                    # Merge url_collection_sessions
                    temp_cursor.execute("SELECT * FROM url_collection_sessions")
                    sessions = temp_cursor.fetchall()
                    
                    for session in sessions:
                        try:
                            main_cursor.execute("""
                                INSERT OR IGNORE INTO url_collection_sessions
                                (producer_name, session_date, total_urls_found, total_queries, 
                                 session_duration_seconds, success_rate, session_metadata)
                                VALUES (?, ?, ?, ?, ?, ?, ?)
                            """, (
                                session['producer_name'],
                                session['session_date'],
                                session['total_urls_found'],
                                session['total_queries'],
                                session['session_duration_seconds'],
                                session['success_rate'],
                                session['session_metadata']
                            ))
                            result['sessions_merged'] += 1
                        except Exception as e:
                            result['errors'].append(f"Error merging session: {e}")
                    
                    # Merge producer_ai_summaries
                    temp_cursor.execute("SELECT * FROM producer_ai_summaries")
                    summaries = temp_cursor.fetchall()
                    
                    for summary in summaries:
                        try:
                            main_cursor.execute("""
                                INSERT OR IGNORE INTO producer_ai_summaries
                                (producer_name, summary_text, source_query, quality_score, 
                                 capture_date, search_session_id, verified, active)
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                            """, (
                                summary['producer_name'],
                                summary['summary_text'],
                                summary['source_query'],
                                summary['quality_score'],
                                summary['capture_date'],
                                summary['search_session_id'],
                                summary['verified'],
                                summary['active']
                            ))
                            result['ai_summaries_merged'] += 1
                        except Exception as e:
                            result['errors'].append(f"Error merging AI summary: {e}")
                    
                    main_conn.commit()
                    
            print(f"✅ Merged {producer_name}: {result['urls_merged']} URLs, {result['sessions_merged']} sessions, {result['ai_summaries_merged']} AI summaries")
            
        except Exception as e:
            result['errors'].append(f"Database merge error: {e}")
            print(f"❌ Error merging {temp_db_path}: {e}")
        
        return result
    
    def merge_all_temp_databases(self) -> Dict:
        """Merge all temporary databases into the main database"""
        temp_dbs = self.find_temp_databases()
        
        if not temp_dbs:
            print("No temporary databases found to merge")
            return {'status': 'no_temp_dbs'}
        
        print(f"Found {len(temp_dbs)} temporary databases to merge:")
        
        # Analyze all temp databases first
        analyses = []
        for temp_db in temp_dbs:
            analysis = self.analyze_temp_database(temp_db)
            analyses.append(analysis)
            print(f"  • {analysis['inferred_producer']}: {analysis.get('url_count', 0)} URLs")
        
        # Merge all databases
        merge_results = []
        total_urls = 0
        
        for temp_db in temp_dbs:
            result = self.merge_temp_database(temp_db)
            merge_results.append(result)
            total_urls += result['urls_merged']
        
        # Summary
        print(f"\n📊 MERGE SUMMARY:")
        print(f"   • Total URLs merged: {total_urls}")
        print(f"   • Databases processed: {len(temp_dbs)}")
        
        return {
            'status': 'completed',
            'temp_databases_found': len(temp_dbs),
            'total_urls_merged': total_urls,
            'analyses': analyses,
            'merge_results': merge_results
        }
    
    def verify_main_database(self) -> Dict:
        """Verify that URLs were merged successfully"""
        with sqlite3.connect(self.main_db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Check total URLs
            cursor.execute("SELECT COUNT(*) as count FROM producer_urls")
            total_urls = cursor.fetchone()['count']
            
            # Check URLs by producer
            cursor.execute("SELECT producer_name, COUNT(*) as count FROM producer_urls GROUP BY producer_name ORDER BY count DESC")
            producers = [dict(row) for row in cursor.fetchall()]
            
            print(f"\n🔍 MAIN DATABASE VERIFICATION:")
            print(f"   Total URLs: {total_urls}")
            print(f"   Producers with URLs:")
            for producer in producers:
                print(f"     • {producer['producer_name']}: {producer['count']} URLs")
            
            return {
                'total_urls': total_urls,
                'producers': producers
            }
    
    def cleanup_temp_databases(self, confirm: bool = False):
        """Clean up temporary databases after successful merge"""
        if not confirm:
            print("⚠️  Use cleanup_temp_databases(confirm=True) to actually delete temp databases")
            return
        
        temp_dbs = self.find_temp_databases()
        
        for temp_db in temp_dbs:
            try:
                os.remove(temp_db)
                print(f"🗑️  Deleted: {temp_db}")
            except Exception as e:
                print(f"❌ Error deleting {temp_db}: {e}")

def main():
    """Main merge function"""
    merger = DatabaseMerger()
    
    print("🔄 Starting database merge process...")
    
    # Merge all temporary databases
    results = merger.merge_all_temp_databases()
    
    # Verify the merge
    merger.verify_main_database()
    
    print("\n✅ Database merge completed!")
    print("   Next steps:")
    print("   1. Run data extraction on the merged URLs")
    print("   2. Use cleanup_temp_databases(confirm=True) to delete temp files")

if __name__ == "__main__":
    main() 