#!/usr/bin/env python3
"""
Weekly Phase 1 Automation Example
Demonstrates how to set up automated weekly playlist extraction
"""

import os
import sys
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

def log_message(message: str):
    """Log message with timestamp"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}")

def run_weekly_extraction():
    """Run complete weekly Phase 1 pipeline"""
    log_message("🚀 Starting Weekly Phase 1 Automation")
    
    # Change to project directory
    project_root = Path(__file__).parent.parent.parent
    os.chdir(project_root)
    
    log_message(f"📁 Working directory: {os.getcwd()}")
    
    try:
        # Step 1: Check system status
        log_message("📊 Checking system status...")
        result = subprocess.run([
            sys.executable, "-m", "phase1.cli", "status"
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            log_message("❌ System status check failed!")
            log_message(f"Error: {result.stderr}")
            return False
        
        log_message("✅ System status check passed")
        
        # Step 2: Run complete pipeline
        log_message("🎵 Starting complete extraction pipeline...")
        result = subprocess.run([
            sys.executable, "-m", "phase1.cli", "pipeline", "--all"
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            log_message("❌ Pipeline execution failed!")
            log_message(f"Error: {result.stderr}")
            return False
        
        log_message("✅ Pipeline execution completed successfully")
        log_message("📊 Weekly extraction and integration completed!")
        
        return True
        
    except Exception as e:
        log_message(f"❌ Automation error: {e}")
        return False

def setup_cron_job():
    """Example of how to set up cron job for weekly automation"""
    cron_command = f"""
# Phase 1 Weekly Automation - Every Friday at 12:00 PM
0 12 * * FRI cd {Path(__file__).parent.parent.parent} && python3 phase1/examples/weekly_automation.py >> logs/phase1_weekly.log 2>&1
"""
    
    print("📅 To set up weekly automation, add this to your crontab:")
    print("   Run: crontab -e")
    print("   Add:")
    print(cron_command)

def main():
    """Main automation function"""
    if len(sys.argv) > 1 and sys.argv[1] == "--setup-cron":
        setup_cron_job()
        return
    
    # Create logs directory if it doesn't exist
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    
    # Run weekly extraction
    success = run_weekly_extraction()
    
    if success:
        log_message("🎉 Weekly automation completed successfully!")
        sys.exit(0)
    else:
        log_message("💥 Weekly automation failed!")
        sys.exit(1)

if __name__ == "__main__":
    main() 