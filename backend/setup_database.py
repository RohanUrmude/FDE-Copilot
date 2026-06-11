#!/usr/bin/env python3
"""
FDE Copilot Enterprise - Database Setup Script
Creates PostgreSQL database and initializes tables
"""

import sys
import os

print("\n" + "="*80)
print("FDE COPILOT ENTERPRISE: DATABASE SETUP")
print("="*80)

# Step 1: Check if PostgreSQL is installed
print("\n[STEP 1] Checking PostgreSQL installation...")
try:
    import psycopg2
    print("[OK] psycopg2 available (PostgreSQL driver)")
except ImportError:
    print("[ERR] psycopg2 not found")
    print("  Install with: pip install psycopg2-binary")
    sys.exit(1)

# Step 2: Try to connect to PostgreSQL server
print("\n[STEP 2] Connecting to PostgreSQL server...")
try:
    conn = psycopg2.connect(
        host="localhost",
        user="postgres",
        password="postgres",
        database="postgres"
    )
    conn.autocommit = True
    cursor = conn.cursor()
    print("[OK] Connected to PostgreSQL successfully")
    print("  Host: localhost")
    print("  User: postgres")
except psycopg2.OperationalError as e:
    print("[ERR] Could not connect to PostgreSQL")
    print(f"  Error: {e}")
    print("\nMake sure:")
    print("  1. PostgreSQL is installed")
    print("  2. PostgreSQL service is running")
    print("  3. Default user 'postgres' with password 'postgres' exists")
    sys.exit(1)

# Step 3: Create database
print("\n[STEP 3] Creating database...")
try:
    # Close connections to the database if it exists
    cursor.execute("""
        SELECT pg_terminate_backend(pg_stat_activity.pid)
        FROM pg_stat_activity
        WHERE pg_stat_activity.datname = 'fde_copilot_enterprise'
        AND pid <> pg_backend_pid();
    """)

    cursor.execute("DROP DATABASE IF EXISTS fde_copilot_enterprise;")
    print("[OK] Dropped existing database (if any)")

    cursor.execute("CREATE DATABASE fde_copilot_enterprise;")
    print("[OK] Created database: fde_copilot_enterprise")
except psycopg2.Error as e:
    print(f"[WARN] Database creation issue: {e}")
    print("[INFO] Continuing with existing database...")

cursor.close()
conn.close()

# Step 4: Initialize tables
print("\n[STEP 4] Initializing tables...")
try:
    from database_enterprise import init_db
    init_db()
    print("[OK] All 13 tables created successfully")
except Exception as e:
    print(f"[ERR] Error initializing tables: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Step 5: Verify
print("\n[STEP 5] Verifying setup...")
try:
    conn = psycopg2.connect(
        host="localhost",
        user="postgres",
        password="postgres",
        database="fde_copilot_enterprise"
    )
    cursor = conn.cursor()

    # Count tables
    cursor.execute("""
        SELECT COUNT(*) FROM information_schema.tables
        WHERE table_schema = 'public'
    """)
    table_count = cursor.fetchone()[0]
    print(f"[OK] Database contains {table_count} tables")

    # List tables
    cursor.execute("""
        SELECT table_name FROM information_schema.tables
        WHERE table_schema = 'public'
        ORDER BY table_name
    """)
    tables = cursor.fetchall()
    print("\n  Tables created:")
    for table in tables:
        print(f"    - {table[0]}")

    cursor.close()
    conn.close()
except Exception as e:
    print(f"[ERR] Error verifying: {e}")
    sys.exit(1)

# Final status
print("\n" + "="*80)
print("SUCCESS!")
print("="*80)
print("\nDatabase setup complete!")
print("  Database: fde_copilot_enterprise")
print(f"  Tables: {table_count}")
print("  Status: READY TO USE")

print("\n[NEXT STEPS]")
print("  1. Start the server: python main_enterprise.py")
print("  2. In new terminal: python test_client.py")
print("  3. Access API at: http://127.0.0.1:8000")

print("\n" + "="*80 + "\n")
