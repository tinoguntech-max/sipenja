#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Check Penilaian Data - Cek apakah ada data penilaian di database
"""

from app import app, db, User, PeriodePenilaian, PenilaianKinerja, KriteriaPenilaian

def check_data():
    with app.app_context():
        print("=" * 70)
        print("  CEK DATA PENILAIAN")
        print("=" * 70)
        print()
        
        # Cek periode aktif
        print("[1] Cek Periode Aktif:")
        periode_aktif = PeriodePenilaian.query.filter_by(status='aktif').first()
        if periode_aktif:
            print(f"   ✓ Ada periode aktif: {periode_aktif.nama_periode}")
            print(f"     ID: {periode_aktif.id}")
            print(f"     Tanggal: {periode_aktif.tanggal_mulai} s/d {periode_aktif.tanggal_selesai}")
        else:
            print("   ✗ TIDAK ADA periode aktif!")
            print("   → Buat periode aktif terlebih dahulu di menu Kelola Periode")
        print()
        
        # Cek total users
        print("[2] Cek Total Users:")
        total_users = User.query.count()
        print(f"   Total users: {total_users}")
        if total_users > 0:
            print("   Users:")
            users = User.query.limit(5).all()
            for u in users:
                print(f"     - {u.nama} (ID: {u.id}, Username: {u.username}, Role: {u.role})")
        else:
            print("   ✗ TIDAK ADA users!")
        print()
        
        # Cek total kriteria
        print("[3] Cek Total Kriteria:")
        total_kriteria = KriteriaPenilaian.query.count()
        print(f"   Total kriteria: {total_kriteria}")
        if total_kriteria > 0:
            print("   Kriteria:")
            kriteria = KriteriaPenilaian.query.limit(5).all()
            for k in kriteria:
                print(f"     - {k.nama_kriteria} (Kategori: {k.kategori})")
        else:
            print("   ✗ TIDAK ADA kriteria!")
            print("   → Buat kriteria terlebih dahulu di menu Kelola Kriteria")
        print()
        
        # Cek total penilaian
        print("[4] Cek Total Penilaian:")
        total_penilaian = PenilaianKinerja.query.count()
        print(f"   Total penilaian: {total_penilaian}")
        
        if total_penilaian > 0:
            print()
            print("   Penilaian terbaru (5 terakhir):")
            penilaian = PenilaianKinerja.query.order_by(PenilaianKinerja.created_at.desc()).limit(5).all()
            for p in penilaian:
                yang_dinilai = User.query.get(p.yang_dinilai_id)
                penilai = User.query.get(p.penilai_id)
                kriteria = KriteriaPenilaian.query.get(p.kriteria_id)
                print(f"     - {penilai.nama} menilai {yang_dinilai.nama}")
                print(f"       Kriteria: {kriteria.nama_kriteria}, Nilai: {p.nilai}, Jenis: {p.jenis_penilai}")
        else:
            print("   ✗ TIDAK ADA penilaian!")
            print("   → Buat penilaian terlebih dahulu di menu Beri Penilaian")
        print()
        
        # Cek penilaian per user
        if total_penilaian > 0 and total_users > 0:
            print("[5] Cek Penilaian per User:")
            users = User.query.filter_by(role='pegawai').limit(5).all()
            for u in users:
                count = PenilaianKinerja.query.filter_by(yang_dinilai_id=u.id).count()
                print(f"   - {u.nama}: {count} penilaian")
        
        print()
        print("=" * 70)
        print("  KESIMPULAN")
        print("=" * 70)
        
        if not periode_aktif:
            print("❌ Tidak ada periode aktif - Buat periode di Kelola Periode")
        elif total_kriteria == 0:
            print("❌ Tidak ada kriteria - Buat kriteria di Kelola Kriteria")
        elif total_penilaian == 0:
            print("❌ Tidak ada penilaian - Buat penilaian di Beri Penilaian")
        else:
            print("✅ Data lengkap - Halaman Penilaian Saya seharusnya menampilkan data")
        
        print()

if __name__ == '__main__':
    check_data()
