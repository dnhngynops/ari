#!/usr/bin/env python3
"""
Test runner for ARI project.
Organizes and manages all test scripts to avoid losing track of them.
"""

import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime

# Add project paths
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

def list_tests():
    """List all available test scripts."""
    test_dirs = {
        "unit": "Unit tests - test individual functions",
        "integration": "Integration tests - test multiple components together", 
        "api": "API tests - test API connections and responses",
        "database": "Database tests - test database operations",
        "scrapers": "Scraper tests - test web scraping functionality"
    }
    
    print("📋 Available Test Categories:")
    print("=" * 40)
    
    for test_dir, description in test_dirs.items():
        dir_path = Path(f"tests/{test_dir}")
        if dir_path.exists():
            test_files = list(dir_path.glob("test_*.py"))
            print(f"\n🔹 {test_dir.upper()}: {description}")
            if test_files:
                for test_file in test_files:
                    print(f"   - {test_file.name}")
            else:
                print("   - No tests yet")
        else:
            print(f"\n🔹 {test_dir.upper()}: {description}")
            print("   - Directory doesn't exist yet")


def create_test_template(test_name: str, category: str = "unit"):
    """Create a new test script from template."""
    test_dir = Path(f"tests/{category}")
    test_dir.mkdir(parents=True, exist_ok=True)
    
    test_file = test_dir / f"test_{test_name}.py"
    
    if test_file.exists():
        print(f"❌ Test file already exists: {test_file}")
        return
    
    template = f'''#!/usr/bin/env python3
"""
Test: {test_name}
Category: {category}
Created: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

Description: 
    [Add description of what this test does]

Usage:
    python tests/test_runner.py run {category}/{test_name}
"""

import sys
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

def test_{test_name}():
    """Main test function."""
    print("🧪 Testing: {test_name}")
    
    # TODO: Add your test code here
    
    print("✅ Test passed!")
    return True

def main():
    """Run the test."""
    try:
        result = test_{test_name}()
        if result:
            print("✅ All tests passed!")
            return 0
        else:
            print("❌ Test failed!")
            return 1
    except Exception as e:
        print(f"❌ Test error: {{e}}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
'''
    
    with open(test_file, 'w') as f:
        f.write(template)
    
    print(f"✅ Created test: {test_file}")
    print(f"📝 Edit the file to add your test logic")


def run_test(test_path: str):
    """Run a specific test."""
    test_file = Path(f"tests/{test_path}")
    if not test_file.name.endswith('.py'):
        test_file = Path(f"tests/{test_path}.py")
    
    if not test_file.exists():
        print(f"❌ Test not found: {test_file}")
        return False
    
    print(f"🚀 Running test: {test_file}")
    print("=" * 40)
    
    # Set up environment
    env = {
        "PYTHONPATH": f"{project_root}:{project_root}/src",
        **dict(os.environ)
    }
    
    # Run the test
    result = subprocess.run(
        [sys.executable, str(test_file)],
        env=env,
        cwd=project_root
    )
    
    return result.returncode == 0


def run_all_tests(category: str = None):
    """Run all tests in a category or all tests."""
    if category:
        test_dirs = [Path(f"tests/{category}")]
    else:
        test_dirs = [
            Path("tests/unit"),
            Path("tests/integration"), 
            Path("tests/api"),
            Path("tests/database"),
            Path("tests/scrapers")
        ]
    
    passed = 0
    failed = 0
    
    for test_dir in test_dirs:
        if not test_dir.exists():
            continue
            
        test_files = list(test_dir.glob("test_*.py"))
        for test_file in test_files:
            print(f"\n🧪 Running: {test_file.relative_to(Path('tests'))}")
            if run_test(str(test_file.relative_to(Path('tests')))):
                passed += 1
            else:
                failed += 1
    
    print("\n" + "=" * 40)
    print(f"📊 Test Results: {passed} passed, {failed} failed")
    
    return failed == 0


def main():
    """Main test runner interface."""
    if len(sys.argv) < 2:
        print("🧪 ARI Test Runner")
        print("=" * 20)
        print("Usage:")
        print("  python tests/test_runner.py list")
        print("  python tests/test_runner.py create <test_name> [category]")
        print("  python tests/test_runner.py run <test_path>")
        print("  python tests/test_runner.py run-all [category]")
        return
    
    command = sys.argv[1]
    
    if command == "list":
        list_tests()
        
    elif command == "create":
        if len(sys.argv) < 3:
            print("❌ Please provide a test name")
            return
        test_name = sys.argv[2]
        category = sys.argv[3] if len(sys.argv) > 3 else "unit"
        create_test_template(test_name, category)
        
    elif command == "run":
        if len(sys.argv) < 3:
            print("❌ Please provide a test path")
            return
        test_path = sys.argv[2]
        run_test(test_path)
        
    elif command == "run-all":
        category = sys.argv[2] if len(sys.argv) > 2 else None
        run_all_tests(category)
        
    else:
        print(f"❌ Unknown command: {command}")


if __name__ == "__main__":
    main() 