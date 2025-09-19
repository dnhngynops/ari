#!/usr/bin/env python3
"""
Configuration file for Spotify Podcast Tracker
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Spotify API Configuration
SPOTIFY_CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID')
SPOTIFY_CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET')
SPOTIFY_REDIRECT_URI = os.getenv('SPOTIFY_REDIRECT_URI', 'http://127.0.0.1:8888/callback')

# Required Spotify scopes for podcast tracking
SPOTIFY_SCOPES = [
    'user-read-recently-played',
    'user-read-playback-state',
    'user-read-currently-playing',
    'user-library-read',
    'user-read-playback-position'
]

# Data storage settings
DATA_DIR = 'data'
CACHE_DIR = '.cache'

# Ensure directories exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True) 