#!/usr/bin/env python3
"""
Test runner script for NoteIt application
"""
import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n{'='*50}")
    print(f"Running: {description}")
    print(f"Command: {command}")
    print(f"{'='*50}")
    
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    
    if result.stdout:
        print("STDOUT:")
        print(result.stdout)
    
    if result.stderr:
        print("STDERR:")
        print(result.stderr)
    
    if result.returncode != 0:
        print(f"❌ {description} failed with return code {result.returncode}")
        return False
    else:
        print(f"✅ {description} completed successfully")
        return True

def main():
    """Main test runner"""
    print("🧪 NoteIt Test Suite Runner")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists('app.py'):
        print("❌ Error: app.py not found. Please run this script from the project root.")
        sys.exit(1)
    
    # Run different types of tests
    test_commands = [
        ("pytest tests/unit/ -v", "Unit Tests"),
        ("pytest tests/integration/ -v", "Integration Tests"),
        ("pytest tests/ -v --cov=app --cov-report=term-missing", "All Tests with Coverage"),
        ("pytest tests/ -v --cov=app --cov-report=html:htmlcov", "Generate HTML Coverage Report")
    ]
    
    success_count = 0
    total_tests = len(test_commands)
    
    for command, description in test_commands:
        if run_command(command, description):
            success_count += 1
    
    print(f"\n{'='*50}")
    print(f"Test Summary: {success_count}/{total_tests} test suites passed")
    
    if success_count == total_tests:
        print("🎉 All tests passed!")
        sys.exit(0)
    else:
        print("❌ Some tests failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()


