# 🧹 SAFE MANUAL CLEANUP PLAN & ORGANIZATION GUIDE

## 📋 Current Analysis (Based on File Dates & Sizes)

### 🏆 KEEP THESE FILES (Core Working Code)
**DO NOT DELETE THESE UNDER ANY CIRCUMSTANCES:**

#### Main Applications (Most Recent & Complex)
- `playlist_scraper_v4_timeseries.py` (1136 lines, Jun 9) - **MAIN PLAYLIST SCRAPER**
- `publisher_finder_working.py` (772 lines, May 24) - **WORKING PUBLISHER FINDER**  
- `fixed_production_credit_aggregator.py` (593 lines, Jun 9) - **LATEST CREDIT AGGREGATOR**
- `spotify_credit_extractor_vision.py` (190 lines) - **VISION CREDIT EXTRACTOR**

#### Essential Data & Config
- `music_industry.db` - **MAIN DATABASE**
- `curated_playlists_corrected.txt` - **PLAYLIST URLS**
- `requirements.txt` - **DEPENDENCIES**
- `.env` - **API KEYS**

#### Important Utilities
- `database_migration_timeseries.py` (Jun 8) - **DATABASE MIGRATIONS**
- `add_manual_credits.py` (Jun 8) - **MANUAL CREDIT ADDITIONS**
- `database_query.py` (Jun 8) - **DATABASE QUERIES**

---

## 🗑️ SAFE TO DELETE (Step by Step)

### Step 1: Test Files (Safe to Delete)
```bash
# Delete obvious test files
rm test_*.py
rm debug_*.py  # EXCEPT keep debug_chrome_navigation.py if you want
rm cleanup_directory.py  # This was just created
```

### Step 2: Old Versions (Check Content First)
```bash
# Move to archive folder first, then delete later
mkdir -p archive_old_versions

# Old playlist scrapers (we have v4)
mv playlist_scraper.py archive_old_versions/
mv playlist_scraper_v2.py archive_old_versions/
mv playlist_scraper_v3.py archive_old_versions/
mv spotify_playlist_scraper*.py archive_old_versions/

# Old publisher versions (we have working version)
mv publisher_finder_updated.py archive_old_versions/

# Old credit aggregators (we have fixed version)
mv production_credit_aggregator.py archive_old_versions/
mv credit_aggregator.py archive_old_versions/
```

### Step 3: Logs & Temporary Files
```bash
# Archive log files (keep for reference but move out of main dir)
mkdir -p archive_logs
mv *.log archive_logs/
mv *.json archive_logs/  # Except keep important ones
```

### Step 4: Backup Database Files
```bash
mkdir -p archive_database_backups
mv music_industry.db.backup* archive_database_backups/
```

---

## 📁 RECOMMENDED ORGANIZATION STRUCTURE

### Future Directory Structure:
```
ARI/
├── src/                          # Main source code
│   ├── scrapers/
│   │   ├── playlist_scraper_v4_timeseries.py
│   │   ├── publisher_finder_working.py
│   │   └── spotify_credit_extractor_vision.py
│   ├── credit_extraction/
│   │   ├── fixed_production_credit_aggregator.py
│   │   └── vision_helpers.py
│   ├── database/
│   │   ├── database_migration_timeseries.py
│   │   ├── database_query.py
│   │   └── add_manual_credits.py
│   └── utils/
│       └── json_utils.py
├── data/
│   ├── music_industry.db
│   ├── curated_playlists_corrected.txt
│   └── sample_playlists.txt
├── config/
│   ├── requirements.txt
│   └── .env
├── tests/                        # All test files here
│   ├── test_playlist_scraper.py
│   ├── test_credit_extraction.py
│   └── debug_tools/
├── archives/                     # Old versions
│   ├── old_versions/
│   ├── logs/
│   └── database_backups/
├── chrome_profiles/              # Browser profiles
│   └── automation_profile/
└── docs/
    ├── README.md
    └── SETUP.md
```

---

## 🎯 BEST PRACTICES FOR STAYING ORGANIZED

### 1. **File Naming Convention**
```
# Good naming patterns:
main_feature_v[number].py           # playlist_scraper_v4.py
component_specific_purpose.py      # spotify_credit_extractor.py
test_[what_youre_testing].py       # test_credit_extraction.py
utility_[purpose].py               # utility_database.py

# Avoid:
temp.py, test.py, new_file.py, working.py
```

### 2. **Version Control Discipline**
```bash
# Before making major changes:
git add .
git commit -m "Working version before [what you're about to change]"

# Use branches for experiments:
git checkout -b feature/improve-credit-extraction
# Make changes...
git checkout main  # Go back if it doesn't work
```

### 3. **Archiving Strategy**
- **Never delete immediately** - move to archive folder first
- Keep archives for at least 30 days before permanent deletion
- Name archives with dates: `archive_2024_06_09/`

### 4. **Development Workflow**
```python
# Always work on copies for experiments:
cp working_file.py working_file_experiment.py
# Test changes in experiment file first
# Only replace original when experiment works
```

### 5. **Documentation Habits**
- Add dates and purposes to file headers
- Keep a CHANGELOG.md for major changes
- Comment WHY you made changes, not just what

---

## 🚀 IMMEDIATE ACTION PLAN

### Phase 1: Create Archive Structure
```bash
mkdir -p archive/{old_versions,logs,database_backups}
mkdir -p tests/debug_tools
```

### Phase 2: Move Files Safely (Do One Category at a Time)
1. **Test files** → `tests/`
2. **Old versions** → `archive/old_versions/`  
3. **Logs** → `archive/logs/`
4. **Database backups** → `archive/database_backups/`

### Phase 3: Verify Core Files Still Work
After each move, test that your main applications still run:
```bash
python playlist_scraper_v4_timeseries.py --help
python fixed_production_credit_aggregator.py
```

### Phase 4: Create Documentation
- Document what each remaining file does
- Create simple README with how to run everything

---

## ⚠️ SAFETY CHECKLIST

Before deleting ANYTHING:
- [ ] Core application files are identified and protected
- [ ] Files are moved to archive folder first (not deleted)
- [ ] Test that main functions still workxs
- [ ] Database and config files are backed up
- [ ] You understand what each file does

**Remember: You can always restore from archive if needed!**

---

## 🔧 Quick Commands for Current Cleanup

### Check what's safe to move:
```bash
# See all test files
ls test_*.py

# See all old playlist scrapers (keep v4)
ls playlist_scraper*.py | grep -v v4

# See all debug files
ls debug_*.py
```

### Create basic archive structure:
```bash
mkdir -p archive/{old_versions,logs,test_files}
```

### Move test files first (safest):
```bash
mv test_*.py archive/test_files/
```

This way you can clean up gradually and safely! 