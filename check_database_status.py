"""
Script untuk cek status database MySQL dan SQLite
"""

import sys

def check_mysql():
    """Check MySQL connection"""
    print("=" * 60)
    print("CHECKING MYSQL DATABASE")
    print("=" * 60)
    
    try:
        import pymysql
        print("✓ pymysql driver installed")
        
        # Try to connect
        try:
            conn = pymysql.connect(
                host='localhost',
                port=3306,
                user='root',
                password='root',  # Password MySQL (ditemukan via test_mysql_password.py)
                charset='utf8mb4'
            )
            print("✓ MySQL connection successful")
            
            # Get MySQL version
            cursor = conn.cursor()
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()[0]
            print(f"✓ MySQL version: {version}")
            
            # List databases
            cursor.execute("SHOW DATABASES")
            databases = [db[0] for db in cursor.fetchall()]
            print(f"✓ Total databases: {len(databases)}")
            
            # Check if penilaian_360 exists
            if 'penilaian_360' in databases:
                print("✓ Database 'penilaian_360' EXISTS")
                
                # Check tables
                cursor.execute("USE penilaian_360")
                cursor.execute("SHOW TABLES")
                tables = [table[0] for table in cursor.fetchall()]
                if tables:
                    print(f"✓ Tables in penilaian_360: {len(tables)}")
                    for table in tables:
                        cursor.execute(f"SELECT COUNT(*) FROM {table}")
                        count = cursor.fetchone()[0]
                        print(f"  - {table}: {count} rows")
                else:
                    print("⚠ Database exists but no tables found")
            else:
                print("⚠ Database 'penilaian_360' NOT FOUND")
                print("  Run: CREATE DATABASE penilaian_360;")
            
            conn.close()
            return True
            
        except pymysql.err.OperationalError as e:
            print(f"✗ MySQL connection failed: {e}")
            print("\nPossible issues:")
            print("1. MySQL server not running")
            print("2. Wrong username/password")
            print("3. Port 3306 blocked")
            return False
            
    except ImportError:
        print("✗ pymysql not installed")
        print("  Run: pip install pymysql")
        return False

def check_sqlite():
    """Check SQLite database"""
    print("\n" + "=" * 60)
    print("CHECKING SQLITE DATABASE")
    print("=" * 60)
    
    import sqlite3
    import os
    
    db_path = 'instance/penilaian_360.db'
    
    if not os.path.exists(db_path):
        print(f"✗ SQLite database not found: {db_path}")
        return False
    
    print(f"✓ SQLite database found: {db_path}")
    
    # Get file size
    size_bytes = os.path.getsize(db_path)
    size_mb = size_bytes / (1024 * 1024)
    print(f"✓ Database size: {size_mb:.2f} MB")
    
    # Connect and check tables
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [table[0] for table in cursor.fetchall()]
        print(f"✓ Total tables: {len(tables)}")
        
        # Count rows in each table
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"  - {table}: {count} rows")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ Error reading SQLite: {e}")
        return False

def main():
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 15 + "DATABASE STATUS CHECK" + " " * 22 + "║")
    print("╚" + "=" * 58 + "╝")
    print()
    
    mysql_ok = check_mysql()
    sqlite_ok = check_sqlite()
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"MySQL:  {'✓ Ready' if mysql_ok else '✗ Not Ready'}")
    print(f"SQLite: {'✓ Ready' if sqlite_ok else '✗ Not Ready'}")
    print("=" * 60)
    
    if mysql_ok and sqlite_ok:
        print("\n✓ Both databases are ready!")
        print("\nYou can migrate from SQLite to MySQL:")
        print("  python migrate_sqlite_to_mysql.py")
    elif mysql_ok and not sqlite_ok:
        print("\n⚠ MySQL ready but SQLite not found")
        print("  You can start fresh with MySQL")
    elif not mysql_ok and sqlite_ok:
        print("\n⚠ SQLite ready but MySQL not ready")
        print("  Continue using SQLite or setup MySQL")
    else:
        print("\n✗ Both databases have issues")
        print("  Check the errors above")
    
    print()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
