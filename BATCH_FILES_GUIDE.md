# Panduan Batch Files - Penilaian Kinerja 360°

## 📋 Daftar Batch Files

### 🎯 Menu Utama
```
menu.bat - Control Panel dengan menu interaktif
```

### 🚀 Kontrol Aplikasi
```
start.bat   - Start aplikasi
stop.bat    - Stop aplikasi
restart.bat - Restart aplikasi
status.bat  - Check status aplikasi
```

---

## 🎮 Cara Menggunakan

### Menu Utama (Recommended)

**Jalankan:**
```bash
cd penilaian_kinerja_360
menu.bat
```

**Menu Options:**
```
1. Start Aplikasi      - Mulai aplikasi
2. Stop Aplikasi       - Hentikan aplikasi
3. Restart Aplikasi    - Restart aplikasi
4. Check Status        - Cek status running
5. View Database       - Buka database viewer
6. Open Browser        - Buka http://localhost:5001
7. View Logs           - Lihat application logs
8. Backup Database     - Backup database
0. Exit                - Keluar
```

---

## 📝 Detail Setiap Batch File

### 1. menu.bat - Control Panel

**Fungsi:** Menu interaktif untuk semua operasi

**Cara Pakai:**
```bash
menu.bat
```

**Fitur:**
- ✅ Start/Stop/Restart aplikasi
- ✅ Check status
- ✅ View database
- ✅ Open browser
- ✅ Backup database
- ✅ User-friendly interface

---

### 2. start.bat - Start Aplikasi

**Fungsi:** Memulai aplikasi

**Cara Pakai:**
```bash
start.bat
```

**Proses:**
1. Check Python installation
2. Check port 5001 (jika sudah dipakai, tanya untuk kill)
3. Start aplikasi di window baru
4. Tanya untuk buka browser

**Output:**
- Window baru: "Penilaian Kinerja 360"
- URL: http://localhost:5001

---

### 3. stop.bat - Stop Aplikasi

**Fungsi:** Menghentikan aplikasi yang sedang berjalan

**Cara Pakai:**
```bash
stop.bat
```

**Proses:**
1. Cari process yang menggunakan port 5001
2. Kill process tersebut
3. Kill window "Penilaian Kinerja 360"
4. Konfirmasi berhasil

---

### 4. restart.bat - Restart Aplikasi

**Fungsi:** Restart aplikasi (stop + start)

**Cara Pakai:**
```bash
restart.bat
```

**Proses:**
1. Stop aplikasi yang ada
2. Cleanup cache (__pycache__)
3. Start aplikasi baru
4. Tanya untuk buka browser

**Kapan Digunakan:**
- Setelah update code
- Setelah modifikasi database
- Aplikasi hang atau error
- Perlu refresh configuration

---

### 5. status.bat - Check Status

**Fungsi:** Cek apakah aplikasi sedang berjalan

**Cara Pakai:**
```bash
status.bat
```

**Output:**
```
Status: ✓ RUNNING
Port 5001 sedang digunakan oleh:
  Process ID: 12345
  python.exe

URL: http://localhost:5001
```

atau

```
Status: ✗ NOT RUNNING
Aplikasi tidak berjalan.
```

---

## 🔧 Troubleshooting

### Port 5001 Sudah Dipakai

**Gejala:**
```
⚠️  WARNING: Port 5001 sudah digunakan!
```

**Solusi:**
1. Jalankan `stop.bat` untuk hentikan aplikasi lama
2. Atau pilih "Y" saat ditanya untuk kill existing process

---

### Aplikasi Tidak Mau Start

**Penyebab:**
- Python tidak terinstall
- Port masih dipakai
- Database corrupt

**Solusi:**
```bash
# 1. Check Python
python --version

# 2. Check port
netstat -aon | findstr :5001

# 3. Force kill
taskkill /F /IM python.exe

# 4. Restart
restart.bat
```

---

### Window Aplikasi Hilang

**Gejala:**
- Aplikasi running tapi window tidak terlihat

**Solusi:**
1. Check taskbar untuk window "Penilaian Kinerja 360"
2. Atau jalankan `status.bat` untuk konfirmasi
3. Jika perlu, `restart.bat`

---

## 💡 Tips & Best Practices

### 1. Gunakan Menu.bat

Lebih mudah dan user-friendly:
```bash
menu.bat
```

### 2. Restart Setelah Update

Setelah modifikasi code atau database:
```bash
restart.bat
```

### 3. Check Status Dulu

Sebelum start, check status dulu:
```bash
status.bat
```

### 4. Backup Berkala

Backup database secara berkala:
```bash
menu.bat → pilih 8 (Backup Database)
```

### 5. Monitor Logs

Untuk debugging, lihat window aplikasi untuk logs real-time

---

## 🎯 Common Workflows

### Workflow 1: Start Fresh
```bash
1. stop.bat          # Hentikan aplikasi lama
2. start.bat         # Start aplikasi baru
3. Open browser      # Akses http://localhost:5001
```

### Workflow 2: After Code Update
```bash
1. restart.bat       # Restart untuk load code baru
2. Check browser     # Test perubahan
```

### Workflow 3: Troubleshooting
```bash
1. status.bat        # Check status
2. stop.bat          # Stop jika running
3. start.bat         # Start ulang
4. Check logs        # Lihat error di window
```

### Workflow 4: Daily Use
```bash
1. menu.bat          # Buka control panel
2. Pilih 1           # Start aplikasi
3. Pilih 6           # Open browser
4. Work...
5. Pilih 2           # Stop saat selesai
```

---

## 📊 Comparison

| File | Fungsi | Kapan Digunakan |
|------|--------|-----------------|
| **menu.bat** | Control panel | Penggunaan sehari-hari |
| **start.bat** | Start aplikasi | Pertama kali start |
| **stop.bat** | Stop aplikasi | Selesai kerja |
| **restart.bat** | Restart | Setelah update code |
| **status.bat** | Check status | Troubleshooting |

---

## 🚨 Important Notes

### 1. Window "Penilaian Kinerja 360"
- Jangan tutup window ini saat aplikasi running
- Window ini menampilkan logs real-time
- Tutup window = stop aplikasi

### 2. Port 5001
- Aplikasi menggunakan port 5001
- Pastikan port tidak dipakai aplikasi lain
- Jika conflict, gunakan `stop.bat` dulu

### 3. Database Access
- Jangan modifikasi database saat aplikasi running
- Gunakan `stop.bat` dulu sebelum manual edit
- Atau gunakan read-only mode

### 4. Backup
- Selalu backup sebelum update besar
- Backup otomatis tersimpan di folder `backups/`
- Format: `backup_YYYYMMDD_HHMMSS.db`

---

## 📚 Related Files

- **start_all_apps.bat** - Start semua aplikasi (Bayun + Penilaian 360)
- **db_viewer.py** - Database viewer (dipanggil dari menu.bat)
- **app.py** - Main application file

---

## 🎉 Quick Start

**Untuk pengguna baru:**
```bash
cd penilaian_kinerja_360
menu.bat
```

Pilih menu 1 untuk start, menu 6 untuk buka browser!

---

## 📞 Support

Jika ada masalah:
1. Check `status.bat` untuk status aplikasi
2. Lihat logs di window "Penilaian Kinerja 360"
3. Coba `restart.bat` untuk restart
4. Check dokumentasi lain di folder ini

---

**Happy coding!** 🚀
