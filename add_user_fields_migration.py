#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Migration Script: Add New Fields to User Table
"""

from app import app, db
from sqlalchemy import text
import sys

def add_user_fields():
    """Add new fields to user table"""
    
    print("=" * 70)
    print("  MIGRATION: Add New Fields to User Table")
    print("=" * 70)
    print()
    
    with app.app_context():
        try:
            print("[1/2] Adding new columns to user table...")
            
            # SQL untuk menambah kolom baru
            sql_statements = [
                "ALTER TABLE user ADD COLUMN tempat_lahir VARCHAR(100)",
                "ALTER TABLE user ADD COLUMN tgl_lahir DATE",
                "ALTER TABLE user ADD COLUMN jenis_kelamin VARCHAR(10)",
                "ALTER TABLE user ADD COLUMN nip VARCHAR(50) UNIQUE",
                "ALTER TABLE user ADD COLUMN alamat TEXT",
                "ALTER TABLE user ADD COLUMN email VARCHAR(100)",
                "ALTER TABLE user ADD COLUMN no_handphone VARCHAR(20)",
                "ALTER TABLE user ADD COLUMN status_kepegawaian VARCHAR(50)",
                "ALTER TABLE user ADD COLUMN pendidikan VARCHAR(100)",
                "ALTER TABLE user ADD COLUMN pangkat_lama VARCHAR(100)",
                "ALTER TABLE user ADD COLUMN golongan_lama VARCHAR(50)",
                "ALTER TABLE user ADD COLUMN tmt_lama DATE",
                "ALTER TABLE user ADD COLUMN masa_kerja_gol VARCHAR(50)",
                "ALTER TABLE user ADD COLUMN gaji_pokok DECIMAL(15,2)",
                "ALTER TABLE user ADD COLUMN instansi_induk VARCHAR(200)"
            ]
            
            for i, sql in enumerate(sql_statements, 1):
                try:
                    with db.engine.connect() as conn:
                        conn.execute(text(sql))
                        conn.commit()
                    field_name = sql.split("ADD COLUMN ")[1].split(" ")[0]
                    print(f"   ✓ Added field: {field_name}")
                except Exception as e:
                    if "Duplicate column name" in str(e):
                        field_name = sql.split("ADD COLUMN ")[1].split(" ")[0]
                        print(f"   ⚠ Field already exists: {field_name}")
                    else:
                        print(f"   ✗ Error: {e}")
                        raise
            
            print()
            print("[2/2] Committing changes...")
            db.session.commit()
            print("   ✓ Changes committed successfully")
            
            print()
            print("=" * 70)
            print("  MIGRATION COMPLETED SUCCESSFULLY!")
            print("=" * 70)
            print()
            print("New fields added to user table:")
            print("  1. tempat_lahir (VARCHAR 100)")
            print("  2. tgl_lahir (DATE)")
            print("  3. jenis_kelamin (VARCHAR 10)")
            print("  4. nip (VARCHAR 50, UNIQUE)")
            print("  5. alamat (TEXT)")
            print("  6. email (VARCHAR 100)")
            print("  7. no_handphone (VARCHAR 20)")
            print("  8. status_kepegawaian (VARCHAR 50)")
            print("  9. pendidikan (VARCHAR 100)")
            print(" 10. pangkat_lama (VARCHAR 100)")
            print(" 11. golongan_lama (VARCHAR 50)")
            print(" 12. tmt_lama (DATE)")
            print(" 13. masa_kerja_gol (VARCHAR 50)")
            print(" 14. gaji_pokok (DECIMAL 15,2)")
            print(" 15. instansi_induk (VARCHAR 200)")
            print()
            print("Next steps:")
            print("  1. Restart aplikasi Flask")
            print("  2. Update app.py model User dengan field baru")
            print("  3. Update form kelola pegawai")
            print()
            
            return True
            
        except Exception as e:
            print()
            print("=" * 70)
            print("  MIGRATION FAILED!")
            print("=" * 70)
            print(f"Error: {e}")
            print()
            db.session.rollback()
            return False

if __name__ == '__main__':
    try:
        success = add_user_fields()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nMigration cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        sys.exit(1)
