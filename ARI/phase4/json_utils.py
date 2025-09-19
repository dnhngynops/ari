# File: json_utils.py
# Purpose: Phase 4 specific utilities for working with JSON files

import json
import os
from pathlib import Path

# Define the data directory relative to this file (phase4/data)
PHASE4_DATA_DIR = Path(__file__).parent / "data"

def ensure_data_dir():
    """Ensure that the phase4 data directory exists"""
    # Check if our data directory exists, and create it if it doesn't
    if not PHASE4_DATA_DIR.exists():
        PHASE4_DATA_DIR.mkdir(parents=True)
        print(f"Created phase4 data directory: {PHASE4_DATA_DIR}")

def load_json_file(filename):
    """Load data from a JSON file, or return None if file doesn't exist"""
    # Construct the full path to the file
    file_path = PHASE4_DATA_DIR / filename
    
    # Check if the file exists
    if file_path.exists():
        try:
            # Open and read the file
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            # Handle errors in the JSON format
            print(f"Error reading {filename}: {e}")
            return None
    # If file doesn't exist, return None
    return None

def save_json_file(data, filename):
    """Save data to a JSON file"""
    # Make sure our data directory exists
    ensure_data_dir()
    
    # Construct the full path to the file
    file_path = PHASE4_DATA_DIR / filename
    
    # Open the file and write the data as JSON
    with open(file_path, 'w', encoding='utf-8') as f:
        # indent=2 makes the JSON file nicely formatted with 2-space indents
        # sort_keys=True sorts the keys alphabetically for consistent output
        json.dump(data, f, indent=2, sort_keys=True)
    
    print(f"Saved data to {file_path}") 