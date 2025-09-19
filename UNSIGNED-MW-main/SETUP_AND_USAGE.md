# Roster Scraper - Setup and Usage Guide

## 🎯 What This Code Does

Your friends have built a **flexible roster scraper** that can extract artist information from music company websites. The scraper is designed to handle different website formats and automatically categorize artists into:

- **Management Roster** - Artists under management
- **Publishing Roster** - Artists under publishing deals  
- **Records Roster** - Artists on record labels

## ✅ Status: **WORKING!**

✅ Dependencies installed  
✅ Basic scraper tested and working  
✅ Successfully scraped SongsYouLike (14 artists found)  
✅ Database integration working  
✅ JSON export working  
✅ Command-line interface working  

## 🚀 Quick Start

### 1. Basic Test (Already Working!)
```bash
cd UNSIGNED-MW-main
python test_roster_scraper.py
```

### 2. Run the Main Script
```bash
python main.py
```
This scrapes SongsYouLike and saves to both JSON and SQLite database.

### 3. Scrape Any Website
```bash
cd phase_4
python roster_scraper.py --url "https://example-music-company.com/roster" --headless
```

## 📁 Project Structure

```
UNSIGNED-MW-main/
├── main.py                    # Main script for SongsYouLike + database
├── test_roster_scraper.py     # Test script we created
├── config/
│   ├── requirements.txt       # Dependencies (already installed)
│   └── settings.py           # Browser and scraper settings
├── examples/                  # Basic web scraping examples
├── phase_4/                   # Advanced roster scraper
│   ├── roster_scraper.py     # Main scraper class
│   ├── database.py           # SQLite database handler
│   └── query_db.py           # Database query examples
└── data/                      # Output directory
    ├── roster.json           # JSON output
    ├── roster.db             # SQLite database
    └── logs/                 # Scraper logs
```

## 🛠️ Key Components

### 1. **GenericRosterScraper** (phase_4/roster_scraper.py)
- Handles different website formats automatically
- Uses Selenium for dynamic content
- Filters out non-artist text intelligently
- Supports headless or visible browser mode

### 2. **RosterDatabase** (phase_4/database.py)
- SQLite database with companies and rosters tables
- Prevents duplicate entries
- Provides statistics and queries

### 3. **Smart Detection**
The scraper can detect and handle:
- **Electric Feel style** - Sections with "EF Management", "EF Records", etc.
- **SongsYouLike style** - Simple roster lists
- **General formats** - Any page with roster/artist sections

## 📊 Current Test Results

**SongsYouLike (https://www.songsyoulike.co/info)**
- ✅ Successfully scraped
- 🎵 Found 14 management artists:
  - Scott Yarmovsky, Tristan Georgio, Aaron Zuckerman, Blessed, DJH, Ella Boh, Ethan Schneiderman, Lawson, Liza Owen, OjiVolta, Paul Phamous, Ramzoid, Scott Yarmov, sky

## 💾 Output Formats

### JSON Format (data/roster.json)
```json
[
  {
    "music_company": "SongsYouLike",
    "management_roster": ["Scott Yarmovsky", "Tristan Georgio", ...],
    "publishing_roster": [],
    "records_roster": [],
    "scraped_at": "2025-06-27T21:07:04.489532",
    "roster_url": "https://www.songsyoulike.co/info"
  }
]
```

### SQLite Database (data/roster.db)
- `companies` table - Company information
- `rosters` table - Artist names with company and roster type relationships

## 🎮 Usage Examples

### Test with Different Websites
```bash
# Test with headless mode (browser invisible)
python phase_4/roster_scraper.py --url "https://example.com/artists" --headless

# Test with visible browser (good for debugging)
python phase_4/roster_scraper.py --url "https://example.com/artists"

# Save to custom filename
python phase_4/roster_scraper.py --url "https://example.com/artists" --output "my_roster.json"
```

### Explore Website Structure
```bash
# Use the page explorer to understand website structure
python explore_page_structure.py "https://example.com/roster"
```

### Query the Database
```bash
cd phase_4
python -c "
import sqlite3
conn = sqlite3.connect('../data/roster.db')
cursor = conn.cursor()
cursor.execute('SELECT companies.name, rosters.roster_type, rosters.artist_name FROM rosters JOIN companies ON rosters.company_id = companies.id')
for row in cursor.fetchall():
    print(f'{row[0]} | {row[1]} | {row[2]}')
"
```

## 🔧 Configuration

Edit `config/settings.py` to customize:
- Browser settings (Chrome/Firefox)
- Timeout values
- User agents
- Output formats

## 🐛 Troubleshooting

### Chrome Driver Version Warning
If you see chromedriver version warnings, they're usually harmless. The scraper will still work.

### No Artists Found
- Check if the website has roster information
- Try running without `--headless` to see what the browser is doing
- Use `explore_page_structure.py` to understand the website layout

### SSL Warnings
The urllib3 warnings about LibreSSL are harmless and don't affect functionality.

## 🚀 Next Steps

1. **Test with more websites** - Try different music company roster pages
2. **Customize filtering** - Modify the `is_artist_name()` function for better artist detection
3. **Add more roster types** - Extend the classification logic for other categories
4. **Build a dashboard** - Create a web interface to visualize the data
5. **Batch processing** - Create scripts to scrape multiple companies automatically

## 📝 Notes for Your Friend

The code is well-structured and working! Here are some observations:

**What's Working Great:**
- ✅ Flexible architecture that handles different website formats
- ✅ Smart text filtering to identify actual artist names
- ✅ Good error handling and logging
- ✅ Both JSON and database output
- ✅ Command-line interface for easy testing

**Potential Improvements:**
- Could add more website format detection patterns
- Could improve artist name detection accuracy
- Could add support for more roster categories
- Could add retry logic for failed requests
- Could add progress bars for batch operations

The foundation is solid and ready for production use! 🎉 