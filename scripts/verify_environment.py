#!/usr/bin/env python3
"""
GDB Banking Application - Environment Verification Script

This script verifies that the environment is properly configured
and all dependencies are installed.
"""

import sys
import subprocess
import os
from pathlib import Path

def check_python_version():
    """Check Python version."""
    print("[1/8] Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 11):
        print(f"  ✗ Python 3.11+ required, found {version.major}.{version.minor}")
        return False
    print(f"  ✓ Python {version.major}.{version.minor}.{version.micro} found")
    return True

def check_package(package_name, import_name=None):
    """Check if a package is installed."""
    if import_name is None:
        import_name = package_name
    
    try:
        __import__(import_name)
        return True
    except ImportError:
        return False

def check_dependencies():
    """Check required Python dependencies."""
    print("[2/8] Checking dependencies...")
    dependencies = {
        'psycopg2': 'psycopg2',
        'python-dotenv': 'dotenv',
        'pytest': 'pytest',
    }
    
    missing = []
    for package, import_name in dependencies.items():
        if check_package(package, import_name):
            print(f"  ✓ {package}")
        else:
            print(f"  ✗ {package} (MISSING)")
            missing.append(package)
    
    if missing:
        print(f"\n  Install missing packages: pip install {' '.join(missing)}")
        return False
    return True

def check_env_file():
    """Check if .env file exists."""
    print("[3/8] Checking .env file...")
    if os.path.exists('.env'):
        print("  ✓ .env file found")
        return True
    else:
        print("  ✗ .env file not found")
        print("  Create .env with: DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME")
        return False

def check_database_connection():
    """Check database connection."""
    print("[4/8] Checking database connection...")
    try:
        import psycopg2
        from dotenv import load_dotenv
        
        load_dotenv()
        
        conn = psycopg2.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=os.getenv('DB_PORT', '5432'),
            user=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', 'anil'),
            database=os.getenv('DB_NAME', 'F1GDB')
        )
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        cursor.close()
        conn.close()
        
        print(f"  ✓ Connected to PostgreSQL")
        return True
    except Exception as e:
        print(f"  ✗ Database connection failed: {e}")
        print("  Make sure PostgreSQL is running on localhost:5432")
        return False

def check_required_files():
    """Check if required source files exist."""
    print("[5/8] Checking required files...")
    files = [
        'main.py',
        'setup_database.py',
        'domain/models.py',
        'service/user_manager.py',
        'repository/interfaces.py',
        'exceptions/__init__.py',
    ]
    
    missing = []
    for f in files:
        if os.path.exists(f):
            print(f"  ✓ {f}")
        else:
            print(f"  ✗ {f} (MISSING)")
            missing.append(f)
    
    return len(missing) == 0

def check_test_files():
    """Check if test files exist."""
    print("[6/8] Checking test files...")
    test_dir = Path('tests')
    
    if not test_dir.exists():
        print("  ✗ tests/ directory not found")
        return False
    
    test_files = list(test_dir.glob('test_*.py'))
    if test_files:
        print(f"  ✓ Found {len(test_files)} test files")
        for f in test_files[:5]:
            print(f"    - {f.name}")
        if len(test_files) > 5:
            print(f"    ... and {len(test_files) - 5} more")
        return True
    else:
        print("  ✗ No test files found")
        return False

def check_database_schema():
    """Check if database schema is set up."""
    print("[7/8] Checking database schema...")
    try:
        import psycopg2
        from dotenv import load_dotenv
        
        load_dotenv()
        
        conn = psycopg2.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=os.getenv('DB_PORT', '5432'),
            user=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', 'anil'),
            database=os.getenv('DB_NAME', 'F1GDB')
        )
        cursor = conn.cursor()
        
        # Check for required tables
        cursor.execute("""
            SELECT table_name FROM information_schema.tables 
            WHERE table_schema = 'public'
        """)
        tables = [row[0] for row in cursor.fetchall()]
        
        required_tables = ['users', 'accounts', 'transactions']
        found = [t for t in required_tables if t in tables]
        
        if len(found) == len(required_tables):
            print(f"  ✓ Database schema found ({len(found)} tables)")
            return True
        else:
            print(f"  ✗ Missing tables: {set(required_tables) - set(found)}")
            print("  Run: python setup_database.py")
            return False
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"  ✗ Schema check failed: {e}")
        return False

def check_git():
    """Check if git is available (optional)."""
    print("[8/8] Checking git (optional)...")
    try:
        subprocess.run(['git', '--version'], capture_output=True, check=True)
        print("  ✓ Git found")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("  ⊘ Git not found (optional)")
        return True  # Not critical

def main():
    """Run all checks."""
    print("\n" + "="*70)
    print("GDB Banking Application - Environment Verification")
    print("="*70 + "\n")
    
    checks = [
        ("Python Version", check_python_version()),
        ("Dependencies", check_dependencies()),
        (".env Configuration", check_env_file()),
        ("Database Connection", check_database_connection()),
        ("Required Files", check_required_files()),
        ("Test Files", check_test_files()),
        ("Database Schema", check_database_schema()),
        ("Git", check_git()),
    ]
    
    print("\n" + "="*70)
    print("VERIFICATION SUMMARY")
    print("="*70 + "\n")
    
    passed = sum(1 for _, result in checks if result)
    total = len(checks)
    
    for check_name, result in checks:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status:8} {check_name}")
    
    print(f"\n{passed}/{total} checks passed\n")
    
    if passed == total:
        print("✓ All checks passed! Environment is ready.")
        print("\nNext steps:")
        print("  1. python main.py              (Run application)")
        print("  2. pytest tests/ -v            (Run tests)")
        print("\nFor more info, see docs/START_HERE.md\n")
        return 0
    else:
        print("✗ Some checks failed. Please fix the issues above.\n")
        return 1

if __name__ == '__main__':
    sys.exit(main())
