#!/usr/bin/env python3
"""
Setup Automation for Continuous Podcast Tracking
Helps set up automated tracking via cron jobs
"""

import os
import subprocess
from pathlib import Path

def get_project_path():
    """Get the absolute path to this project"""
    return Path(__file__).parent.absolute()

def create_cron_command():
    """Create the cron command for automated tracking"""
    project_path = get_project_path()
    python_path = subprocess.check_output(['which', 'python3']).decode().strip()
    
    # Cron command to run daily at 9 AM
    cron_command = f"0 9 * * * cd {project_path} && {python_path} continuous_tracker.py >> {project_path}/logs/cron.log 2>&1"
    
    return cron_command

def setup_logging():
    """Create logs directory"""
    logs_dir = Path(__file__).parent / "logs"
    logs_dir.mkdir(exist_ok=True)
    return logs_dir

def main():
    """Main setup function"""
    print("🔄 Podcast Tracker Automation Setup")
    print("=" * 50)
    
    project_path = get_project_path()
    logs_dir = setup_logging()
    
    print(f"📁 Project path: {project_path}")
    print(f"📝 Logs directory: {logs_dir}")
    
    # Create cron command
    cron_command = create_cron_command()
    
    print(f"\n🤖 Automated Tracking Setup:")
    print(f"   To run the tracker automatically every day at 9 AM:")
    print(f"   \n   1. Open your crontab:")
    print(f"      crontab -e")
    print(f"   \n   2. Add this line:")
    print(f"      {cron_command}")
    print(f"   \n   3. Save and exit")
    
    print(f"\n📊 Manual Tracking Options:")
    print(f"   • Daily: python3 continuous_tracker.py")
    print(f"   • Weekly analysis: python3 weekly_analysis.py")
    print(f"   • One-time check: python3 podcast_tracker.py")
    
    print(f"\n💡 Recommendations:")
    print(f"   🎯 Start with manual daily runs for 1-2 weeks")
    print(f"   🤖 Then set up automation once you're happy with it")
    print(f"   📊 After 2-3 weeks, you'll have solid baseline data!")
    
    # Create a simple run script
    run_script_path = project_path / "run_daily.sh"
    with open(run_script_path, 'w') as f:
        f.write(f"""#!/bin/bash
# Daily Podcast Tracker Runner
cd {project_path}
python3 continuous_tracker.py
echo "Daily tracking complete at $(date)"
""")
    
    # Make executable
    os.chmod(run_script_path, 0o755)
    
    print(f"\n📄 Created helper script: {run_script_path}")
    print(f"   You can run: ./run_daily.sh")

if __name__ == "__main__":
    main() 