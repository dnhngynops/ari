# 🎵 Streamlined Music Industry Analysis Pipeline

## ✨ **What's New & Improved**

### **🔧 Integrated Artist Normalization**
- **Phase 1** now **automatically normalizes artist data** after playlist scraping
- No more manual normalization step needed!
- Collaborative tracks like "21 Savage, Lil Durk, Metro Boomin" are automatically split into individual artists
- Creates proper `artists` and `song_artists` tables for normalized data structure

### **🗄️ Centralized Database Configuration**
- All database paths now centralized in `core/config/database_config.py`
- Consistent database access across all phases
- Better error handling and validation
- Automatic backup path generation

### **🚀 Complete Pipeline Runner**
- New `run_full_pipeline.py` script runs all phases sequentially
- Automatic environment validation
- Better error handling and progress reporting
- Database status monitoring

## 📋 **Quick Start Guide**

### **Option 1: Run Complete Pipeline**
```bash
# Run all phases (1→2→3→4)
python run_full_pipeline.py

# Run specific phases
python run_full_pipeline.py --phases 1 2 3

# Run single phase
python run_full_pipeline.py --phase 1
```

### **Option 2: Run Individual Phases**
```bash
# Phase 1: Playlist scraping + artist normalization
python phase1/scrapers/playlist_scraper_v4_timeseries.py --file data/curated_playlists.txt --session-name "Week1"

# Phase 2: Credit extraction
python phase2/tests/phase2_batch_processor.py

# Phase 3: Genre classification
python phase3/setup_artist_genres_table.py
python phase3/producer_songwriter_genre_system.py

# Phase 4: Real name extraction
python phase4/get_hiphop_producers.py
```

## 🔍 **Pipeline Overview**

### **Phase 1: Playlist Scraping + Artist Normalization**
- **Input**: Curated playlist URLs (`data/curated_playlists.txt`)
- **Process**: 
  - Scrapes Spotify playlists using time-series framework
  - **Automatically normalizes collaborative artist names**
  - Creates baseline song and artist data
- **Output**: `songs`, `artists`, `song_artists`, `playlists` tables populated
- **New Feature**: `--skip-normalization` flag to disable auto-normalization

### **Phase 2: Credit Extraction**
- **Input**: Songs from Phase 1
- **Process**: Extracts songwriter and producer credits from various sources
- **Output**: `songwriters`, `song_credits` tables populated

### **Phase 3: Genre Classification**
- **Input**: Artists and songs from previous phases
- **Process**: Classifies genres using multiple APIs (Spotify, Last.fm, etc.)
- **Output**: `artist_genres`, `song_genres`, `producer_genres` tables populated

### **Phase 4: Real Name Extraction**
- **Input**: Producer names from Phase 3
- **Process**: Extracts real names from publisher databases
- **Output**: Producer real names and publisher information

## 🛠️ **Database Structure**

### **Core Tables**
- `songs` - Song metadata
- `artists` - Individual artist records (normalized)
- `song_artists` - Many-to-many relationship between songs and artists
- `playlists` - Playlist metadata
- `songwriters` - Songwriter/producer credits
- `song_credits` - Song-credit relationships

### **Genre Tables**
- `artist_genres` - Artist genre classifications
- `song_genres` - Song genre classifications  
- `producer_genres` - Producer genre classifications

### **Snapshots & Time-Series**
- `playlist_snapshots` - Time-series playlist data
- `playlist_snapshot_songs` - Historical song positions

## 🎯 **Usage Examples**

### **Complete Fresh Start**
```bash
# Run everything from scratch
python run_full_pipeline.py

# Check database status
python run_full_pipeline.py --status

# Validate environment
python run_full_pipeline.py --validate
```

### **Update Existing Data**
```bash
# Update playlists only (no credits)
python run_full_pipeline.py --phase 1 --scrape-only

# Run credits extraction only
python run_full_pipeline.py --phase 2

# Re-classify genres
python run_full_pipeline.py --phase 3
```

### **Testing & Development**
```bash
# Test Phase 1 with small dataset
python phase1/scrapers/playlist_scraper_v4_timeseries.py --file test_playlists.txt --session-name "Test" --scrape-only

# Skip normalization for debugging
python phase1/scrapers/playlist_scraper_v4_timeseries.py --file data/curated_playlists.txt --session-name "Debug" --skip-normalization
```

## 🔧 **Configuration**

### **Database Configuration**
- **Location**: `core/config/database_config.py`
- **Default Database**: `data/music_industry_production.db`
- **Backup Generation**: Automatic with timestamps
- **Validation**: Built-in database health checks

### **Playlist Configuration**
- **Location**: `data/curated_playlists.txt`
- **Format**: One Spotify playlist URL per line
- **Comments**: Lines starting with `#` are ignored
- **Categories**: Organized by genre/type for better analysis

## 📊 **Monitoring & Troubleshooting**

### **Check Database Status**
```bash
python run_full_pipeline.py --status
```

### **Common Issues & Solutions**

1. **Database Path Issues**
   - **Problem**: Different phases using different database paths
   - **Solution**: Now centralized in `database_config.py`

2. **Artist Normalization Forgotten**
   - **Problem**: Manual step often skipped
   - **Solution**: Now automatic in Phase 1

3. **Pipeline Coordination**
   - **Problem**: Running phases out of order
   - **Solution**: Use `run_full_pipeline.py` for proper sequencing

## 🎉 **Benefits of New System**

1. **🔄 Automatic Normalization**: No more manual artist data cleanup
2. **📍 Centralized Config**: Consistent database access everywhere
3. **🚀 Streamlined Execution**: One command runs entire pipeline
4. **✅ Better Validation**: Environment checks before execution
5. **📊 Progress Monitoring**: Real-time status and error reporting
6. **🔧 Flexible Usage**: Run full pipeline or individual phases

## 🎯 **Next Steps**

After running the pipeline:

1. **Verify Data**: Check database status and record counts
2. **Analyze Results**: Use the populated database for analysis
3. **Update Playlists**: Change URLs to current week and re-run Phase 1
4. **Monitor Changes**: Time-series data shows playlist evolution
5. **Expand Analysis**: Use the clean data for deeper insights

---

**Ready to run the streamlined pipeline!** 🚀 