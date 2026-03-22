# Field Baru di Tabel User

## ✅ Status: BERHASIL DITAMBAHKAN

Tanggal: 7 Maret 2026

---

## 📊 Field yang Ditambahkan:

### **Data Pribadi:**
1. **tempat_lahir** (VARCHAR 100) - Tempat lahir pegawai
2. **tgl_lahir** (DATE) - Tanggal lahir pegawai
3. **jenis_kelamin** (VARCHAR 10) - Jenis kelamin (L/P)
4. **nip** (VARCHAR 50, UNIQUE) - Nomor Induk Pegawai
5. **alamat** (TEXT) - Alamat lengkap pegawai
6. **email** (VARCHAR 100) - Email pegawai
7. **no_handphone** (VARCHAR 20) - Nomor handphone pegawai

### **Data Kepegawaian:**
8. **status_kepegawaian** (VARCHAR 50) - Status (Tetap/Kontrak/Honorer)
9. **pendidikan** (VARCHAR 100) - Pendidikan terakhir
10. **pangkat_lama** (VARCHAR 100) - Pangkat lama
11. **golongan_lama** (VARCHAR 50) - Golongan lama
12. **tmt_lama** (DATE) - TMT (Terhitung Mulai Tanggal) lama
13. **masa_kerja_gol** (VARCHAR 50) - Masa kerja golongan
14. **gaji_pokok** (DECIMAL 15,2) - Gaji pokok
15. **instansi_induk** (VARCHAR 200) - Instansi induk

---

## ✅ Yang Sudah Dilakukan:

1. ✅ **Database Migration** - Field sudah ditambahkan ke tabel `user` di MySQL
2. ✅ **Model Update** - Class `User` di `app.py` sudah diupdate
3. ⚠️ **Form Kelola Pegawai** - Belum diupdate (perlu manual)
4. ⚠️ **Template Tampilan** - Belum diupdate (perlu manual)

---

## 📝 Yang Perlu Dilakukan Selanjutnya:

### **1. Update Form Kelola Pegawai**
File: `templates/admin/kelola_pegawai.html`

Tambahkan input field untuk:
- Tempat Lahir
- Tanggal Lahir
- Jenis Kelamin (Radio: L/P)
- NIP
- Alamat (Textarea)
- Email
- No. Handphone
- Status Kepegawaian (Select: Tetap/Kontrak/Honorer)
- Pendidikan
- Pangkat Lama
- Golongan Lama
- TMT Lama
- Masa Kerja Golongan
- Gaji Pokok
- Instansi Induk

### **2. Update Route `/add-pegawai` dan `/edit-pegawai`**
File: `app.py`

Tambahkan handling untuk field baru:
```python
tempat_lahir = request.form.get('tempat_lahir', '')
tgl_lahir = request.form.get('tgl_lahir', '')
# ... dst
```

### **3. Update Tampilan Detail Pegawai** (Opsional)
Jika ingin menampilkan field baru di:
- Dashboard
- Laporan
- Detail Penilaian

---

## 🔍 Cara Cek di phpMyAdmin:

1. Buka phpMyAdmin: http://localhost:8080
2. Login: root / root
3. Pilih database: `penilaian_360`
4. Klik tabel: `user`
5. Klik tab: `Structure`
6. Lihat kolom baru yang sudah ditambahkan

---

## 🚀 Cara Menggunakan Field Baru:

### **Di Python/Flask:**
```python
# Membuat user baru dengan field lengkap
user = User(
    nama="John Doe",
    username="johndoe",
    password_hash=generate_password_hash("password"),
    unit_kerja="IT",
    jabatan="Staff",
    role="pegawai",
    
    # Field baru
    tempat_lahir="Jakarta",
    tgl_lahir=datetime(1990, 1, 1).date(),
    jenis_kelamin="L",
    nip="123456789",
    alamat="Jl. Contoh No. 123",
    email="john@example.com",
    no_handphone="08123456789",
    status_kepegawaian="Tetap",
    pendidikan="S1 Teknik Informatika",
    pangkat_lama="Penata",
    golongan_lama="III/c",
    tmt_lama=datetime(2020, 1, 1).date(),
    masa_kerja_gol="3 tahun",
    gaji_pokok=5000000,
    instansi_induk="YPPK"
)
db.session.add(user)
db.session.commit()
```

### **Di Template HTML:**
```html
<p>NIP: {{ user.nip }}</p>
<p>Email: {{ user.email }}</p>
<p>No. HP: {{ user.no_handphone }}</p>
<p>Tempat, Tanggal Lahir: {{ user.tempat_lahir }}, {{ user.tgl_lahir }}</p>
<p>Jenis Kelamin: {{ user.jenis_kelamin }}</p>
<p>Alamat: {{ user.alamat }}</p>
<p>Status: {{ user.status_kepegawaian }}</p>
<p>Pendidikan: {{ user.pendidikan }}</p>
<p>Pangkat/Gol: {{ user.pangkat_lama }} / {{ user.golongan_lama }}</p>
<p>Gaji Pokok: Rp {{ "{:,.0f}".format(user.gaji_pokok) if user.gaji_pokok else '-' }}</p>
```

---

## ⚠️ Catatan Penting:

1. **Semua field baru bersifat OPSIONAL** (nullable=True)
2. **NIP bersifat UNIQUE** - Tidak boleh ada duplikat
3. **Data lama tidak terpengaruh** - Field baru akan NULL untuk data existing
4. **Aplikasi tetap berjalan normal** - Field baru tidak wajib diisi
5. **Perlu restart aplikasi** - Agar model baru ter-load

---

## 🔄 Restart Aplikasi:

```bash
# Stop aplikasi yang sedang running (Ctrl+C)
# Kemudian jalankan lagi:
cd penilaian_kinerja_360
python app.py
```

Atau gunakan:
```bash
restart.bat
```

---

## 📞 Troubleshooting:

### Error: "Unknown column"
- Pastikan migration sudah dijalankan
- Cek di phpMyAdmin apakah kolom sudah ada

### Error: "Duplicate entry for key 'nip'"
- NIP harus unique
- Pastikan tidak ada NIP yang sama

### Field tidak muncul di form
- Update template `kelola_pegawai.html`
- Update route `/add-pegawai` dan `/edit-pegawai`

---

Selamat! Field baru sudah berhasil ditambahkan ke sistem. 🎉
