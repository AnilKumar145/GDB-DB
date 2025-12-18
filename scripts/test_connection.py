#!/usr/bin/env python
"""Test PostgreSQL connection with different passwords"""

import psycopg2
from config import Config

print(f"Testing connection to PostgreSQL...")
print(f"Host: {Config.DB_HOST}")
print(f"Port: {Config.DB_PORT}")
print(f"User: {Config.DB_USER}")
print(f"Password: {Config.DB_PASSWORD}")
print(f"Database: {Config.DB_NAME}")
print()

try:
    conn = psycopg2.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        database='postgres',
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        connect_timeout=5
    )
    cursor = conn.cursor()
    cursor.execute("SELECT version();")
    version = cursor.fetchone()
    print("✅ CONNECTION SUCCESSFUL!")
    print(f"PostgreSQL: {version[0]}")
    cursor.close()
    conn.close()
    
except psycopg2.OperationalError as e:
    print(f"❌ CONNECTION FAILED: {e}")
    print()
    print("SOLUTION OPTIONS:")
    print("1. Check your PostgreSQL password during installation")
    print("2. Reset PostgreSQL password:")
    print("   - Windows: Services → PostgreSQL → Stop")
    print("   - Reinstall PostgreSQL with password 'anil'")
    print("3. Update .env with correct password")
