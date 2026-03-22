# Panduan Menghapus Riwayat Penilaian

## 📍 Tabel Riwayat Penilaian

**Nama Tabel:** `penilaian_kinerja`

**Struktur:**
```sql
CREATE TABLE penilaian_kinerja (
    id INTEGER PRIMARY KEY,
    penilai_id INTEGER,           -- ID user yang menilai
    yang_dinilai_id INTEGER,      -- ID user yang dinilai
    kriteria_id INTEGER,          -- ID kriteria penilaian
    periode_id INTEGER,           -- ID periode penilaian
    nilai REAL,                   -- Nilai (1-5)
    jenis_penilai TEXT,           -- atasan/rekan/bawahan/diri_sendiri
    komentar TEXT,                -- Komentar (optional)
    tanggal_penilaian DATETIME    -- Tanggal penilaian
);
```

---

## ⚠️ PENTING - Backup Dulu!

**SELALU backup database sebelum menghapus data!**

```bash
# Via menu
menu.bat → pilih 8 (Backup Database)

# Via command
copy instance\penilaian_360.db backups\backup_before_delete.db
```

---

## 🛑 Stop Aplikasi Dulu

```bash
stop.bat
# atau
menu.bat → pilih 2
```

---

## 🗑️ Cara Menghapus Riwayat Penilaian

### Metode 1: Via Python Script (Recommended)

Saya buatkan script khusus untuk menghapus penilaian dengan aman.

**File:** `delete_penilaian.py`

```python
from app import app, db, PenilaianKinerja, User, PeriodePenilaian
from datetime import datetime

def delete_all_penilaian():
    """Hapus SEMUA riwayat penilaian"""
    with app.app_context():
        count = PenilaianKinerja.query.count()
        print(f"Total penilaian saat ini: {count}")
        
        confirm = input(f"\n⚠️  Yakin ingin menghapus SEMUA {count} penilaian? (yes/no): ")
        if confirm.lower() != 'yes':
            print("Dibatalkan.")
            return
        
        PenilaianKinerja.query.delete()
        db.session.commit()
        print(f"✓ Berhasil menghapus {count} penilaian!")

def delete_by_periode(periode_id):
    """Hapus penilaian berdasarkan periode"""
    with app.app_context():
        periode = PeriodePenilaian.query.get(periode_id)
        if not periode:
            print(f"❌ Periode ID {periode_id} tidak ditemukan!")
            return
        
        count = PenilaianKinerja.query.filter_by(periode_id=periode_id).count()
        print(f"Periode: {periode.nama_periode}")
        print(f"Total penilaian: {count}")
        
        confirm = input(f"\n⚠️  Yakin ingin menghapus {count} penilaian? (yes/no): ")
        if confirm.lower() != 'yes':
            print("Dibatalkan.")
            return
        
        PenilaianKinerja.query.filter_by(periode_id=periode_id).delete()
        db.session.commit()
        print(f"✓ Berhasil menghapus {count} penilaian dari periode {periode.nama_periode}!")

def delete_by_user(user_id):
    """Hapus penilaian untuk user tertentu (yang dinilai)"""
    with app.app_context():
        user = User.query.get(user_id)
        if not user:
            print(f"❌ User ID {user_id} tidak ditemukan!")
            return
        
        count = PenilaianKinerja.query.filter_by(yang_dinilai_id=user_id).count()
        print(f"User: {user.nama}")
        print(f"Total penilaian: {count}")
        
        confirm = input(f"\n⚠️  Yakin ingin menghapus {count} penilaian untuk {user.nama}? (yes/no): ")
        if confirm.lower() != 'yes':
            print("Dibatalkan.")
            return
        
        PenilaianKinerja.query.filter_by(yang_dinilai_id=user_id).delete()
        db.session.commit()
        print(f"✓ Berhasil menghapus {count} penilaian untuk {user.nama}!")

def delete_by_penilai(penilai_id):
    """Hapus penilaian yang dibuat oleh penilai tertentu"""
    with app.app_context():
        user = User.query.get(penilai_id)
        if not user:
            print(f"❌ User ID {penilai_id} tidak ditemukan!")
            return
        
        count = PenilaianKinerja.query.filter_by(penilai_id=penilai_id).count()
        print(f"Penilai: {user.nama}")
        print(f"Total penilaian yang dibuat: {count}")
        
        confirm = input(f"\n⚠️  Yakin ingin menghapus {count} penilaian dari {user.nama}? (yes/no): ")
        if confirm.lower() != 'yes':
            print("Dibatalkan.")
            return
        
        PenilaianKinerja.query.filter_by(penilai_id=penilai_id).delete()
        db.session.commit()
        print(f"✓ Berhasil menghapus {count} penilaian dari {user.nama}!")

def delete_by_date_range(start_date, end_date):
    """Hapus penilaian berdasarkan rentang tanggal"""
    with app.app_context():
        count = PenilaianKinerja.query.filter(
            PenilaianKinerja.tanggal_penilaian >= start_date,
            PenilaianKinerja.tanggal_penilaian <= end_date
        ).count()
        
        print(f"Rentang tanggal: {start_date} s/d {end_date}")
        print(f"Total penilaian: {count}")
        
        confirm = input(f"\n⚠️  Yakin ingin menghapus {count} penilaian? (yes/no): ")
        if confirm.lower() != 'yes':
            print("Dibatalkan.")
            return
        
        PenilaianKinerja.query.filter(
            PenilaianKinerja.tanggal_penilaian >= start_date,
            PenilaianKinerja.tanggal_penilaian <= end_date
        ).delete()
        db.session.commit()
        print(f"✓ Berhasil menghapus {count} penilaian!")

def main_menu():
    """Menu utama"""
    while True:
        print("\n" + "=" * 60)
        print("  HAPUS RIWAYAT PENILAIAN")
        print("=" * 60)
        print("\n1. Hapus SEMUA penilaian")
        print("2. Hapus berdasarkan Periode")
        print("3. Hapus berdasarkan User (yang dinilai)")
        print("4. Hapus berdasarkan Penilai")
        print("5. Hapus berdasarkan Tanggal")
        print("6. Lihat Statistik")
        print("0. Exit")
        print()
        
        choice = input("Pilih menu (0-6): ").strip()
        
        try:
            if choice == '1':
                delete_all_penilaian()
            elif choice == '2':
                with app.app_context():
                    periodes = PeriodePenilaian.query.all()
                    print("\nDaftar Periode:")
                    for p in periodes:
                        count = PenilaianKinerja.query.filter_by(periode_id=p.id).count()
                        print(f"  {p.id}. {p.nama_periode} ({count} penilaian)")
                    
                    periode_id = int(input("\nMasukkan ID Periode: "))
                    delete_by_periode(periode_id)
            elif choice == '3':
                with app.app_context():
                    users = User.query.filter_by(role='pegawai').all()
                    print("\nDaftar Pegawai:")
                    for u in users:
                        count = PenilaianKinerja.query.filter_by(yang_dinilai_id=u.id).count()
                        print(f"  {u.id}. {u.nama} ({count} penilaian)")
                    
                    user_id = int(input("\nMasukkan ID User: "))
                    delete_by_user(user_id)
            elif choice == '4':
                with app.app_context():
                    users = User.query.all()
                    print("\nDaftar User:")
                    for u in users:
                        count = PenilaianKinerja.query.filter_by(penilai_id=u.id).count()
                        print(f"  {u.id}. {u.nama} ({count} penilaian dibuat)")
                    
                    penilai_id = int(input("\nMasukkan ID Penilai: "))
                    delete_by_penilai(penilai_id)
            elif choice == '5':
                print("\nFormat tanggal: YYYY-MM-DD (contoh: 2024-01-01)")
                start = input("Tanggal mulai: ")
                end = input("Tanggal selesai: ")
                delete_by_date_range(start, end)
            elif choice == '6':
                with app.app_context():
                    total = PenilaianKinerja.query.count()
                    print(f"\nTotal penilaian: {total}")
                    
                    # Per periode
                    print("\nPer Periode:")
                    periodes = PeriodePenilaian.query.all()
                    for p in periodes:
                        count = PenilaianKinerja.query.filter_by(periode_id=p.id).count()
                        print(f"  {p.nama_periode}: {count}")
                    
                    # Per user
                    print("\nPer User (Top 5):")
                    users = User.query.filter_by(role='pegawai').all()
                    user_counts = []
                    for u in users:
                        count = PenilaianKinerja.query.filter_by(yang_dinilai_id=u.id).count()
                        user_counts.append((u.nama, count))
                    
                    user_counts.sort(key=lambda x: x[1], reverse=True)
                    for nama, count in user_counts[:5]:
                        print(f"  {nama}: {count}")
            elif choice == '0':
                print("\nSelesai!")
                break
            else:
                print("\n❌ Pilihan tidak valid!")
        except Exception as e:
            print(f"\n❌ Error: {e}")
        
        input("\nTekan Enter untuk melanjutkan...")

if __name__ == '__main__':
    print("\n⚠️  WARNING: Script ini akan menghapus data dari database!")
    print("Pastikan Anda sudah backup database terlebih dahulu!")
    print()
    confirm = input("Lanjutkan? (yes/no): ")
    if confirm.lower() == 'yes':
        main_menu()
    else:
        print("Dibatalkan.")
```

**Cara Menggunakan:**
```bash
cd penilaian_kinerja_360
python delete_penilaian.py
```

---

### Metode 2: Via SQL Query

**⚠️ Hati-hati! Tidak ada konfirmasi!**

```bash
cd penilaian_kinerja_360
python quick_db_query.py
```

**Query untuk menghapus:**

#### Hapus SEMUA penilaian
```sql
DELETE FROM penilaian_kinerja;
```

#### Hapus berdasarkan Periode
```sql
-- Lihat daftar periode dulu
SELECT id, nama_periode FROM periode_penilaian;

-- Hapus penilaian periode tertentu (ganti 1 dengan ID periode)
DELETE FROM penilaian_kinerja WHERE periode_id = 1;
```

#### Hapus berdasarkan User (yang dinilai)
```sql
-- Lihat daftar user dulu
SELECT id, nama FROM user WHERE role = 'pegawai';

-- Hapus penilaian user tertentu (ganti 2 dengan ID user)
DELETE FROM penilaian_kinerja WHERE yang_dinilai_id = 2;
```

#### Hapus berdasarkan Penilai
```sql
-- Hapus penilaian yang dibuat oleh penilai tertentu
DELETE FROM penilaian_kinerja WHERE penilai_id = 3;
```

#### Hapus berdasarkan Tanggal
```sql
-- Hapus penilaian sebelum tanggal tertentu
DELETE FROM penilaian_kinerja WHERE tanggal_penilaian < '2024-01-01';

-- Hapus penilaian dalam rentang tanggal
DELETE FROM penilaian_kinerja 
WHERE tanggal_penilaian BETWEEN '2024-01-01' AND '2024-12-31';
```

#### Hapus berdasarkan Jenis Penilai
```sql
-- Hapus hanya penilaian dari atasan
DELETE FROM penilaian_kinerja WHERE jenis_penilai = 'atasan';

-- Hapus hanya penilaian diri sendiri
DELETE FROM penilaian_kinerja WHERE jenis_penilai = 'diri_sendiri';
```

---

### Metode 3: Via DB Browser (GUI)

1. Download & install DB Browser for SQLite
2. Open database: `instance/penilaian_360.db`
3. Klik tab "Browse Data"
4. Pilih tabel "penilaian_kinerja"
5. Select rows yang ingin dihapus
6. Klik tombol Delete
7. Klik "Write Changes"

---

## 📊 Query untuk Melihat Data Sebelum Hapus

### Lihat Total Penilaian
```sql
SELECT COUNT(*) as total FROM penilaian_kinerja;
```

### Lihat Penilaian per Periode
```sql
SELECT 
    pp.nama_periode,
    COUNT(pk.id) as jumlah
FROM periode_penilaian pp
LEFT JOIN penilaian_kinerja pk ON pp.id = pk.periode_id
GROUP BY pp.id;
```

### Lihat Penilaian per User
```sql
SELECT 
    u.nama,
    COUNT(pk.id) as jumlah
FROM user u
LEFT JOIN penilaian_kinerja pk ON u.id = pk.yang_dinilai_id
WHERE u.role = 'pegawai'
GROUP BY u.id
ORDER BY jumlah DESC;
```

### Lihat Detail Penilaian
```sql
SELECT 
    pk.id,
    u1.nama as penilai,
    u2.nama as dinilai,
    pk.jenis_penilai,
    pk.nilai,
    pk.tanggal_penilaian
FROM penilaian_kinerja pk
JOIN user u1 ON pk.penilai_id = u1.id
JOIN user u2 ON pk.yang_dinilai_id = u2.id
ORDER BY pk.tanggal_penilaian DESC
LIMIT 20;
```

---

## 🔄 Setelah Menghapus

### 1. Restart Aplikasi
```bash
restart.bat
# atau
menu.bat → pilih 3
```

### 2. Verify Data
```bash
python quick_db_query.py "SELECT COUNT(*) FROM penilaian_kinerja"
```

### 3. Check Laporan
- Login ke aplikasi
- Buka menu Laporan
- Pastikan data sudah terhapus

---

## ⚠️ PENTING!

### Sebelum Hapus:
1. ✅ **BACKUP DATABASE!**
2. ✅ Stop aplikasi
3. ✅ Pastikan tahu data yang akan dihapus
4. ✅ Konfirmasi dengan user/admin

### Setelah Hapus:
1. ✅ Restart aplikasi
2. ✅ Verify data terhapus
3. ✅ Test aplikasi
4. ✅ Inform user jika perlu

### Tidak Bisa Undo!
- ❌ Tidak ada undo setelah delete
- ❌ Data terhapus permanen
- ✅ Hanya bisa restore dari backup

---

## 🆘 Recovery dari Backup

Jika salah hapus:

```bash
# 1. Stop aplikasi
stop.bat

# 2. Restore dari backup
copy backups\backup_before_delete.db instance\penilaian_360.db

# 3. Restart aplikasi
restart.bat
```

---

## 💡 Tips

### Soft Delete (Alternative)
Jika tidak ingin hapus permanen, bisa tambah kolom `deleted` dan set ke 1:

```sql
-- Tambah kolom deleted (sekali saja)
ALTER TABLE penilaian_kinerja ADD COLUMN deleted INTEGER DEFAULT 0;

-- "Hapus" dengan soft delete
UPDATE penilaian_kinerja SET deleted = 1 WHERE periode_id = 1;

-- Query hanya yang tidak dihapus
SELECT * FROM penilaian_kinerja WHERE deleted = 0;
```

### Archive Data
Sebelum hapus, export dulu ke Excel/CSV untuk arsip:

```bash
# Via aplikasi
# Login → Laporan → Export Excel

# Via Python
python -c "import pandas as pd; import sqlite3; conn = sqlite3.connect('instance/penilaian_360.db'); df = pd.read_sql('SELECT * FROM penilaian_kinerja', conn); df.to_csv('penilaian_archive.csv', index=False); print('Exported!')"
```

---

## 📞 Support

Jika ada masalah:
1. Check backup tersedia
2. Jangan panic
3. Restore dari backup jika perlu
4. Contact admin/developer

---

**INGAT: SELALU BACKUP SEBELUM HAPUS DATA!** 🔒
