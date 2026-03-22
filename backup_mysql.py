"""
Script untuk backup MySQL database ke file SQL
"""

import pymysql
import os
from datetime import datetime

# Konfigurasi MySQL
MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_USER = 'root'
MYSQL_PASSWORD = 'root'
MYSQL_DATABASE = 'penilaian_360'

# Folder backup
BACKUP_FOLDER = 'backups'

def backup_mysql():
    """Backup MySQL database"""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 20 + "MYSQL DATABASE BACKUP" + " " * 27 + "║")
    print("╚" + "=" * 68 + "╝")
    print()
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Create backup folder if not exists
    if not os.path.exists(BACKUP_FOLDER):
        os.makedirs(BACKUP_FOLDER)
        print(f"✓ Created backup folder: {BACKUP_FOLDER}")
    
    # Generate backup filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = os.path.join(BACKUP_FOLDER, f'mysql_backup_{timestamp}.sql')
    
    print(f"Backup file: {backup_file}")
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
        
        # Get all tables
        cursor.execute("SHOW TABLES")
        tables = [table[0] for table in cursor.fetchall()]
        print(f"✓ Found {len(tables)} tables")
        print()
        
        # Open backup file
        with open(backup_file, 'w', encoding='utf-8') as f:
            # Write header
            f.write(f"-- MySQL Backup\n")
            f.write(f"-- Database: {MYSQL_DATABASE}\n")
            f.write(f"-- Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"-- Host: {MYSQL_HOST}:{MYSQL_PORT}\n")
            f.write(f"\n")
            f.write(f"SET FOREIGN_KEY_CHECKS=0;\n")
            f.write(f"SET SQL_MODE='NO_AUTO_VALUE_ON_ZERO';\n")
            f.write(f"\n")
            
            # Backup each table
            for table in tables:
                print(f"Backing up table: {table}...", end=' ')
                
                # Get CREATE TABLE statement
                cursor.execute(f"SHOW CREATE TABLE `{table}`")
                create_table = cursor.fetchone()[1]
                
                f.write(f"\n-- Table: {table}\n")
                f.write(f"DROP TABLE IF EXISTS `{table}`;\n")
                f.write(f"{create_table};\n\n")
                
                # Get table data
                cursor.execute(f"SELECT * FROM `{table}`")
                rows = cursor.fetchall()
                
                if rows:
                    # Get column names
                    cursor.execute(f"DESCRIBE `{table}`")
                    columns = [col[0] for col in cursor.fetchall()]
                    column_names = ', '.join([f"`{col}`" for col in columns])
                    
                    f.write(f"INSERT INTO `{table}` ({column_names}) VALUES\n")
                    
                    for i, row in enumerate(rows):
                        # Escape values
                        values = []
                        for val in row:
                            if val is None:
                                values.append('NULL')
                            elif isinstance(val, (int, float)):
                                values.append(str(val))
                            elif isinstance(val, bool):
                                values.append('1' if val else '0')
                            else:
                                # Escape string
                                val_str = str(val).replace('\\', '\\\\').replace("'", "\\'")
                                values.append(f"'{val_str}'")
                        
                        values_str = ', '.join(values)
                        
                        if i < len(rows) - 1:
                            f.write(f"({values_str}),\n")
                        else:
                            f.write(f"({values_str});\n")
                    
                    f.write(f"\n")
                    print(f"✓ {len(rows)} rows")
                else:
                    print("✓ No data")
            
            f.write(f"\nSET FOREIGN_KEY_CHECKS=1;\n")
        
        conn.close()
        
        # Get file size
        file_size = os.path.getsize(backup_file)
        file_size_kb = file_size / 1024
        
        print()
        print("=" * 70)
        print("BACKUP COMPLETED SUCCESSFULLY!")
        print("=" * 70)
        print()
        print(f"Backup file: {backup_file}")
        print(f"File size: {file_size_kb:.2f} KB")
        print()
        print("To restore this backup:")
        print(f"  python restore_mysql.py {os.path.basename(backup_file)}")
        print()
        
        return backup_file
        
    except Exception as e:
        print(f"\n✗ Backup failed: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == '__main__':
    try:
        backup_mysql()
    except KeyboardInterrupt:
        print("\n\n⚠️ Backup cancelled by user")
    except Exception as e:
        print(f"\n\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
