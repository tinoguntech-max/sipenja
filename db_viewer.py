#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Database Viewer - Simple tool to view database content
"""

import sqlite3
import sys
from datetime import datetime

DB_PATH = 'instance/penilaian_360.db'

def print_header(title):
    """Print formatted header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def view_users():
    """View all users"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print_header("USERS")
    cursor.execute("""
        SELECT id, nama, username, role, jabatan, unit_kerja, mfa_enabled 
        FROM user 
        ORDER BY role, nama
    """)
    
    print(f"{'ID':<5} {'Nama':<20} {'Username':<15} {'Role':<10} {'Jabatan':<15} {'Unit':<20} {'MFA':<5}")
    print("-" * 100)
    
    for row in cursor.fetchall():
        mfa = "✓" if row[6] else "✗"
        print(f"{row[0]:<5} {row[1]:<20} {row[2]:<15} {row[3]:<10} {row[4]:<15} {row[5]:<20} {mfa:<5}")
    
    conn.close()

def view_periode():
    """View all periode penilaian"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print_header("PERIODE PENILAIAN")
    cursor.execute("""
        SELECT id, nama_periode, tanggal_mulai, tanggal_selesai, status 
        FROM periode_penilaian 
        ORDER BY tanggal_mulai DESC
    """)
    
    print(f"{'ID':<5} {'Nama Periode':<30} {'Mulai':<12} {'Selesai':<12} {'Status':<10}")
    print("-" * 80)
    
    for row in cursor.fetchall():
        status_icon = "✓" if row[4] == 'aktif' else "✗"
        print(f"{row[0]:<5} {row[1]:<30} {row[2]:<12} {row[3]:<12} {status_icon} {row[4]:<10}")
    
    conn.close()

def view_penilaian_summary():
    """View penilaian summary"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print_header("SUMMARY PENILAIAN")
    cursor.execute("""
        SELECT 
            u.nama,
            u.jabatan,
            COUNT(pk.id) as jumlah,
            ROUND(AVG(pk.nilai), 2) as rata_rata
        FROM user u
        LEFT JOIN penilaian_kinerja pk ON u.id = pk.yang_dinilai_id
        WHERE u.role = 'pegawai'
        GROUP BY u.id
        ORDER BY rata_rata DESC
    """)
    
    print(f"{'Nama':<25} {'Jabatan':<20} {'Jumlah':<10} {'Rata-rata':<10}")
    print("-" * 70)
    
    for row in cursor.fetchall():
        jumlah = row[2] if row[2] else 0
        rata = row[3] if row[3] else 0.0
        print(f"{row[0]:<25} {row[1]:<20} {jumlah:<10} {rata:<10}")
    
    conn.close()

def view_kriteria():
    """View kriteria penilaian"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print_header("KRITERIA PENILAIAN")
    cursor.execute("""
        SELECT id, nama_kriteria, kategori, bobot, jabatan_terkait, aktif 
        FROM kriteria_penilaian 
        ORDER BY kategori, nama_kriteria
    """)
    
    print(f"{'ID':<5} {'Nama Kriteria':<30} {'Kategori':<15} {'Bobot':<8} {'Jabatan':<15} {'Aktif':<5}")
    print("-" * 90)
    
    for row in cursor.fetchall():
        aktif = "✓" if row[5] else "✗"
        jabatan = row[4] if row[4] else "Semua"
        print(f"{row[0]:<5} {row[1]:<30} {row[2]:<15} {row[3]:<8} {jabatan:<15} {aktif:<5}")
    
    conn.close()

def view_statistics():
    """View database statistics"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print_header("DATABASE STATISTICS")
    
    tables = [
        ('user', 'Users'),
        ('periode_penilaian', 'Periode Penilaian'),
        ('penilaian_kinerja', 'Penilaian Kinerja'),
        ('kriteria_penilaian', 'Kriteria Penilaian'),
        ('jabatan', 'Jabatan'),
        ('unit_kerja', 'Unit Kerja'),
        ('app_config', 'App Config')
    ]
    
    print(f"{'Table':<30} {'Count':<10}")
    print("-" * 45)
    
    for table, label in tables:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"{label:<30} {count:<10}")
        except:
            print(f"{label:<30} {'N/A':<10}")
    
    conn.close()

def view_recent_penilaian():
    """View recent penilaian"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print_header("PENILAIAN TERBARU (10 Terakhir)")
    cursor.execute("""
        SELECT 
            pk.id,
            u1.nama as penilai,
            u2.nama as dinilai,
            pk.jenis_penilai,
            kp.nama_kriteria,
            pk.nilai,
            pk.tanggal_penilaian
        FROM penilaian_kinerja pk
        JOIN user u1 ON pk.penilai_id = u1.id
        JOIN user u2 ON pk.yang_dinilai_id = u2.id
        JOIN kriteria_penilaian kp ON pk.kriteria_id = kp.id
        ORDER BY pk.tanggal_penilaian DESC
        LIMIT 10
    """)
    
    print(f"{'ID':<5} {'Penilai':<15} {'Dinilai':<15} {'Jenis':<12} {'Kriteria':<20} {'Nilai':<6} {'Tanggal':<12}")
    print("-" * 100)
    
    for row in cursor.fetchall():
        print(f"{row[0]:<5} {row[1]:<15} {row[2]:<15} {row[3]:<12} {row[4]:<20} {row[5]:<6} {row[6]:<12}")
    
    conn.close()

def main_menu():
    """Display main menu"""
    while True:
        print("\n" + "=" * 70)
        print("  DATABASE VIEWER - Penilaian Kinerja 360°")
        print("=" * 70)
        print("\n1. View Users")
        print("2. View Periode Penilaian")
        print("3. View Penilaian Summary")
        print("4. View Kriteria Penilaian")
        print("5. View Recent Penilaian")
        print("6. View Statistics")
        print("7. View All")
        print("0. Exit")
        print()
        
        choice = input("Pilih menu (0-7): ").strip()
        
        try:
            if choice == '1':
                view_users()
            elif choice == '2':
                view_periode()
            elif choice == '3':
                view_penilaian_summary()
            elif choice == '4':
                view_kriteria()
            elif choice == '5':
                view_recent_penilaian()
            elif choice == '6':
                view_statistics()
            elif choice == '7':
                view_statistics()
                view_users()
                view_periode()
                view_kriteria()
                view_penilaian_summary()
                view_recent_penilaian()
            elif choice == '0':
                print("\nTerima kasih!")
                break
            else:
                print("\n❌ Pilihan tidak valid!")
        except sqlite3.Error as e:
            print(f"\n❌ Database error: {e}")
        except Exception as e:
            print(f"\n❌ Error: {e}")
        
        input("\nTekan Enter untuk melanjutkan...")

if __name__ == '__main__':
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\nProgram dihentikan.")
        sys.exit(0)
