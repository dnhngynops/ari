"""
Phase 4 Configuration Strategy Analysis

This script helps decide between JSON files vs database storage for publisher configuration data.
We'll analyze the current JSON data and provide recommendations for the best storage approach.
"""

import json
import sqlite3
from pathlib import Path
from typing import Dict, List
import os

class ConfigurationStrategy:
    """Analyzes and manages configuration data storage strategy"""
    
    def __init__(self):
        self.phase4_dir = Path(__file__).parent
        self.data_dir = self.phase4_dir / "data"
        self.db_path = self.phase4_dir.parent / "data" / "music_industry_production.db"
        
    def analyze_json_data(self) -> Dict:
        """Analyze current JSON configuration data"""
        analysis = {
            "json_files": {},
            "total_size": 0,
            "total_items": 0
        }
        
        # Analyze each JSON file
        json_files = [
            "publishers.json",
            "excluded_domains.json", 
            "music_publication_domains.json",
            "captcha_config.json"
        ]
        
        for filename in json_files:
            file_path = self.data_dir / filename
            if file_path.exists():
                with open(file_path, 'r') as f:
                    data = json.load(f)
                
                file_size = file_path.stat().st_size
                analysis["json_files"][filename] = {
                    "size_bytes": file_size,
                    "size_kb": round(file_size / 1024, 2),
                    "structure": type(data).__name__,
                    "item_count": self._count_items(data)
                }
                
                analysis["total_size"] += file_size
                analysis["total_items"] += analysis["json_files"][filename]["item_count"]
        
        return analysis
    
    def _count_items(self, data) -> int:
        """Count items in various data structures"""
        if isinstance(data, dict):
            if "major" in data and "indie" in data:
                # Publishers.json format
                return len(data["major"]) + len(data["indie"])
            else:
                return len(data)
        elif isinstance(data, list):
            return len(data)
        else:
            return 1
    
    def get_database_stats(self) -> Dict:
        """Get current database statistics"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Get table sizes
            cursor.execute("SELECT COUNT(*) FROM publishers")
            publisher_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM songwriter_publishers")
            relationship_count = cursor.fetchone()[0]
            
            # Get database file size
            db_size = self.db_path.stat().st_size
            
            return {
                "database_size_bytes": db_size,
                "database_size_kb": round(db_size / 1024, 2),
                "database_size_mb": round(db_size / (1024 * 1024), 2),
                "publisher_count": publisher_count,
                "relationship_count": relationship_count
            }
    
    def analyze_performance_implications(self) -> Dict:
        """Analyze performance implications of each approach"""
        json_analysis = self.analyze_json_data()
        
        return {
            "json_approach": {
                "pros": [
                    "Fast read access (loaded into memory)",
                    "Easy to edit and version control",
                    "Simple backup and restore",
                    "No database dependency",
                    "Quick startup time"
                ],
                "cons": [
                    "Manual synchronization needed",
                    "No relational integrity",
                    "Limited query capabilities",
                    "Potential data inconsistency",
                    "No concurrent access control"
                ],
                "performance": "Excellent for read-heavy operations",
                "maintenance": "Medium - requires manual updates"
            },
            "database_approach": {
                "pros": [
                    "Relational integrity",
                    "Powerful query capabilities",
                    "Concurrent access control",
                    "Automatic synchronization",
                    "Data consistency guarantees",
                    "Backup and transaction support"
                ],
                "cons": [
                    "Slightly slower read access",
                    "Database dependency",
                    "More complex setup",
                    "Requires migration scripts"
                ],
                "performance": "Good for complex queries and updates",
                "maintenance": "Low - automatic integrity"
            },
            "hybrid_approach": {
                "pros": [
                    "Best of both worlds",
                    "Fast reads from JSON cache",
                    "Reliable storage in database",
                    "Easy configuration management"
                ],
                "cons": [
                    "More complex implementation",
                    "Synchronization overhead",
                    "Potential cache invalidation issues"
                ],
                "performance": "Excellent with proper caching",
                "maintenance": "Medium - requires sync logic"
            }
        }
    
    def create_migration_plan(self) -> Dict:
        """Create a migration plan for moving JSON data to database"""
        return {
            "phase_1": {
                "title": "Create Configuration Tables",
                "tasks": [
                    "Create publishers_config table",
                    "Create excluded_domains table", 
                    "Create music_publication_domains table",
                    "Create captcha_config table"
                ],
                "sql_statements": [
                    """
                    CREATE TABLE IF NOT EXISTS publishers_config (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        publisher_name TEXT NOT NULL,
                        publisher_type TEXT NOT NULL, -- 'major' or 'indie'
                        variations TEXT NOT NULL, -- JSON array of variations
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                    """,
                    """
                    CREATE TABLE IF NOT EXISTS excluded_domains (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        domain TEXT NOT NULL UNIQUE,
                        reason TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                    """,
                    """
                    CREATE TABLE IF NOT EXISTS music_publication_domains (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        domain TEXT NOT NULL UNIQUE,
                        publication_name TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                    """,
                    """
                    CREATE TABLE IF NOT EXISTS captcha_config (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        config_key TEXT NOT NULL UNIQUE,
                        config_value TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                    """
                ]
            },
            "phase_2": {
                "title": "Migrate JSON Data",
                "tasks": [
                    "Parse publishers.json and insert into publishers_config",
                    "Parse excluded_domains.json and insert into excluded_domains",
                    "Parse music_publication_domains.json and insert into music_publication_domains",
                    "Parse captcha_config.json and insert into captcha_config"
                ]
            },
            "phase_3": {
                "title": "Update Publisher Data Class",
                "tasks": [
                    "Create database-backed PublisherData class",
                    "Implement caching for performance",
                    "Add database fallback for JSON files",
                    "Update all references to use new class"
                ]
            },
            "phase_4": {
                "title": "Testing and Validation",
                "tasks": [
                    "Test all publisher finder functionality",
                    "Validate data integrity",
                    "Performance benchmarking",
                    "Remove JSON files after validation"
                ]
            }
        }
    
    def recommend_approach(self) -> Dict:
        """Provide a recommendation based on analysis"""
        json_analysis = self.analyze_json_data()
        
        # Decision logic
        total_config_size = json_analysis["total_size"]
        total_items = json_analysis["total_items"]
        
        if total_config_size < 10000:  # Less than 10KB
            recommended = "json"
            reason = "Small configuration files perform better in JSON format"
        elif total_items > 1000:  # Large datasets
            recommended = "database"
            reason = "Large datasets benefit from database queries and relationships"
        else:
            recommended = "hybrid"
            reason = "Medium-sized configuration benefits from hybrid approach"
        
        return {
            "recommendation": recommended,
            "reason": reason,
            "current_size": f"{total_config_size} bytes ({total_config_size/1024:.1f} KB)",
            "current_items": total_items,
            "next_steps": self._get_next_steps(recommended)
        }
    
    def _get_next_steps(self, approach: str) -> List[str]:
        """Get next steps based on recommended approach"""
        if approach == "json":
            return [
                "Keep current JSON files",
                "Add version control for JSON files",
                "Implement JSON validation",
                "Add unit tests for JSON loading"
            ]
        elif approach == "database":
            return [
                "Run database migration",
                "Update PublisherData class",
                "Test database integration",
                "Remove JSON files after validation"
            ]
        else:  # hybrid
            return [
                "Implement hybrid PublisherData class",
                "Add database tables for config",
                "Implement caching mechanism",
                "Add synchronization logic"
            ]
    
    def generate_report(self) -> str:
        """Generate a comprehensive analysis report"""
        json_analysis = self.analyze_json_data()
        db_stats = self.get_database_stats()
        performance_analysis = self.analyze_performance_implications()
        recommendation = self.recommend_approach()
        
        report = f"""
# Phase 4 Configuration Strategy Report

## Current JSON Configuration
- Total files: {len(json_analysis['json_files'])}
- Total size: {json_analysis['total_size']} bytes ({json_analysis['total_size']/1024:.1f} KB)
- Total configuration items: {json_analysis['total_items']}

### File Breakdown:
"""
        
        for filename, details in json_analysis['json_files'].items():
            report += f"- {filename}: {details['item_count']} items ({details['size_kb']} KB)\n"
        
        report += f"""
## Current Database Status
- Database size: {db_stats['database_size_mb']} MB
- Publishers in database: {db_stats['publisher_count']}
- Publisher relationships: {db_stats['relationship_count']}

## Recommendation: {recommendation['recommendation'].upper()}
**Reason**: {recommendation['reason']}

### Next Steps:
"""
        
        for step in recommendation['next_steps']:
            report += f"1. {step}\n"
        
        return report


def main():
    """Main function to run configuration strategy analysis"""
    
    print("🔧 Phase 4 Configuration Strategy Analysis")
    print("=" * 60)
    
    strategy = ConfigurationStrategy()
    
    # Generate and display report
    report = strategy.generate_report()
    print(report)
    
    # Ask user for preference
    print("\n" + "=" * 60)
    print("🤔 What would you like to do?")
    print("1. Keep JSON files (current approach)")
    print("2. Migrate to database storage")
    print("3. Implement hybrid approach")
    print("4. See detailed migration plan")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == "1":
        print("\n✅ Keeping JSON files - no changes needed!")
        print("Your current setup is working well for the configuration size.")
        
    elif choice == "2":
        print("\n🔄 Database migration recommended!")
        migration_plan = strategy.create_migration_plan()
        print("\nMigration phases:")
        for phase_name, phase_info in migration_plan.items():
            print(f"\n{phase_name.upper()}: {phase_info['title']}")
            for task in phase_info['tasks']:
                print(f"  - {task}")
                
    elif choice == "3":
        print("\n🔀 Hybrid approach selected!")
        print("This will give you the best of both worlds.")
        print("Implementation details:")
        print("  - Keep JSON files for fast reads")
        print("  - Add database tables for relationships")
        print("  - Implement caching for performance")
        
    elif choice == "4":
        migration_plan = strategy.create_migration_plan()
        print("\n📋 Detailed Migration Plan:")
        for phase_name, phase_info in migration_plan.items():
            print(f"\n{phase_name.upper()}: {phase_info['title']}")
            for task in phase_info['tasks']:
                print(f"  - {task}")
            if 'sql_statements' in phase_info:
                print("  SQL Statements:")
                for sql in phase_info['sql_statements']:
                    print(f"    {sql.strip()}")
    
    else:
        print("\n❌ Invalid choice. Please run the script again.")


if __name__ == "__main__":
    main() 