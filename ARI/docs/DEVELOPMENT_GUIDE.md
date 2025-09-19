# ARI Development Guide

A guide to understanding and working with your professional music industry data platform.

## 🎓 Understanding Professional Code Organization

### What We Changed and Why

**Before (Scattered):**
```
ARI/
├── nmf_scraper_SQL.py           # 😕 Hard to find
├── playlist_manager.py          # 😕 What does this do?
├── setup_database.py            # 😕 Is this current?
├── some_test_script.py          # 😕 Lost track of this
└── another_random_file.py       # 😕 What was this for?
```

**After (Professional):**
```
ARI/
├── scripts/main.py              # 🎯 Clear entry point
├── core/                       # 🏛️ Shared infrastructure
│   ├── database/               # 🗄️ Database operations
│   ├── models/                 # 📊 Data structures
│   ├── utils/                  # 🔧 Helper functions
│   └── config/                 # ⚙️ Configuration
├── phase1/                     # 📊 Data collection
├── phase2/                     # 🔍 Credit aggregation
├── phase3/                     # 🎭 Profile population
├── phase4/                     # 🤝 Representation discovery
└── tests/                      # 🧪 All tests organized
```

### Key Professional Concepts

#### 1. **Separation of Concerns**
Each directory has ONE job:
- `phase1/` - ONLY data collection and time-series
- `phase2/` - ONLY credit aggregation
- `phase3/` - ONLY profile population (genre classification)
- `phase4/` - ONLY representation discovery
- `core/` - ONLY shared infrastructure
- `tests/` - ONLY testing

#### 2. **Entry Points**
Instead of running random scripts, you have clear entry points:
- `scripts/main.py` - For production use
- `tests/test_runner.py` - For testing
- `setup.py` - For setup

#### 3. **Configuration Management**
All settings in one place (`core/config/settings.py`):
- API keys
- File paths
- Default values
- Environment detection

## 🛠️ Development Workflow

### Adding New Functionality

#### Example: Adding Record Label Detection

1. **Plan the Feature**:
   ```bash
   # Where will it go?
   phase4/record_label_finder.py
   
   # How will users access it?
   python scripts/main.py data labels
   
   # How will you test it?
   tests/phase4/test_record_label_finder.py
   ```

2. **Create the Test First**:
   ```bash
   python tests/test_runner.py create record_label_finder phase4
   # Edit the test file with your expected behavior
   ```

3. **Create the Implementation**:
   ```bash
   # Create phase4/record_label_finder.py
   # Implement your logic
   ```

4. **Integrate with Main CLI**:
   ```python
   # Add to scripts/main.py
   elif args.data_type == 'labels':
       find_record_labels(args.artists)
   ```

### Testing Your Changes

```bash
# Test the specific function
python tests/test_runner.py run phase4/record_label_finder

# Test integration
python scripts/main.py data labels --help

# Test the full workflow
python scripts/main.py weekly --verbose
```

## 🧪 Testing Strategy

### Types of Tests You Should Create

1. **Unit Tests** (`tests/unit/`):
   - Test individual functions
   - Example: Testing a single API call

2. **Integration Tests** (`tests/integration/`):
   - Test multiple components together
   - Example: Database + API integration

3. **API Tests** (`tests/api/`):
   - Test external API connections
   - Example: Spotify API rate limits

4. **Scraper Tests** (`tests/scrapers/`):
   - Test web scraping functionality
   - Example: Handling different webpage formats

### Creating Good Tests

```python
# Good test example
def test_spotify_api_connection():
    """Test that we can connect to Spotify API."""
    from core.utils.spotify_client import SpotifyClient
    
    client = SpotifyClient()
    
    # Test that connection works
    result = client.test_connection()
    assert result is True
    
    print("✅ Spotify API connection works")
    return True
```

## 🔧 Code Organization Principles

### Import Structure

**Good (Absolute imports):**
```python
from core.config.settings import DATABASE_PATH
from core.database.connection import get_db_connection
from core.models.song import Song
```

**Avoid (Relative imports in main code):**
```python
from ..database.connection import get_db_connection  # Confusing
```

### Function Organization

**Good (Single responsibility):**
```python
def scrape_playlist_metadata(playlist_url):
    """Get playlist info only."""
    pass

def scrape_playlist_songs(playlist_url):
    """Get songs from playlist only."""
    pass
```

**Avoid (Does too much):**
```python
def scrape_playlist_and_save_to_database_and_send_email():
    """This function does too many things!"""
    pass
```

### Error Handling

**Professional approach:**
```python
import logging

logger = logging.getLogger(__name__)

def scrape_song_credits(song_id):
    try:
        # Your scraping logic
        credits = get_credits_from_api(song_id)
        return credits
    except requests.RequestException as e:
        logger.error(f"API request failed for song {song_id}: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error scraping song {song_id}: {e}")
        raise
```

## 📊 Database Best Practices

### Using the Database Manager

**Good (Use the manager):**
```python
from core.database.connection import db_manager

# Context manager automatically handles connections
with db_manager.get_connection() as conn:
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM songs WHERE artist = ?", (artist_name,))
    results = cursor.fetchall()
```

**Avoid (Manual connection management):**
```python
import sqlite3

# Manual connection (error-prone)
conn = sqlite3.connect("some_path.db")
cursor = conn.cursor()
# ... forgot to close connection!
```

### Data Models

**Use the Song model:**
```python
from core.models.song import Song

# Create from Spotify data
song = Song.from_spotify_track(spotify_track_data)

# Save to database
song_dict = song.to_dict()
# Insert song_dict into database
```

## 🚀 Deployment Preparation

Your structure is ready for:

1. **Automated Scheduling**:
   ```bash
   # Cron job ready
   0 9 * * 1 cd /path/to/ARI && python scripts/main.py weekly
   ```

2. **Team Collaboration**:
   - Clear structure for new developers
   - Separated concerns
   - Good documentation

3. **Scaling Up**:
   - Easy to add new data sources
   - Modular components
   - Professional error handling

## 🎯 Next Steps for Learning

1. **Practice the workflow**:
   ```bash
   python scripts/main.py weekly
   ```

2. **Create your first test**:
   ```bash
   python tests/test_runner.py create my_first_test unit
   ```

3. **Explore the codebase**:
   - Look at `core/models/song.py` for data structures
   - Check `core/config/settings.py` for configuration
   - Examine `core/database/connection.py` for database patterns

4. **Make a small change**:
   - Add a new configuration option
   - Create a simple utility function
   - Write a test for existing functionality

Remember: You now have a **professional-grade codebase**! 🏆 