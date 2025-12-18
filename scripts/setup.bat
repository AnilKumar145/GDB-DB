@echo off
REM ============================================================================
REM GDB Banking Application - Setup Script for Windows
REM ============================================================================
REM This script sets up the development environment and database

setlocal enabledelayedexpansion

echo.
echo ============================================================================
echo GDB Banking Application - Setup Script (Windows)
echo ============================================================================
echo.

REM Check Python installation
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11+ from https://www.python.org/
    pause
    exit /b 1
)
python --version
echo [✓] Python found

REM Check pip
echo.
echo [2/5] Checking pip...
pip --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: pip is not installed
    pause
    exit /b 1
)
pip --version
echo [✓] pip found

REM Install dependencies
echo.
echo [3/5] Installing Python dependencies...
pip install -q psycopg2-binary python-dotenv pytest pytest-cov pytest-sugar
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo [✓] Dependencies installed

REM Create .env file if it doesn't exist
echo.
echo [4/5] Checking environment configuration...
if not exist .env (
    echo Creating .env file...
    (
        echo DB_HOST=localhost
        echo DB_PORT=5432
        echo DB_USER=postgres
        echo DB_PASSWORD=anil
        echo DB_NAME=F1GDB
    ) > .env
    echo [✓] .env file created
) else (
    echo [✓] .env file already exists
)

REM Setup database
echo.
echo [5/5] Setting up database...
python setup_database.py
if errorlevel 1 (
    echo ERROR: Database setup failed
    echo Make sure PostgreSQL is running on localhost:5432
    pause
    exit /b 1
)

echo.
echo ============================================================================
echo ✓ Setup Complete!
echo ============================================================================
echo.
echo Next steps:
echo   1. Run: python main.py          (Store data in database)
echo   2. Run: pytest tests/ -v        (Run all tests)
echo   3. View data in database:
echo      psql -U postgres -d F1GDB
echo.
echo For more information, see docs/START_HERE.md
echo.
pause
