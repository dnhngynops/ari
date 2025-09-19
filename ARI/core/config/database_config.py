#!/usr/bin/env python3
"""
Centralized Database Configuration
Provides consistent database paths and settings across all phases
"""

import os
from pathlib import Path

# Project root - works from any phase directory
PROJECT_ROOT = Path(__file__).parent.parent.parent
DATA_DIR = PROJECT_ROOT / "data"

# Main production database
DATABASE_PATH = str(DATA_DIR / "music_industry_production.db")

# Backup database path generator
def get_backup_path(suffix: str = None) -> str:
    """Generate backup database path with optional suffix"""
    if suffix:
        return str(DATA_DIR / f"music_industry_production_backup_{suffix}.db")
    else:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return str(DATA_DIR / f"music_industry_production_backup_{timestamp}.db")

# Temp database path generator
def get_temp_path(name: str) -> str:
    """Generate temporary database path"""
    return str(DATA_DIR / f"music_industry_temp_{name}.db")

# Database validation
def validate_database_path() -> bool:
    """Validate that database path exists and is accessible"""
    try:
        # Create data directory if it doesn't exist
        DATA_DIR.mkdir(exist_ok=True)
        
        # Check if database exists
        if not Path(DATABASE_PATH).exists():
            print(f"⚠️ Database not found: {DATABASE_PATH}")
            return False
            
        # Check if database is accessible
        import sqlite3
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' LIMIT 1")
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"❌ Database validation failed: {e}")
        return False

# Database info
def get_database_info() -> dict:
    """Get database information and stats"""
    if not validate_database_path():
        return {"error": "Database not accessible"}
    
    try:
        import sqlite3
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Get table list
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        # Get database size
        size = Path(DATABASE_PATH).stat().st_size
        
        # Get basic stats
        stats = {}
        if 'songs' in tables:
            cursor.execute("SELECT COUNT(*) FROM songs")
            stats['songs'] = cursor.fetchone()[0]
        
        if 'artists' in tables:
            cursor.execute("SELECT COUNT(*) FROM artists")
            stats['artists'] = cursor.fetchone()[0]
        
        if 'playlists' in tables:
            cursor.execute("SELECT COUNT(*) FROM playlists")
            stats['playlists'] = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "path": DATABASE_PATH,
            "size_mb": round(size / (1024 * 1024), 2),
            "tables": tables,
            "stats": stats
        }
        
    except Exception as e:
        return {"error": f"Failed to get database info: {e}"}

if __name__ == "__main__":
    # Test the configuration
    print("🗄️ Database Configuration Test")
    print("=" * 40)
    
    info = get_database_info()
    if "error" in info:
        print(f"❌ {info['error']}")
    else:
        print(f"✅ Database: {info['path']}")
        print(f"📊 Size: {info['size_mb']} MB")
        print(f"🔢 Tables: {len(info['tables'])}")
        print(f"📈 Stats: {info['stats']}") 