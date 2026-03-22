"""
Script untuk mengecek database apa yang sedang digunakan aplikasi
"""
import os
import sys

# Tambahkan path aplikasi
sys.path.insert(0, os.path.dirname(__file__))

from app import app

print("=" * 60)
print("DATABASE CONFIGURATION CHECK")
print("=" * 60)
print()

db_uri = app.config['SQLALCHEMY_DATABASE_URI']
print(f"Database URI: {db_uri}")
print()

if 'mysql' in db_uri.lower():
    print("✓ Aplikasi dikonfigurasi menggunakan: MYSQL")
    print()
    # Parse MySQL connection details
    import re
    match = re.search(r'mysql\+pymysql://([^:]+):([^@]+)@([^:]+):(\d+)/(.+)', db_uri)
    if match:
        user, password, host, port, database = match.groups()
        print(f"  Host: {host}")
        print(f"  Port: {port}")
        print(f"  User: {user}")
        print(f"  Database: {database}")
elif 'sqlite' in db_uri.lower():
    print("✓ Aplikasi dikonfigurasi menggunakan: SQLITE")
    print()
    db_path = db_uri.replace('sqlite:///', '')
    print(f"  Database file: {db_path}")
    
    # Check if file exists
    if os.path.exists(db_path):
        size = os.path.getsize(db_path)
        print(f"  File size: {size:,} bytes")
    else:
        print(f"  Status: File tidak ditemukan")
else:
    print(f"✓ Database type: UNKNOWN")

print()
print("=" * 60)
