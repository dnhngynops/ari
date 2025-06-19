# ARI Music Industry Data Project

A comprehensive tool for collecting, processing, and analyzing music industry data from Spotify, Genius, and other sources.

## 📁 Project Structure

```
ARI/
├── scripts/               # Entry point scripts
│   └── main.py           # Main CLI interface
├── src/                  # Source code
│   ├── models/          # Data models
│   ├── scrapers/        # Data collection tools
│   ├── credit_extraction/ # Credit aggregation
│   ├── database/        # Database operations
│   └── utils/           # Shared utilities
├── config/              # Configuration
│   ├── settings.py      # Centralized settings
│   ├── requirements.txt # Dependencies
│   └── env_example.txt  # Environment template
├── data/                # Data files and databases
├── logs/                # Application logs
├── tests/               # Test files
├── docs/                # Documentation
└── archives/            # Old versions and backups
```

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Clone and navigate to project
cd ARI

# Install dependencies
pip install -r config/requirements.txt

# Setup environment variables
cp config/env_example.txt .env
# Edit .env with your API keys
```

### 2. Initialize Database

```bash
python scripts/main.py setup
```

### 3. Main Operations

```bash
# Scrape playlists
python scripts/main.py scrape --playlists playlist_urls.txt

# Extract production credits
python scripts/main.py credits

# Find publishers for songwriters
python scripts/main.py publishers

# Query database interactively
python scripts/main.py query
```

## 🛠️ Features

### Data Collection
- **Spotify Playlists**: Scrape songs from any Spotify playlist
- **Production Credits**: Extract detailed production credits from Genius
- **Publisher Information**: Find publisher data for songwriters

### Database Management
- **SQLite Database**: Structured storage of all music data
- **Relationship Mapping**: Links between songs, songwriters, and publishers
- **Migration Support**: Easy database schema updates

### API Integrations
- **Spotify Web API**: Track metadata and playlist data
- **Genius API**: Lyrics and production credit information
- **Web Scraping**: Publisher and additional metadata

## 📊 Data Models

- **Songs**: Track metadata, audio features, popularity
- **Songwriters**: Creator information and relationships  
- **Publishers**: Publishing company data and deals
- **Credits**: Production and writing credits with roles
- **Playlists**: Playlist metadata and track associations

## 🔧 Configuration

All configuration is centralized in `config/settings.py`:
- API credentials
- Database paths
- Logging settings
- Scraping parameters

## 📋 Requirements

See `config/requirements.txt` for full dependency list. Key requirements:
- Python 3.8+
- Selenium WebDriver
- Spotify Web API access
- Genius API access

## 📖 Documentation

- Setup guides in `docs/` folder
- Code documentation in source files
- Database schema in `src/database/schema.py`
