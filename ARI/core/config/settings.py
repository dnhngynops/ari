"""
Configuration settings for the ARI Music Industry Data Project.
Centralizes all environment variables and database settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directories
PROJECT_ROOT = Path(__file__).parent.parent.parent  # Go up from core/config/ to project root
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"
CHROME_PROFILES_DIR = PROJECT_ROOT / "chrome_profiles"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Database configuration
DATABASE_PATH = str(DATA_DIR / "music_industry_production.db")

# API Configuration
SPOTIFY_CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID')
SPOTIFY_CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET')
GENIUS_ACCESS_TOKEN = os.getenv('GENIUS_ACCESS_TOKEN')
CHARTMETRIC_REFRESH_TOKEN = os.getenv('CHARTMETRIC_REFRESH_TOKEN')

# Scraping configuration
CHROME_PROFILE_PATH = str(CHROME_PROFILES_DIR / "chrome_profile_ari")
DEFAULT_DELAY = 1  # seconds between requests
MAX_RETRIES = 3

# Logging configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

# Validation
def validate_config():
    """Validate that required configuration is present."""
    required_vars = {
        'SPOTIFY_CLIENT_ID': SPOTIFY_CLIENT_ID,
        'SPOTIFY_CLIENT_SECRET': SPOTIFY_CLIENT_SECRET,
        'GENIUS_ACCESS_TOKEN': GENIUS_ACCESS_TOKEN,
        'CHARTMETRIC_REFRESH_TOKEN': CHARTMETRIC_REFRESH_TOKEN,
    }
    
    missing = [var for var, value in required_vars.items() if not value]
    
    if missing:
        raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
    
    return True

if __name__ == "__main__":
    try:
        validate_config()
        print("✅ Configuration is valid")
        print(f"Database path: {DATABASE_PATH}")
        print(f"Chrome profile: {CHROME_PROFILE_PATH}")
    except ValueError as e:
        print(f"❌ Configuration error: {e}") 