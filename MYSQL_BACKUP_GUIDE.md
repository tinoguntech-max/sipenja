# 💾 MySQL Backup & Restore Guide

## 📋 Overview

Panduan lengkap untuk backup dan restore database MySQL untuk aplikasi Penilaian Kinerja 360°.

---

## 🔄 Backup Database

### Cara 1: Menggunakan Python Script (RECOMMENDED)

```bash
cd penilaian_kinerja_360
python backup_mysql.py
```

Output:
```
✓ Connected to MySQL
✓ Found 7 tables
Backing up table: app_config... ✓ 3 rows
Backing up table: jabatan... ✓ 14 rows
...
✓ Backup completed!
File: backups/mysql_backup_20260305_211511.sql
```

### Cara 2: Menggunakan Batch File

Double-click: `backup_mysql.bat`

### Cara 3: Menggunakan mysqldump (jika tersedia)

```bash
mysqldump -u root -proot penilaian_360 > backups/manual_backup.sql
```

---

## 📥 Restore Database

### Cara 1: Menggunakan Python Script (RECOMMENDED)

#### List backup yang tersedia:
```bash
python restore_mysql.py
```

Output:
```
Found 1 backup file(s):

1. mysql_backup_20260305_211511.sql
   Size: 16.35 KB
   Date: 2026-03-05 21:15:11
```

#### Restore dari backup:
```bash
python restore_mysql.py mysql_backup_20260305_211511.sql
```

Akan muncul konfirmasi:
```
⚠️  WARNING: This will replace all data in the database!

Are you sure you want to restore? (yes/no):
```

Ketik `yes` untuk melanjutkan.

### Cara 2: Menggunakan Batch File

```bash
restore_mysql.bat mysql_backup_20260305_211511.sql
```

### Cara 3: Menggunakan mysql command (jika tersedia)

```bash
mysql -u root -proot penilaian_360 < backups/mysql_backup_20260305_211511.sql
```

---

## 📁 Lokasi Backup

Semua backup disimpan di folder:
```
penilaian_kinerja_360/backups/
```

Format nama file:
```
mysql_backup_YYYYMMDD_HHMMSS.sql
```

Contoh:
- `mysql_backup_20260305_211511.sql` - Backup tanggal 5 Maret 2026, jam 21:15:11

---

## 🔍 Verifikasi Backup/Restore

Setelah backup atau restore, verifikasi dengan:

```bash
python check_database_status.py
```

Output yang diharapkan:
```
✓ MySQL connection successful
✓ Database 'penilaian_360' EXISTS
✓ Tables in penilaian_360: 7
  - app_config: 3 rows
  - jabatan: 14 rows
  - kriteria_penilaian: 17 rows
  - penilaian_kinerja: 50 rows
  - periode_penilaian: 1 rows
  - unit_kerja: 27 rows
  - user: 11 rows
```

---

## ⏰ Backup Otomatis (Scheduled)

### Windows Task Scheduler

1. Buka Task Scheduler
2. Create Basic Task
3. Name: "MySQL Backup Penilaian 360"
4. Trigger: Daily (atau sesuai kebutuhan)
5. Action: Start a program
   - Program: `python`
   - Arguments: `backup_mysql.py`
   - Start in: `C:\nginx\html\pkgyppk\penilaian_kinerja_360`

### Cron Job (Linux/Mac)

```bash
# Backup setiap hari jam 2 pagi
0 2 * * * cd /path/to/penilaian_kinerja_360 && python backup_mysql.py
```

---

## 📊 Isi Backup File

Backup file berisi:

1. **Database Structure**
   - CREATE TABLE statements
   - Indexes
   - Foreign keys

2. **Data**
   - INSERT statements untuk semua tabel
   - Semua rows dalam format SQL

3. **Settings**
   - SET FOREIGN_KEY_CHECKS=0 (untuk import)
   - Character set: utf8mb4

---

## 🚀 Skenario Penggunaan

### Skenario 1: Backup Rutin

```bash
# Setiap hari sebelum tutup
python backup_mysql.py
```

### Skenario 2: Sebelum Update Aplikasi

```bash
# Backup dulu
python backup_mysql.py

# Update aplikasi
git pull
pip install -r requirements.txt

# Test aplikasi
python app.py
```

### Skenario 3: Migrasi ke Server Lain

```bash
# Di server lama
python backup_mysql.py

# Copy file backup ke server baru
# Di server baru
python restore_mysql.py mysql_backup_20260305_211511.sql
```

### Skenario 4: Rollback Setelah Error

```bash
# Jika ada masalah setelah update
python restore_mysql.py mysql_backup_20260305_211511.sql

# Verify
python check_database_status.py
```

---

## 🔐 Backup untuk Production

### Best Practices:

1. **Backup Sebelum Deploy**
   ```bash
   python backup_mysql.py
   ```

2. **Simpan Multiple Backup**
   - Harian: 7 hari terakhir
   - Mingguan: 4 minggu terakhir
   - Bulanan: 12 bulan terakhir

3. **Backup ke Multiple Lokasi**
   - Local: `backups/`
   - Cloud: Google Drive, Dropbox, dll
   - External: USB drive, NAS

4. **Test Restore Secara Berkala**
   ```bash
   # Test di development environment
   python restore_mysql.py latest_backup.sql
   ```

---

## 📦 Backup ke Cloud

### Upload ke Google Drive (manual)

1. Backup database:
   ```bash
   python backup_mysql.py
   ```

2. Upload file dari `backups/` ke Google Drive

### Upload Otomatis (dengan script)

Buat script `upload_backup_to_cloud.py`:

```python
import os
from datetime import datetime

# Backup dulu
os.system('python backup_mysql.py')

# Upload ke cloud (contoh: rclone, gdrive, dll)
# os.system('rclone copy backups/ gdrive:backups/')
```

---

## 🔧 Troubleshooting

### Error: "Can't connect to MySQL server"

**Solusi**: Pastikan MySQL running
```bash
python check_database_status.py
```

### Error: "Access denied"

**Solusi**: Cek password di script
```python
# backup_mysql.py atau restore_mysql.py
MYSQL_PASSWORD = 'root'  # Sesuaikan dengan password Anda
```

### Error: "Backup file not found"

**Solusi**: Cek lokasi file
```bash
# List backup yang tersedia
python restore_mysql.py
```

### Backup file terlalu besar

**Solusi**: Compress backup
```bash
# Windows
compact /c backups\*.sql

# Linux/Mac
gzip backups/*.sql
```

---

## 📞 File-File Terkait

- `backup_mysql.py` - Script backup database
- `restore_mysql.py` - Script restore database
- `backup_mysql.bat` - Batch file untuk backup
- `restore_mysql.bat` - Batch file untuk restore
- `check_database_status.py` - Verifikasi status database
- `backups/` - Folder penyimpanan backup

---

## ✅ Checklist Backup

Sebelum production:
- [ ] Test backup script
- [ ] Test restore script
- [ ] Setup backup otomatis
- [ ] Simpan backup di multiple lokasi
- [ ] Dokumentasikan prosedur restore
- [ ] Test restore di development
- [ ] Monitor ukuran backup

---

## 🎉 Kesimpulan

Dengan backup yang baik, data Anda aman! 

**Ingat:**
- Backup secara rutin
- Test restore secara berkala
- Simpan di multiple lokasi
- Monitor dan verify backup

**Backup is not backup until you test restore! 💾**
