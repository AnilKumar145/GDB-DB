#!/bin/bash

# ============================================================================
# GDB Banking Application - Setup Script for Linux/Mac
# ============================================================================
# This script sets up the development environment and database

set -e

echo ""
echo "============================================================================"
echo "GDB Banking Application - Setup Script (Linux/Mac)"
echo "============================================================================"
echo ""

# Check Python installation
echo "[1/5] Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 is not installed"
    echo "Please install Python 3.11+ from https://www.python.org/"
    exit 1
fi
python3 --version
echo "[✓] Python found"

# Check pip
echo ""
echo "[2/5] Checking pip..."
if ! command -v pip3 &> /dev/null; then
    echo "ERROR: pip3 is not installed"
    exit 1
fi
pip3 --version
echo "[✓] pip found"

# Install dependencies
echo ""
echo "[3/5] Installing Python dependencies..."
pip3 install -q psycopg2-binary python-dotenv pytest pytest-cov pytest-sugar
echo "[✓] Dependencies installed"

# Create .env file if it doesn't exist
echo ""
echo "[4/5] Checking environment configuration..."
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cat > .env << EOF
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=anil
DB_NAME=F1GDB
EOF
    echo "[✓] .env file created"
else
    echo "[✓] .env file already exists"
fi

# Setup database
echo ""
echo "[5/5] Setting up database..."
python3 setup_database.py
if [ $? -ne 0 ]; then
    echo "ERROR: Database setup failed"
    echo "Make sure PostgreSQL is running on localhost:5432"
    exit 1
fi

echo ""
echo "============================================================================"
echo "✓ Setup Complete!"
echo "============================================================================"
echo ""
echo "Next steps:"
echo "  1. Run: python3 main.py         (Store data in database)"
echo "  2. Run: pytest tests/ -v        (Run all tests)"
echo "  3. View data in database:"
echo "     psql -U postgres -d F1GDB"
echo ""
echo "For more information, see docs/START_HERE.md"
echo ""
