# Scripts Folder - Utility Scripts

Convenient scripts for setting up, verifying, and running the GDB Banking Application.

---

## 📋 Available Scripts

### 1. Setup Script

#### Windows
```bash
scripts\setup.bat
```

#### Linux/Mac
```bash
bash scripts/setup.sh
```

**What it does:**
- ✓ Checks Python installation (3.11+)
- ✓ Installs dependencies (psycopg2, pytest, etc.)
- ✓ Creates .env configuration file
- ✓ Sets up database schema

**Usage:**
```bash
# Windows
scripts\setup.bat

# Linux/Mac
bash scripts/setup.sh
```

---

### 2. Environment Verification

```bash
python scripts/verify_environment.py
```

**What it does:**
- ✓ Checks Python version (3.11+)
- ✓ Verifies all dependencies installed
- ✓ Checks .env file configuration
- ✓ Tests database connection
- ✓ Validates required source files
- ✓ Checks test files exist
- ✓ Verifies database schema
- ✓ Checks git availability

**Usage:**
```bash
python scripts/verify_environment.py
```

**Output:**
```
[✓] PASS Python Version
[✓] PASS Dependencies
[✓] PASS .env Configuration
[✓] PASS Database Connection
[✓] PASS Required Files
[✓] PASS Test Files
[✓] PASS Database Schema
[✓] PASS Git

8/8 checks passed

✓ All checks passed! Environment is ready.
```

---

### 3. Test Runner

```bash
python scripts/run_tests.py [options]
```

**Features:**
- ✓ Run all tests
- ✓ Run specific test module
- ✓ Generate coverage reports
- ✓ Filter tests by keyword
- ✓ Show slowest tests
- ✓ Various output formats

**Usage Examples:**

```bash
# Run all tests with verbose output
python scripts/run_tests.py -v

# Run quiet mode
python scripts/run_tests.py -q

# Run specific test module
python scripts/run_tests.py --module validators
python scripts/run_tests.py --module services
python scripts/run_tests.py --module repositories

# Generate coverage report
python scripts/run_tests.py --coverage
# Then open: htmlcov/index.html

# Run tests matching keyword
python scripts/run_tests.py -k withdrawal
python scripts/run_tests.py -k transfer

# Stop on first failure
python scripts/run_tests.py -x

# Show 10 slowest tests
python scripts/run_tests.py --durations 10

# Run with short traceback
python scripts/run_tests.py --tb short

# Run only last failed tests
python scripts/run_tests.py --lf
```

**Available Modules:**
- `validators` - Input validation tests
- `models` - Domain model tests
- `services` - Business logic tests
- `repositories` - Data access tests
- `exceptions` - Exception handling tests
- `gdb_comprehensive` - Integration tests
- `transfer` - Transfer functionality tests

---

### 4. Application Runner

```bash
python scripts/run_main.py [options]
```

**What it does:**
- ✓ Run the main application
- ✓ Setup database
- ✓ Verify environment
- ✓ Run tests

**Usage:**

```bash
# Run main application (default)
python scripts/run_main.py
python scripts/run_main.py --main

# Setup database
python scripts/run_main.py --setup

# Verify environment
python scripts/run_main.py --verify

# Run tests
python scripts/run_main.py --tests
```

---

## 🚀 Quick Start Workflow

### Step 1: Initial Setup (First Time)
```bash
# Windows
scripts\setup.bat

# Linux/Mac
bash scripts/setup.sh
```

### Step 2: Verify Environment
```bash
python scripts/verify_environment.py
```

### Step 3: Run Application
```bash
python scripts/run_main.py --main
```

### Step 4: Run Tests
```bash
python scripts/run_tests.py -v
```

---

## 🔍 Advanced Usage

### Generate HTML Test Report
```bash
python scripts/run_tests.py --coverage
open htmlcov/index.html          # Mac/Linux
start htmlcov/index.html         # Windows
```

### Run Tests by Category
```bash
# All tests with "validation" in name
python scripts/run_tests.py -k validation

# All withdrawal-related tests
python scripts/run_tests.py -k withdrawal

# All transfer-related tests
python scripts/run_tests.py -k transfer
```

### Performance Analysis
```bash
# Show 20 slowest tests
python scripts/run_tests.py --durations 20

# Run with timeout (30 seconds per test)
python scripts/run_tests.py --timeout 30
```

### Debugging Failed Tests
```bash
# Run with long traceback
python scripts/run_tests.py --tb long

# Stop on first failure
python scripts/run_tests.py -x

# Run only last failed tests
python scripts/run_tests.py --lf
```

---

## 📝 Environment Variables (.env)

The setup scripts create a `.env` file with:

```env
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=anil
DB_NAME=F1GDB
```

**To customize**, edit `.env` before running setup.

---

## 🛠️ Troubleshooting

### Python not found
```bash
# Check if Python 3.11+ is installed
python --version

# Or use python3
python3 --version
```

### Dependencies not installing
```bash
# Upgrade pip first
pip install --upgrade pip

# Then install dependencies
pip install psycopg2-binary python-dotenv pytest pytest-cov pytest-sugar
```

### Database connection fails
```bash
# Verify PostgreSQL is running
psql -U postgres -d postgres -c "SELECT version();"

# Check .env file has correct credentials
cat .env
```

### Tests not found
```bash
# Make sure you're in the project root
cd /path/to/GDB-Db

# Check tests exist
ls tests/
```

---

## 📊 Test Statistics

**Available test modules:**
- `test_validators.py` - 26 tests
- `test_models.py` - 30 tests
- `test_services.py` - 35 tests
- `test_repositories.py` - 25 tests
- `test_exceptions.py` - 20 tests
- `test_gdb_comprehensive.py` - 23 tests
- `test_transfer.py` - 3 tests
- **Total**: 132 tests ✓ ALL PASSING

---

## 💡 Tips

1. **First time setup?** Run `setup.bat` or `setup.sh`
2. **Check environment?** Run `verify_environment.py`
3. **Run tests frequently** during development
4. **Generate coverage** to find untested code
5. **Check slowest tests** to identify performance issues

---

## 🔗 Related Documentation

- **[START_HERE.md](../docs/START_HERE.md)** - Quick start guide
- **[DATABASE_SETUP_GUIDE.md](../docs/DATABASE_SETUP_GUIDE.md)** - Database setup
- **[QUICK_TEST_COMMANDS.md](../docs/QUICK_TEST_COMMANDS.md)** - Test commands
- **[TEST_RESULTS_SUMMARY.md](../docs/TEST_RESULTS_SUMMARY.md)** - Test results

---

## ✅ Verification Checklist

After running setup:

- [ ] ✓ Python 3.11+ installed
- [ ] ✓ All dependencies installed
- [ ] ✓ .env file created
- [ ] ✓ PostgreSQL running
- [ ] ✓ Database F1GDB created
- [ ] ✓ Schema tables created
- [ ] ✓ Application runs successfully
- [ ] ✓ All tests pass (132/132)

---

**Last Updated**: December 17, 2025  
**Status**: ✅ Ready to Use
