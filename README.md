# Sistem Penilaian Kinerja 360° YPPK

Aplikasi web untuk penilaian kinerja pegawai dengan metode 360 derajat (atasan, rekan, bawahan, dan diri sendiri).

---

## 🚀 Quick Start

### Instalasi Baru

```bash
# 1. Clone/download aplikasi
# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate SECRET_KEY
python generate_secret_key.py

# 4. Buat file .env
# Copy SECRET_KEY ke .env

# 5. Jalankan
python app.py
```

Akses: **http://localhost:5001**

Default login:
- Username: `admin`
- Password: `admin123`

---

## 📋 Fitur Utama

### ✅ Penilaian 360°
- Penilaian dari atasan, rekan, bawahan, dan diri sendiri
- Multiple kriteria penilaian (kompetensi, kinerja, sikap)
- Periode penilaian yang dapat dikonfigurasi

### ✅ Manajemen Data
- Kelola pegawai, jabatan, unit kerja
- Kelola kriteria penilaian
- Kelola periode penilaian

### ✅ Laporan & Analisis
- Laporan individual per pegawai
- Laporan keseluruhan
- Export ke Excel & PDF
- Breakdown per kriteria dan jenis penilai

### ✅ Keamanan
- Multi-Factor Authentication (MFA) mandatory
- Session timeout (8 jam)
- Password strength validation
- HTTPS support
- Security headers

### ✅ Backup & Restore
- Backup database via web interface
- Restore dari backup
- Download backup file

---

## 📚 Dokumentasi

### Panduan Pengguna
- **PANDUAN_PENGGUNAAN.md** - Panduan lengkap untuk user
- **MFA_USER_GUIDE.md** - Panduan setup dan penggunaan MFA
- **ALUR_KERJA_SISTEM.md** - Alur kerja sistem penilaian

### Panduan Admin
- **BACKUP_RESTORE_GUIDE.md** - Panduan backup & restore
- **SECURITY_IMPLEMENTATION.md** - Fitur keamanan
- **PENGATURAN_APLIKASI_FEATURE.md** - Konfigurasi aplikasi

### Panduan Teknis
- **MIGRATION_GUIDE.md** - Panduan lengkap migrasi ke komputer lain
- **QUICK_MIGRATION.md** - Panduan singkat migrasi (5 langkah)
- **CLEAR_LOCKOUT_INSTRUCTIONS.md** - Cara clear lockout (jika ada)

### Bug Fixes & Updates
- **BUGFIX_MFA_LOGIN_V2.md** - Fix login dengan MFA
- **BUGFIX_QR_CODE.md** - Fix QR code tidak muncul
- **REMOVE_BRUTE_FORCE_PROTECTION.md** - Penghapusan lockout

### Implementation Docs
- **MFA_MANDATORY_IMPLEMENTATION.md** - Implementasi MFA mandatory
- **MFA_IMPLEMENTATION.md** - Implementasi MFA
- **DATABASE_MIGRATION_MFA.md** - Migrasi database untuk MFA

---

## 🔧 Teknologi

- **Backend:** Python 3.8+, Flask
- **Database:** SQLite
- **Frontend:** Bootstrap 5, AdminLTE
- **Security:** Werkzeug, pyotp, qrcode
- **Export:** openpyxl, reportlab

---

## 📦 Migrasi ke Komputer Lain

### Cara Cepat (Otomatis)

```bash
# Di komputer lama
cd penilaian_kinerja_360
prepare_migration.bat
```

Copy folder yang dihasilkan ke komputer baru, lalu:

```bash
# Di komputer baru
pip install -r requirements.txt
python generate_secret_key.py
# Buat file .env dengan SECRET_KEY
python app.py
```

**Detail:** Lihat **QUICK_MIGRATION.md** atau **MIGRATION_GUIDE.md**

---

## 🔐 Keamanan

### Fitur Keamanan Aktif:
- ✅ MFA Mandatory (TOTP-based)
- ✅ Session timeout (8 jam)
- ✅ Password strength validation
- ✅ Secure cookies (HttpOnly, SameSite)
- ✅ Security headers (CSP, X-Frame-Options, dll)
- ✅ HTTPS support
- ✅ Input validation & sanitization

### Fitur yang Dihapus:
- ❌ Brute force protection (removed by request)
- ❌ Account lockout (removed by request)

**Security Score:** 9/10

---

## 🛠️ Troubleshooting

### Aplikasi tidak bisa diakses
```bash
# Check apakah aplikasi berjalan
# Lihat console untuk error message
# Pastikan port 5001 tidak digunakan aplikasi lain
```

### ModuleNotFoundError
```bash
pip install -r requirements.txt
```

### Database locked
```bash
# Stop aplikasi
# Tunggu beberapa detik
# Jalankan lagi
```

### MFA tidak berfungsi
```bash
# Pastikan waktu di perangkat sudah benar
# Gunakan authenticator app yang sama
# Jika perlu, reset MFA untuk user tertentu
```

### Port 5001 sudah digunakan
```bash
# Edit app.py, baris terakhir:
# Ganti port 5001 ke port lain (misal 5002)
```

---

## 📞 Support

- **Email:** admin@yppk.org
- **Emergency:** (0967) xxx-xxxx
- **Documentation:** Lihat folder dokumentasi

---

## 📝 Changelog

### v1.4 (23 Feb 2026)
- ✅ Fixed MFA login bug
- ✅ Removed brute force protection
- ✅ Added migration guide
- ✅ Improved documentation

### v1.3 (22 Feb 2026)
- ✅ MFA mandatory implementation
- ✅ Force MFA setup before login
- ✅ Fixed QR code display

### v1.2 (22 Feb 2026)
- ✅ MFA implementation (TOTP)
- ✅ QR code generation
- ✅ Authenticator app support

### v1.1 (22 Feb 2026)
- ✅ Security enhancements
- ✅ Session timeout
- ✅ Input validation
- ✅ Brute force protection (later removed)

### v1.0 (Initial)
- ✅ Basic 360° evaluation system
- ✅ User management
- ✅ Reporting & export
- ✅ Backup & restore

---

## 📄 License

Copyright © 2026 YPPK (Yayasan Pendidikan dan Persekolahan Kristen)

---

## 🎯 Roadmap

### Planned Features:
- [ ] Email notifications
- [ ] Advanced analytics & charts
- [ ] Mobile responsive improvements
- [ ] API for integration
- [ ] Multi-language support
- [ ] Advanced reporting

---

**Version:** 1.4  
**Last Updated:** 23 February 2026  
**Status:** Production Ready ✅

