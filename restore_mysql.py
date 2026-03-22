"""
Script untuk restore MySQL database dari file SQL backup
"""

import pymysql
import os
import sys
from datetime import datetime

# Konfigurasi MySQL
MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_USER = 'root'
MYSQL_PASSWORD = 'root'
MYSQL_DATABASE = 'penilaian_360'

# Folder backup
BACKUP_FOLDER = 'backups'

def restore_mysql(backup_file):
    """Restore MySQL database from backup file"""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 19 + "MYSQL DATABASE RESTORE" + " " * 26 + "║")
    print("╚" + "=" * 68 + "╝")
    print()
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Check if backup file exists
    if not os.path.exists(backup_file):
        # Try in backups folder
        backup_file = os.path.join(BACKUP_FOLDER, backup_file)
        if not os.path.exists(backup_file):
            print(f"✗ Backup file not found: {backup_file}")
            return False
    
    print(f"Backup file: {backup_file}")
    file_size = os.path.getsize(backup_file) / 1024
    print(f"File size: {file_size:.2f} KB")
    print()
    
    # Confirm restore
    print("⚠️  WARNING: This will replace all data in the database!")
    print()
    response = input("Are you sure you want to restore? (yes/no): ")
    if response.lower() != 'yes':
        print("\n✗ Restore cancelled")
        return False
    
    print()
    
    try:
        # Connect to MySQL
        print("Connecting to MySQL...")
        conn = pymysql.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE,
            charset='utf8mb4'
        )
        print("✓ Connected to MySQL")
        print()
        
        cursor = conn.cursor()
        
        # Read backup file
        print("Reading backup file...")
        with open(backup_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        print("✓ Backup file loaded")
        print()
        
        # Split SQL statements
        statements = []
        current_statement = []
        
        for line in sql_content.split('\n'):
            # Skip comments and empty lines
            line = line.strip()
            if not line or line.startswith('--'):
                continue
            
            current_statement.append(line)
            
            # Check if statement is complete
            if line.endswith(';'):
                statement = ' '.join(current_statement)
                statements.append(statement)
                current_statement = []
        
        print(f"✓ Found {len(statements)} SQL statements")
        print()
        
        # Execute statements
        print("Restoring database...")
        executed = 0
        errors = 0
        
        for statement in statements:
            try:
                cursor.execute(statement)
                executed += 1
            except Exception as e:
                errors += 1
                if errors <= 3:  # Only show first 3 errors
                    print(f"  ⚠ Error: {str(e)[:100]}")
        
        conn.commit()
        conn.close()
        
        print()
        print("=" * 70)
        print("RESTORE COMPLETED!")
        print("=" * 70)
        print()
        print(f"✓ Executed: {executed} statements")
        if errors > 0:
            print(f"⚠ Errors: {errors} statements")
        print()
        print("Verify the restore:")
        print("  python check_database_status.py")
        print()
        
        return True
        
    except Exception as e:
        print(f"\n✗ Restore failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def list_backups():
    """List available backup files"""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 22 + "AVAILABLE BACKUPS" + " " * 29 + "║")
    print("╚" + "=" * 68 + "╝")
    print()
    
    if not os.path.exists(BACKUP_FOLDER):
        print("✗ No backup folder found")
        return
    
    # Get all SQL files
    backups = [f for f in os.listdir(BACKUP_FOLDER) if f.endswith('.sql')]
    
    if not backups:
        print("✗ No backup files found")
        return
    
    print(f"Found {len(backups)} backup file(s):\n")
    
    for i, backup in enumerate(sorted(backups, reverse=True), 1):
        filepath = os.path.join(BACKUP_FOLDER, backup)
        size = os.path.getsize(filepath) / 1024
        mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
        print(f"{i}. {backup}")
        print(f"   Size: {size:.2f} KB")
        print(f"   Date: {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
        print()

if __name__ == '__main__':
    try:
        if len(sys.argv) < 2:
            # No argument, list backups
            list_backups()
            print("Usage:")
            print("  python restore_mysql.py <backup_file>")
            print()
            print("Example:")
            print("  python restore_mysql.py mysql_backup_20260305_211511.sql")
            print()
        else:
            # Restore from specified file
            backup_file = sys.argv[1]
            restore_mysql(backup_file)
            
    except KeyboardInterrupt:
        print("\n\n⚠️ Restore cancelled by user")
    except Exception as e:
        print(f"\n\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
