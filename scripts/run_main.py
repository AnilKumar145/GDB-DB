#!/usr/bin/env python3
"""
GDB Banking Application - Runner Script

This script provides an easy way to run the application or database setup.
"""

import sys
import subprocess
import argparse

def run_main():
    """Run the main application."""
    print("\n" + "="*70)
    print("GDB Banking Application - Running Main Application")
    print("="*70 + "\n")
    
    try:
        result = subprocess.run([sys.executable, 'main.py'])
        return result.returncode
    except KeyboardInterrupt:
        print("\n\nApplication interrupted by user")
        return 0
    except Exception as e:
        print(f"Error running application: {e}")
        return 1

def setup_database():
    """Setup the database."""
    print("\n" + "="*70)
    print("GDB Banking Application - Setting Up Database")
    print("="*70 + "\n")
    
    try:
        result = subprocess.run([sys.executable, 'setup_database.py'])
        return result.returncode
    except KeyboardInterrupt:
        print("\n\nSetup interrupted by user")
        return 1
    except Exception as e:
        print(f"Error setting up database: {e}")
        return 1

def main():
    parser = argparse.ArgumentParser(
        description='GDB Banking Application - Runner',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run the main application
  python scripts/run_main.py
  python scripts/run_main.py --main
  
  # Setup database
  python scripts/run_main.py --setup
  
  # Verify environment
  python scripts/run_main.py --verify
  
  # Run tests
  python scripts/run_main.py --tests
        """
    )
    
    group = parser.add_mutually_exclusive_group()
    
    group.add_argument(
        '--main',
        action='store_true',
        default=True,
        help='Run main application (default)'
    )
    
    group.add_argument(
        '--setup',
        action='store_true',
        help='Setup database'
    )
    
    group.add_argument(
        '--verify',
        action='store_true',
        help='Verify environment'
    )
    
    group.add_argument(
        '--tests',
        action='store_true',
        help='Run tests'
    )
    
    args = parser.parse_args()
    
    if args.setup:
        return setup_database()
    elif args.verify:
        result = subprocess.run([sys.executable, 'scripts/verify_environment.py'])
        return result.returncode
    elif args.tests:
        result = subprocess.run([sys.executable, 'scripts/run_tests.py', '-v'])
        return result.returncode
    else:  # Default: run main
        return run_main()

if __name__ == '__main__':
    sys.exit(main())
