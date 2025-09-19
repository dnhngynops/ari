# ARI Quick Start Guide

Welcome to your professional music industry data platform! 🎵

## 🚀 First Time Setup

### 1. Environment Configuration
```bash
# Your .env file should already exist, but verify your API keys:
cat .env

# Edit if needed:
# SPOTIFY_CLIENT_ID=your_actual_client_id
# SPOTIFY_CLIENT_SECRET=your_actual_client_secret  
# GENIUS_ACCESS_TOKEN=your_actual_access_token
```

### 2. Database Initialization
```bash
# Set up your database (only needed once)
python scripts/main.py setup
```

### 3. Test Your Setup
```bash
# Validate configuration
python core/config/settings.py

# Check available commands
python scripts/main.py --help
```

## 📅 Weekly Workflow

This is your main workflow - what you'll do every week:

```bash
# Run complete weekly data collection (Phases 1-2)
python scripts/main.py weekly

# Or with custom playlist file
python scripts/main.py weekly --playlists data/my_custom_playlists.txt

# Or skip a phase if needed
python scripts/main.py weekly --skip-phase2  # Skip credit aggregation

# Note: Phase 3 (genre classification) is complete, Phase 4 (representation discovery) is in development
```

## 🔧 Development Workflow

### Running Individual Phases

```bash
# Phase 1: Scrape playlists and songs
python scripts/main.py phase1

# Phase 2: Extract production credits
python scripts/main.py phase2

# Additional data collection
python scripts/main.py data publishers
```

### Testing Your Code

```bash
# List available tests
python tests/test_runner.py list

# Create a new test
python tests/test_runner.py create spotify_api_test api

# Run a specific test  
python tests/test_runner.py run api/spotify_api_test

# Run all tests in a category
python tests/test_runner.py run-all api
```

### Database Operations

```bash
# Interactive database queries
python scripts/main.py query

# Or run specific SQL
python scripts/main.py query --sql "SELECT COUNT(*) FROM songs"
```

## 🗂️ File Organization

Your project is now organized like this:

```
ARI/
├── scripts/main.py          # 🎯 Main entry point - start here!
├── core/                    # Shared infrastructure
│   ├── database/           # Database operations
│   ├── models/             # Data structures
│   ├── utils/              # Helper functions
│   └── config/             # Configuration & settings
├── phase1/                  # Data collection & time-series
│   ├── scrapers/           # Playlist scrapers
│   └── tests/              # Phase 1 tests
├── phase2/                  # Credit aggregation
│   ├── extractors/         # Credit extraction engines
│   └── tests/              # Phase 2 tests
├── phase3/                  # Profile population (genre classification)
├── phase4/                  # Representation discovery (managers, publishers, labels)
├── data/                   # Data files & database
├── tests/integration/      # Integration tests
├── docs/                   # Documentation  
└── logs/                   # Application logs
```

## 🎓 Understanding the Structure

### Key Concepts:

1. **Entry Point**: `scripts/main.py` is your command center
2. **Phases**: Your workflow is split into logical phases
3. **Modularity**: Each piece has a specific job
4. **Configuration**: All settings in one place
5. **Testing**: Organized approach to quality

### Your Main Scripts (Now Organized):

- **Playlist Scraper**: `phase1/scrapers/playlist_scraper_v4_timeseries.py`
- **Credit Aggregator**: `phase2/extractors/fixed_production_credit_aggregator.py`
- **Genre Classification**: `phase3/song_genre_classification_system.py`
- **Publisher Finder**: `phase3/publisher_finder_working.py` (legacy)
- **Database Setup**: `core/database/setup_database.py`

## 🆘 Troubleshooting

### Common Issues:

1. **Import Errors**: Some scripts might need import updates
   - Use: `python run_script.py scrapers/script_name.py` as workaround
   
2. **Missing API Keys**: 
   - Check your `.env` file
   - Run: `python core/config/settings.py` to validate

3. **Database Issues**:
   - Recreate: `python scripts/main.py setup`
   - Query: `python scripts/main.py query`

### Getting Help:

- Check logs in `logs/ari.log`
- Use `--verbose` flag for detailed output
- Test individual components with the test runner

## 🔮 Future Features (Phase 4: Representation Discovery)

Ready for development:
- Manager finder: `python scripts/main.py data managers`
- Publisher finder: `python scripts/main.py data publishers`
- Record label finder: `python scripts/main.py data labels`
- Booking agent finder: `python scripts/main.py data agents`
- Automated scheduling: Built-in foundation ready

---

**Remember**: You now have a professional data platform! 🏆
Start with `python scripts/main.py weekly` for your regular workflow. 