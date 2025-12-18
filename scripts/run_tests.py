#!/usr/bin/env python3
"""
GDB Banking Application - Test Runner Script

This script provides an easy way to run tests with various options.
"""

import sys
import subprocess
import argparse
from pathlib import Path

def run_tests(args):
    """Run pytest with specified arguments."""
    cmd = ['pytest', 'tests/']
    
    if args.verbose:
        cmd.append('-v')
    elif args.quiet:
        cmd.append('-q')
    
    if args.coverage:
        cmd.extend(['--cov=.', '--cov-report=html', '--cov-report=term'])
    
    if args.markers:
        cmd.extend(['-m', args.markers])
    
    if args.keyword:
        cmd.extend(['-k', args.keyword])
    
    if args.fail_fast:
        cmd.append('-x')
    
    if args.last_failed:
        cmd.append('--lf')
    
    if args.module:
        cmd.append(f'tests/test_{args.module}.py')
    
    if args.durations:
        cmd.append(f'--durations={args.durations}')
    
    if args.tb:
        cmd.append(f'--tb={args.tb}')
    
    if args.timeout:
        cmd.append(f'--timeout={args.timeout}')
    
    print(f"\n{'='*70}")
    print("GDB Banking Application - Test Runner")
    print(f"{'='*70}\n")
    print(f"Running: {' '.join(cmd)}\n")
    
    try:
        result = subprocess.run(cmd)
        return result.returncode
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        return 1
    except Exception as e:
        print(f"Error running tests: {e}")
        return 1

def main():
    parser = argparse.ArgumentParser(
        description='GDB Banking Application - Test Runner',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run all tests with verbose output
  python scripts/run_tests.py -v
  
  # Run validators tests only
  python scripts/run_tests.py -m validators
  
  # Run tests and generate coverage report
  python scripts/run_tests.py --coverage
  
  # Run specific test module
  python scripts/run_tests.py --module validators
  
  # Run tests with keyword matching
  python scripts/run_tests.py -k "withdrawal"
  
  # Run with coverage and HTML report
  python scripts/run_tests.py --coverage
  (then open htmlcov/index.html)
        """
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output'
    )
    
    parser.add_argument(
        '-q', '--quiet',
        action='store_true',
        help='Quiet output'
    )
    
    parser.add_argument(
        '--coverage',
        action='store_true',
        help='Generate coverage report (creates htmlcov/index.html)'
    )
    
    parser.add_argument(
        '-m', '--markers',
        help='Run tests with specific marker (e.g., unit, integration)'
    )
    
    parser.add_argument(
        '-k', '--keyword',
        help='Run tests matching keyword (e.g., withdrawal, transfer)'
    )
    
    parser.add_argument(
        '-x', '--fail-fast',
        action='store_true',
        help='Stop on first failure'
    )
    
    parser.add_argument(
        '--lf', '--last-failed',
        action='store_true',
        dest='last_failed',
        help='Run only last failed tests'
    )
    
    parser.add_argument(
        '--module',
        choices=['validators', 'models', 'services', 'repositories', 'exceptions', 'gdb_comprehensive', 'transfer'],
        help='Run specific test module'
    )
    
    parser.add_argument(
        '--durations',
        type=int,
        metavar='N',
        help='Show N slowest tests'
    )
    
    parser.add_argument(
        '--tb',
        choices=['short', 'long', 'no', 'line'],
        default='short',
        help='Traceback style (default: short)'
    )
    
    parser.add_argument(
        '--timeout',
        type=int,
        help='Timeout per test in seconds'
    )
    
    args = parser.parse_args()
    
    # Check if tests directory exists
    if not Path('tests').exists():
        print("Error: tests/ directory not found")
        print("Make sure you're running this from the project root directory")
        return 1
    
    return run_tests(args)

if __name__ == '__main__':
    sys.exit(main())
