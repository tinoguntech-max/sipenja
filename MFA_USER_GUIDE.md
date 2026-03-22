# Panduan MFA (Multi-Factor Authentication) untuk User

## Apa itu MFA?

MFA (Multi-Factor Authentication) atau 2FA (Two-Factor Authentication) adalah fitur keamanan yang menambahkan lapisan perlindungan ekstra untuk akun Anda. Selain password, Anda juga perlu memasukkan kode 6 digit dari aplikasi authenticator di smartphone.

---

## Mengapa Perlu MFA?

✅ **Melindungi dari pencurian password** - Meskipun password Anda bocor, akun tetap aman  
✅ **Mencegah akses tidak sah** - Hanya Anda yang punya akses ke kode MFA  
✅ **Standar keamanan modern** - Digunakan oleh Google, Facebook, Bank, dll  
✅ **Mudah digunakan** - Hanya perlu smartphone  

---

## Cara Mengaktifkan MFA

### Langkah 1: Install Aplikasi Authenticator

Download salah satu aplikasi berikut di smartphone Anda:

**Android:**
- Google Authenticator (Recommended)
- Microsoft Authenticator
- Authy

**iOS:**
- Google Authenticator (Recommended)
- Microsoft Authenticator
- Authy

**Link Download:**
- Google Authenticator: [Android](https://play.google.com/store/apps/details?id=com.google.android.apps.authenticator2) | [iOS](https://apps.apple.com/app/google-authenticator/id388497605)

### Langkah 2: Aktifkan MFA di Aplikasi

1. Login ke aplikasi Penilaian Kinerja 360°
2. Klik menu **AKUN → Pengaturan**
3. Scroll ke bagian **"Multi-Factor Authentication (MFA)"**
4. Klik tombol **"Aktifkan MFA"**

### Langkah 3: Scan QR Code

1. Buka aplikasi Google Authenticator di smartphone
2. Tap tombol **"+"** atau **"Add account"**
3. Pilih **"Scan a QR code"**
4. Arahkan kamera ke QR code di layar komputer
5. Akun akan otomatis ditambahkan

**Tidak bisa scan QR code?**
- Pilih **"Enter a setup key"** di aplikasi
- Masukkan kode yang ditampilkan di layar
- Pilih "Time based"
- Tap "Add"

### Langkah 4: Verifikasi

1. Lihat kode 6 digit di aplikasi authenticator
2. Masukkan kode tersebut di form verifikasi
3. Klik **"Verifikasi & Aktifkan MFA"**
4. Selesai! MFA sudah aktif ✓

---

## Cara Login dengan MFA

### Login Normal (Tanpa MFA)
1. Masukkan username
2. Masukkan password
3. Klik Login → Selesai ✓

### Login dengan MFA (Setelah Aktif)
1. Masukkan username
2. Masukkan password
3. Klik Login
4. **Halaman baru muncul** → Masukkan kode MFA
5. Buka aplikasi authenticator di smartphone
6. Lihat kode 6 digit (berubah setiap 30 detik)
7. Masukkan kode tersebut
8. Klik "Verifikasi & Login" → Selesai ✓

---

## Tips Penggunaan MFA

### ✅ DO (Lakukan)

1. **Simpan Backup Code**
   - Screenshot QR code atau catat kode manual
   - Simpan di tempat aman (password manager, brankas)
   - Gunakan jika smartphone hilang

2. **Gunakan Multiple Devices**
   - Tambahkan akun ke tablet atau smartphone kedua
   - Scan QR code yang sama di multiple devices
   - Backup jika smartphone utama hilang

3. **Sync Waktu Smartphone**
   - Enable "Automatic date & time"
   - Pastikan timezone benar
   - Kode MFA bergantung pada waktu yang akurat

4. **Gunakan Authy (Optional)**
   - Support cloud backup
   - Sync across devices
   - Easier recovery

### ❌ DON'T (Jangan)

1. **Jangan Share Kode MFA**
   - Kode MFA sama pentingnya dengan password
   - Jangan berikan ke siapapun
   - Admin tidak akan pernah minta kode MFA

2. **Jangan Hapus Akun dari Authenticator**
   - Jika tidak sengaja terhapus, hubungi admin
   - Tidak bisa login tanpa kode MFA
   - Perlu reset oleh admin

3. **Jangan Gunakan Screenshot Lama**
   - Kode berubah setiap 30 detik
   - Screenshot lama tidak valid
   - Selalu gunakan kode terbaru

---

## Troubleshooting

### Problem: "Kode MFA salah" terus menerus

**Solusi:**
1. Pastikan waktu smartphone sudah benar
   - Settings → Date & Time
   - Enable "Automatic date & time"
   - Enable "Automatic timezone"

2. Tunggu kode baru
   - Kode berubah setiap 30 detik
   - Jangan gunakan kode yang hampir expired
   - Tunggu kode baru muncul

3. Check timezone
   - Pastikan timezone sama dengan server
   - Indonesia: WIB (GMT+7), WITA (GMT+8), WIT (GMT+9)

### Problem: Smartphone hilang / rusak

**Solusi:**
1. Gunakan backup device (jika ada)
2. Gunakan backup code (jika disimpan)
3. Hubungi admin untuk reset MFA
   - Email: admin@yppk.org
   - Telepon: (0967) xxx-xxxx
   - Perlu verifikasi identitas

### Problem: QR code tidak muncul

**Solusi:**
1. Refresh halaman (F5)
2. Clear browser cache
3. Gunakan browser lain (Chrome, Firefox)
4. Gunakan manual entry code

### Problem: Aplikasi authenticator tidak bisa scan

**Solusi:**
1. Pastikan kamera smartphone berfungsi
2. Beri izin akses kamera ke aplikasi
3. Pastikan QR code terlihat jelas di layar
4. Gunakan manual entry code sebagai alternatif

---

## Cara Menonaktifkan MFA

**Perhatian:** Menonaktifkan MFA akan mengurangi keamanan akun Anda!

### Langkah-langkah:

1. Login ke aplikasi (dengan MFA)
2. Buka **AKUN → Pengaturan**
3. Scroll ke bagian **"Multi-Factor Authentication"**
4. Klik tombol **"Nonaktifkan MFA"**
5. Masukkan **password** Anda
6. Masukkan **kode MFA** terakhir dari aplikasi
7. Klik **"Nonaktifkan MFA"**
8. MFA dinonaktifkan ✓

**Catatan:** Anda perlu password DAN kode MFA untuk menonaktifkan. Ini mencegah orang lain menonaktifkan MFA Anda.

---

## FAQ (Pertanyaan Umum)

### Q: Apakah MFA wajib?
**A:** Tidak wajib, tapi sangat direkomendasikan untuk keamanan akun Anda.

### Q: Apakah MFA gratis?
**A:** Ya, aplikasi authenticator gratis dan tidak perlu internet saat generate kode.

### Q: Apakah perlu internet untuk kode MFA?
**A:** Tidak. Kode di-generate offline di smartphone. Hanya perlu waktu yang akurat.

### Q: Berapa lama kode MFA valid?
**A:** 30 detik. Setelah itu kode baru akan muncul.

### Q: Bisa pakai SMS untuk MFA?
**A:** Saat ini hanya support aplikasi authenticator (TOTP). SMS tidak tersedia.

### Q: Bisa login tanpa smartphone?
**A:** Tidak, jika MFA aktif. Anda perlu smartphone dengan aplikasi authenticator.

### Q: Bagaimana jika lupa password?
**A:** Hubungi admin untuk reset password. MFA tidak bisa bypass password.

### Q: Bisa pakai fingerprint/face ID?
**A:** Tergantung aplikasi authenticator. Google Authenticator support biometric lock.

### Q: Apakah aman?
**A:** Ya, MFA menggunakan standar TOTP (RFC 6238) yang digunakan oleh Google, Facebook, dll.

### Q: Bisa pakai di multiple devices?
**A:** Ya, scan QR code yang sama di multiple devices atau gunakan Authy dengan cloud sync.

---

## Rekomendasi Aplikasi Authenticator

### 🥇 Google Authenticator (Recommended)
- ✅ Gratis
- ✅ Simple & mudah digunakan
- ✅ Support Android & iOS
- ✅ Trusted by Google
- ❌ No cloud backup (manual backup only)

### 🥈 Microsoft Authenticator
- ✅ Gratis
- ✅ Cloud backup
- ✅ Support Android & iOS
- ✅ Biometric lock
- ✅ Trusted by Microsoft

### 🥉 Authy
- ✅ Gratis
- ✅ Cloud backup & sync
- ✅ Multi-device support
- ✅ Desktop app available
- ✅ Encrypted backups

---

## Kontak Support

### Butuh Bantuan?

**Email:** admin@yppk.org  
**Telepon:** (0967) xxx-xxxx  
**Jam Kerja:** Senin-Jumat, 08:00-17:00 WITA

### Untuk Reset MFA:
1. Hubungi admin via email/telepon
2. Siapkan identitas (NIK, nama lengkap)
3. Jelaskan masalah (smartphone hilang, dll)
4. Admin akan reset MFA Anda
5. Setup MFA ulang setelah reset

---

## Checklist Setup MFA

- [ ] Install aplikasi authenticator (Google Authenticator)
- [ ] Login ke aplikasi Penilaian Kinerja 360°
- [ ] Buka AKUN → Pengaturan
- [ ] Klik "Aktifkan MFA"
- [ ] Scan QR code dengan aplikasi
- [ ] Masukkan kode verifikasi
- [ ] MFA aktif ✓
- [ ] Simpan backup code di tempat aman
- [ ] Test login dengan MFA
- [ ] (Optional) Setup di device kedua

---

## Video Tutorial

**Coming Soon:** Video tutorial setup MFA akan tersedia di:
- YouTube channel YPPK
- Portal internal YPPK
- Halaman panduan aplikasi

---

**Terakhir diupdate:** 22 Februari 2026  
**Versi:** 1.0  
**Kontak:** admin@yppk.org
