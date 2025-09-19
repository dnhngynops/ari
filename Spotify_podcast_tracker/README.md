# 🎧 Spotify Podcast Tracker

A Python application to track and analyze your Spotify podcast listening habits.

## Features

- Track recently played podcasts
- Monitor listening progress and habits
- Generate listening statistics and visualizations
- Export data for further analysis

## Setup

### 1. Install Dependencies

```bash
pip3 install -r requirements.txt
```

### 2. Spotify API Setup

1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard/applications)
2. Create a new app
3. Copy your Client ID and Client Secret
4. Set the Redirect URI to: `http://127.0.0.1:8888/callback`

### 3. Configure Environment

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your Spotify credentials:
   ```
   SPOTIFY_CLIENT_ID=your_actual_client_id
   SPOTIFY_CLIENT_SECRET=your_actual_client_secret
   ```

### 4. Run the Application

```bash
python3 podcast_tracker.py
```

## Usage

### 🎯 Getting Your Weekly Baseline Data

Since Spotify's API only provides the last 50 tracks (not historical data by date), you have these options:

#### Option 1: Start Fresh Tracking (Recommended)
```bash
# Run daily to build historical data
python3 continuous_tracker.py
```

#### Option 2: One-time Analysis
```bash
# Analyze whatever podcasts are in your last 50 tracks
python3 weekly_analysis.py
```

#### Option 3: Simple Check
```bash
# Quick check of recent podcasts
python3 podcast_tracker.py
```

### 🤖 Automated Tracking Setup

To get reliable weekly baseline data, set up automated daily tracking:

```bash
# Get setup instructions
python3 setup_automation.py

# Or run daily manually
./run_daily.sh
```

### 📊 Understanding Your Data

The trackers will:
- **Save data** to `data/` folder in JSON and CSV formats
- **Calculate weekly hours** and listening patterns
- **Track unique shows** and episode counts
- **Build historical database** over time

### ⏰ Timeline for Baseline Data

- **Week 1**: Start tracking, limited data
- **Week 2-3**: Emerging patterns visible
- **Week 4+**: Solid baseline established

## Tools Overview

| Tool | Purpose | When to Use |
|------|---------|-------------|
| `podcast_tracker.py` | Simple podcast check | Quick status check |
| `weekly_analysis.py` | Analyze last 50 tracks | One-time analysis |
| `continuous_tracker.py` | Build historical data | Daily/weekly runs |
| `setup_automation.py` | Setup automated tracking | Initial setup |

## Next Steps

- Set up daily tracking to build baseline data
- Add data visualization dashboard  
- Create listening habit analysis
- Add export functionality 