#!/usr/bin/env python3
"""
ARI Project Setup Script
Helps new users get started quickly with the music industry data platform.
"""

import os
import sys
from pathlib import Path
import subprocess

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def check_environment_file():
    """Check if .env file exists and is configured."""
    env_file = Path(".env")
    
    if not env_file.exists():
        print("📝 Creating .env file from template...")
        try:
            subprocess.run(["cp", "config/env_example.txt", ".env"], check=True)
            print("✅ .env file created")
            print("⚠️  Please edit .env file with your actual API keys")
            return False
        except subprocess.CalledProcessError:
            print("❌ Failed to create .env file")
            return False
    
    # Check if keys are set
    with open(env_file) as f:
        content = f.read()
        
    if "your_spotify_client_id_here" in content:
        print("⚠️  .env file exists but contains placeholder values")
        print("   Please edit .env file with your actual API keys")
        return False
    
    print("✅ .env file exists and appears configured")
    return True

def install_dependencies():
    """Install project dependencies."""
    print("📦 Installing dependencies...")
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "config/requirements.txt"
        ], check=True)
        print("✅ Dependencies installed")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False

def test_configuration():
    """Test that configuration is working."""
    print("🔧 Testing configuration...")
    try:
        result = subprocess.run([
            sys.executable, "config/settings.py"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Configuration is valid")
            return True
        else:
            print("❌ Configuration test failed:")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ Configuration test error: {e}")
        return False

def setup_database():
    """Set up the database."""
    print("🗄️ Setting up database...")
    try:
        result = subprocess.run([
            sys.executable, "scripts/main.py", "setup"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Database setup complete")
            return True
        else:
            print("❌ Database setup failed:")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ Database setup error: {e}")
        return False

def main():
    """Main setup function."""
    print("🚀 ARI Music Industry Data Platform Setup")
    print("=" * 45)
    
    # Check Python version
    if not check_python_version():
        return 1
    
    # Check environment file
    env_configured = check_environment_file()
    
    # Install dependencies
    if not install_dependencies():
        return 1
    
    # Test configuration (only if env is configured)
    if env_configured:
        if not test_configuration():
            print("\n⚠️  Configuration issues detected.")
            print("   Please check your .env file and API keys")
            return 1
        
        # Set up database
        if not setup_database():
            return 1
    
    # Success message
    print("\n" + "=" * 45)
    print("🎉 Setup Complete!")
    
    if not env_configured:
        print("\n📋 Next Steps:")
        print("1. Edit .env file with your actual API keys")
        print("2. Run: python config/settings.py  # to test config")
        print("3. Run: python scripts/main.py setup  # to set up database")
        print("4. Run: python scripts/main.py weekly  # for your first data collection")
    else:
        print("\n🎯 Ready to use!")
        print("Run: python scripts/main.py weekly")
    
    print("\n📚 Documentation: docs/QUICK_START.md")
    
    return 0

if __name__ == "__main__":
    sys.exit(main()) 