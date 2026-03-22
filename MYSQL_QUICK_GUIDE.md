# 🚀 MySQL Migration - Quick Guide

## ✅ Status: MIGRASI BERHASIL!

Aplikasi Penilaian Kinerja 360° sudah berhasil dimigrasikan dari SQLite ke MySQL.

---

## 📋 Ringkasan

- **Database**: MySQL 8.0.44
- **Database Name**: `penilaian_360`
- **Total Data**: 123 rows (11 users, 50 penilaian, 27 unit kerja, dll)
- **Status**: ✅ Siap Production

---

## 🎯 Cara Menjalankan

### 1. Start Aplikasi

```bash
cd C:\nginx\html\pkgyppk\penilaian_kinerja_360
python app.py
```

### 2. Akses Aplikasi

```
http://localhost:5001
```

### 3. Login

- Username: `admin`
- Password: (password yang sudah ada)

---

## 🧪 Test Koneksi MySQL

Sebelum start aplikasi, test dulu koneksinya:

```bash
python test_mysql_connection.py
```

Output yang diharapkan:
```
✅ MYSQL CONNECTION TEST PASSED!
✓ Total users in database: 11
```

---

## 📊 Cek Status Database

Kapan saja bisa cek status database:

```bash
python check_database_status.py
```

Output:
```
MySQL:  ✓ Ready (7 tables, 123 rows)
SQLite: ✓ Ready (backup tersedia)
```

---

## 🔄 Rollback ke SQLite (jika perlu)

Jika ada masalah dengan MySQL, bisa kembali ke SQLite:

### Edit app.py (line 27-31):

```python
# Comment MySQL
# app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
#     'DATABASE_URL', 
#     'mysql+pymysql://root:root@localhost:3306/penilaian_360'
# )

# Uncomment SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///penilaian_360.db'
```

Restart aplikasi.

---

## 🌐 Deployment ke Shared Hosting

### Langkah 1: Export Database

Buat script export (jika belum ada):

```python
# export_mysql.py
import pymysql
import sys

conn = pymysql.connect(
    host='localhost',
    user='root',
    password='root',
    database='penilaian_360'
)

# Export logic here
```

Atau gunakan mysqldump (jika tersedia):

```bash
mysqldump -u root -proot penilaian_360 > penilaian_360.sql
```

### Langkah 2: Upload ke Hosting

1. Upload semua file aplikasi
2. Upload/import database SQL
3. Update kredensial MySQL di app.py atau .env

### Langkah 3: Update Konfigurasi

Buat file `.env` di hosting:

```env
DATABASE_URL=mysql+pymysql://user:pass@host:3306/dbname
SECRET_KEY=your-production-secret-key
HTTPS_ENABLED=True
```

---

## 🔧 Troubleshooting

### Error: "Can't connect to MySQL server"

**Solusi**: Cek MySQL running
```bash
# Windows PowerShell
Get-NetTCPConnection -LocalPort 3306

# Atau
python check_database_status.py
```

### Error: "Access denied for user 'root'"

**Solusi**: Password salah, test dengan:
```bash
python test_mysql_password.py
```

### Error: "Unknown database 'penilaian_360'"

**Solusi**: Database belum dibuat, jalankan:
```bash
python migrate_final.py
```

### Error: "No module named 'pymysql'"

**Solusi**: Install pymysql
```bash
pip install pymysql
```

---

## 📁 File-File Penting

### Script Migrasi
- ✅ `migrate_final.py` - Script migrasi utama (SUDAH DIJALANKAN)
- ✅ `test_mysql_password.py` - Test password MySQL
- ✅ `test_mysql_connection.py` - Test koneksi Flask + MySQL
- ✅ `check_database_status.py` - Cek status database

### Backup
- ✅ `backups/backup_before_mysql_20260503.db` - Backup SQLite

### Dokumentasi
- ✅ `MYSQL_MIGRATION_SUCCESS.md` - Detail lengkap migrasi
- ✅ `MYSQL_QUICK_GUIDE.md` - Guide ini
- ✅ `MYSQL_WITHOUT_PHPMYADMIN.md` - Guide migrasi tanpa phpMyAdmin

---

## ✨ Keuntungan MySQL vs SQLite

| Fitur | SQLite | MySQL |
|-------|--------|-------|
| Shared Hosting | ❌ Tidak support | ✅ Support |
| Concurrent Users | ⚠️ Terbatas | ✅ Unlimited |
| Performa | ⚠️ Baik untuk <100 users | ✅ Excellent |
| Backup/Restore | ⚠️ Copy file | ✅ mysqldump |
| Remote Access | ❌ Tidak bisa | ✅ Bisa |
| Skalabilitas | ⚠️ Terbatas | ✅ Tinggi |

---

## 🎉 Selesai!

Aplikasi sudah siap production dengan MySQL!

**Next Steps:**
1. ✅ Test semua fitur aplikasi
2. ✅ Setup backup rutin
3. ✅ Deploy ke shared hosting
4. ✅ Monitor performa

**Selamat! 🚀**
