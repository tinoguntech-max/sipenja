# Quick Start - Migrasi ke MySQL

## 🚀 Migrasi dalam 5 Langkah

### Langkah 1: Install MySQL & Driver (10 menit)

```bash
# Install pymysql
pip install pymysql

# Atau tambahkan ke requirements.txt
echo pymysql==1.1.0 >> requirements.txt
pip install -r requirements.txt
```

### Langkah 2: Buat Database MySQL (2 menit)

```bash
# Login ke MySQL
mysql -u root -p

# Buat database
CREATE DATABASE penilaian_360 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
EXIT;
```

### Langkah 3: Update Konfigurasi (3 menit)

Edit file `app.py`, cari baris:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///penilaian_360.db'
```

Ganti dengan:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:password@localhost:3306/penilaian_360'
```

**PENTING**: Ganti `password` dengan password MySQL Anda!

### Langkah 4: Buat Tabel di MySQL (1 menit)

```bash
cd penilaian_kinerja_360
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('✓ Tabel berhasil dibuat!')"
```

### Langkah 5: Migrasi Data (5 menit)

```bash
# Edit migrate_sqlite_to_mysql.py, ganti password MySQL
# Lalu jalankan:
python migrate_sqlite_to_mysql.py
```

---

## ✅ Selesai!

Restart aplikasi dan test:
```bash
python app.py
```

Buka `http://localhost:5001` dan login seperti biasa.

---

## 🔧 Troubleshooting

### Error: "Can't connect to MySQL server"
- Pastikan MySQL server running
- Cek username/password benar
- Cek port 3306 tidak diblok firewall

### Error: "Unknown database 'penilaian_360'"
- Jalankan: `CREATE DATABASE penilaian_360;` di MySQL

### Error: "No module named 'pymysql'"
- Jalankan: `pip install pymysql`

### Data tidak muncul setelah migrasi
- Cek log migrasi ada error atau tidak
- Jalankan validasi: `python migrate_sqlite_to_mysql.py`

---

## 📚 Dokumentasi Lengkap

Lihat `MYSQL_MIGRATION_GUIDE.md` untuk panduan detail.

---

## 💡 Tips

- Backup database SQLite sebelum migrasi
- Test di development dulu sebelum production
- Gunakan environment variable untuk password
- Monitor performa setelah migrasi

---

**Butuh bantuan?** Tanya saja! 😊
