# PANDUAN BACKUP & RESTORE DATABASE

## Fitur Backup & Restore

Sistem Penilaian Kinerja 360° kini dilengkapi dengan fitur Backup & Restore database yang mudah digunakan.

## Akses Fitur

**Menu:** Sidebar → SISTEM → Backup & Restore

**URL:** `http://localhost:5001/backup-restore`

**Akses:** Hanya Admin

---

## 1. MEMBUAT BACKUP

### Cara Manual:
1. Login sebagai Admin
2. Buka menu **Backup & Restore**
3. Klik tombol **"Buat Backup Sekarang"**
4. Konfirmasi dialog
5. File backup akan dibuat dengan nama: `backup_YYYYMMDD_HHMMSS.db`

### Contoh Nama File:
```
backup_20260222_184530.db
```
- 20260222 = Tanggal (22 Februari 2026)
- 184530 = Waktu (18:45:30)

### Lokasi Backup:
```
penilaian_kinerja_360/backups/
```

---

## 2. DOWNLOAD BACKUP

### Cara:
1. Buka halaman **Backup & Restore**
2. Lihat tabel **Riwayat Backup**
3. Klik tombol **Download** (ikon ⬇️) pada backup yang diinginkan
4. File akan terdownload ke komputer Anda

### Gunakan untuk:
- Simpan di cloud storage (Google Drive, Dropbox, dll)
- Simpan di external drive (flashdisk, hard disk)
- Kirim ke backup server
- Arsip jangka panjang

---

## 3. RESTORE DATABASE

### ⚠️ PERINGATAN:
- Restore akan **MENGGANTI SEMUA DATA** saat ini
- Backup otomatis dibuat sebelum restore
- Koordinasikan dengan tim sebelum restore
- Jangan restore saat ada user yang sedang input data

### Cara:
1. Buka halaman **Backup & Restore**
2. Scroll ke bagian **Restore Database**
3. Klik **"Choose File"** dan pilih file backup (.db)
4. Klik tombol **"Restore Database"**
5. Konfirmasi dialog peringatan
6. Tunggu proses selesai
7. Backup otomatis akan dibuat dengan nama: `auto_backup_before_restore_YYYYMMDD_HHMMSS.db`

### Kapan Perlu Restore:
- Data corrupt atau rusak
- Kesalahan input data massal
- Rollback ke kondisi sebelumnya
- Migrasi dari server lain
- Recovery setelah disaster

---

## 4. HAPUS BACKUP

### Cara:
1. Buka halaman **Backup & Restore**
2. Lihat tabel **Riwayat Backup**
3. Klik tombol **Hapus** (ikon 🗑️) pada backup yang ingin dihapus
4. Konfirmasi dialog
5. File backup akan dihapus permanen

### ⚠️ Perhatian:
- File yang dihapus **TIDAK BISA DIKEMBALIKAN**
- Pastikan sudah ada backup lain sebelum hapus
- Jangan hapus semua backup

---

## 5. BEST PRACTICES

### Jadwal Backup:
- **Harian**: Jika ada input data setiap hari
- **Mingguan**: Untuk aktivitas normal
- **Sebelum periode penilaian**: Backup sebelum periode baru dimulai
- **Setelah periode selesai**: Backup setelah semua penilaian masuk
- **Sebelum maintenance**: Backup sebelum update sistem

### Penyimpanan Backup:
1. **Lokal** (di server): Untuk quick restore
2. **Cloud Storage**: Google Drive, Dropbox, OneDrive
3. **External Drive**: Flashdisk, Hard Disk External
4. **Network Storage**: NAS, File Server
5. **Multiple Locations**: Simpan di 2-3 lokasi berbeda

### Naming Convention:
```
backup_20260222_184530.db          → Backup manual
auto_backup_before_restore_...db   → Backup otomatis sebelum restore
```

### Retention Policy:
- Simpan backup harian: 7 hari terakhir
- Simpan backup mingguan: 4 minggu terakhir
- Simpan backup bulanan: 12 bulan terakhir
- Simpan backup akhir periode: Permanent

---

## 6. TROUBLESHOOTING

### Backup Gagal Dibuat
**Penyebab:**
- Disk space penuh
- Permission error
- Database sedang digunakan

**Solusi:**
- Cek disk space
- Pastikan folder `backups/` ada dan writable
- Coba lagi saat tidak ada user yang input data

### Restore Gagal
**Penyebab:**
- File backup corrupt
- File bukan format .db
- File size terlalu besar

**Solusi:**
- Pastikan file backup valid
- Cek file extension (.db)
- Cek file size (max 50MB)
- Gunakan backup yang lebih baru

### File Backup Tidak Muncul
**Penyebab:**
- Folder `backups/` tidak ada
- Permission error

**Solusi:**
- Buat folder `backups/` manual
- Set permission folder

---

## 7. MANUAL BACKUP (Alternative)

Jika fitur backup tidak bisa digunakan, bisa backup manual:

### Windows:
```bash
# Masuk ke folder aplikasi
cd C:\nginx\html\pkgyppk\penilaian_kinerja_360

# Copy database
copy instance\penilaian_360.db backups\backup_manual_20260222.db
```

### Linux/Mac:
```bash
# Masuk ke folder aplikasi
cd /path/to/penilaian_kinerja_360

# Copy database
cp instance/penilaian_360.db backups/backup_manual_20260222.db
```

---

## 8. RESTORE MANUAL (Alternative)

Jika fitur restore tidak bisa digunakan:

### Windows:
```bash
# Stop aplikasi terlebih dahulu
# Ctrl+C di terminal yang menjalankan aplikasi

# Backup database saat ini
copy instance\penilaian_360.db backups\backup_before_manual_restore.db

# Copy file backup ke database
copy backups\backup_20260222_184530.db instance\penilaian_360.db

# Jalankan aplikasi lagi
python app.py
```

---

## 9. SECURITY

### Proteksi Backup:
- Jangan share file backup ke orang yang tidak berwenang
- Encrypt file backup jika disimpan di cloud
- Password protect folder backup
- Gunakan HTTPS saat transfer backup

### Access Control:
- Hanya admin yang bisa akses fitur backup/restore
- Log semua aktivitas backup/restore
- Audit trail untuk compliance

---

## 10. MONITORING

### Cek Backup Berkala:
- Verifikasi backup dibuat sesuai jadwal
- Cek ukuran file backup (harus wajar)
- Test restore di environment testing
- Dokumentasikan setiap backup

### Metrics:
- Jumlah backup: Minimal 3 backup terbaru
- Ukuran backup: Harus konsisten (tidak tiba-tiba besar/kecil)
- Frekuensi backup: Sesuai jadwal
- Success rate: 100%

---

## 11. DISASTER RECOVERY PLAN

### Skenario 1: Database Corrupt
1. Stop aplikasi
2. Restore dari backup terakhir
3. Verifikasi data
4. Jalankan aplikasi
5. Inform user

### Skenario 2: Data Loss
1. Identifikasi kapan data hilang
2. Cari backup sebelum data hilang
3. Restore backup tersebut
4. Re-input data yang hilang (jika ada)
5. Buat backup baru

### Skenario 3: Server Crash
1. Setup server baru
2. Install aplikasi
3. Copy backup terbaru
4. Restore database
5. Test aplikasi
6. Go live

---

## 12. FAQ

**Q: Berapa lama proses backup?**
A: Biasanya < 1 detik untuk database kecil (<10MB)

**Q: Apakah backup bisa dilakukan saat ada user online?**
A: Ya, tapi lebih baik saat tidak ada yang input data

**Q: Berapa banyak backup yang harus disimpan?**
A: Minimal 3-5 backup terbaru, plus backup akhir periode

**Q: Apakah bisa auto backup?**
A: Saat ini manual, tapi bisa dijadwalkan dengan Task Scheduler (Windows) atau Cron (Linux)

**Q: Apakah backup terenkripsi?**
A: Tidak, file backup plain SQLite. Encrypt manual jika perlu

**Q: Bisa restore ke server lain?**
A: Ya, copy file backup ke server lain dan restore

---

## KESIMPULAN

Fitur Backup & Restore memberikan:
- ✅ Keamanan data
- ✅ Disaster recovery
- ✅ Rollback capability
- ✅ Data migration
- ✅ Peace of mind

**INGAT:** Backup adalah insurance untuk data Anda. Lakukan secara berkala!
