# 📋 Panduan Penggunaan Aplikasi Penilaian Kinerja 360° YPPK

## 🚀 Cara Menjalankan Aplikasi

### Metode 1: Otomatis (Recommended)
```bash
# Double-click file ini:
start_penilaian_360.bat
```

### Metode 2: Manual
```bash
# 1. Buka Command Prompt di folder aplikasi
# 2. Install dependencies
pip install -r requirements.txt

# 3. Inisialisasi database
python init_data.py

# 4. Jalankan aplikasi
python app.py
```

## 🌐 Akses Aplikasi

**URL**: http://localhost:5001

## 🔑 Login Credentials

| Role | Username | Password | Deskripsi |
|------|----------|----------|-----------|
| Admin | `admin` | `admin123` | Akses penuh sistem |
| Pegawai | `bayun` | `bayun123` | Kepala Bagian |
| Pegawai | `evan` | `evan123` | Guru |
| Pegawai | `yunba` | `yunba123` | Staff/Pegawai |

## 📊 Fitur Utama

### 👤 Untuk Pegawai

#### 1. Dashboard
- Statistik penilaian pribadi
- Informasi periode aktif
- Aksi cepat (beri penilaian, lihat hasil)

#### 2. Beri Penilaian
- Pilih pegawai yang akan dinilai
- Tentukan jenis penilaian (Atasan/Rekan/Bawahan/Diri Sendiri)
- Isi penilaian berdasarkan kriteria:
  - **Kompetensi**: Penguasaan bidang, kemampuan teknis, analisis
  - **Kinerja**: Kualitas, kuantitas, ketepatan waktu, efisiensi
  - **Sikap**: Disiplin, kerjasama, inisiatif, komunikasi, integritas

#### 3. Penilaian Saya
- Lihat hasil penilaian dari berbagai penilai
- Grafik performa per kategori
- Detail penilaian dengan komentar

#### 4. Laporan
- Laporan komprehensif semua pegawai
- Filter berdasarkan unit kerja dan jabatan
- Grafik distribusi nilai

### 👨‍💼 Untuk Admin

#### 1. Kelola Pegawai
- Tambah/edit/hapus data pegawai
- Atur role dan jabatan
- Kelola struktur organisasi

#### 2. Kelola Periode
- Buat periode penilaian baru
- Atur tanggal mulai dan selesai
- Aktivasi/deaktivasi periode

#### 3. Kelola Kriteria
- Tambah/edit kriteria penilaian
- Atur bobot penilaian
- Kategorisasi kriteria

## 🎯 Metode Penilaian 360°

### Jenis Penilai:
1. **Penilaian Atasan** - Evaluasi dari supervisor langsung
2. **Penilaian Rekan** - Evaluasi dari rekan kerja setingkat
3. **Penilaian Bawahan** - Evaluasi dari staff yang dipimpin
4. **Penilaian Diri** - Self-assessment pegawai

### Skala Penilaian:
- **5 = Sangat Baik** - Melebihi ekspektasi
- **4 = Baik** - Memenuhi ekspektasi
- **3 = Cukup** - Memenuhi standar minimum
- **2 = Kurang** - Di bawah standar
- **1 = Sangat Kurang** - Jauh di bawah standar

## 📈 Cara Menggunakan

### Langkah 1: Login
1. Buka http://localhost:5001
2. Masukkan username dan password
3. Klik "Login"

### Langkah 2: Memberikan Penilaian
1. Klik menu "Beri Penilaian"
2. Pilih pegawai yang akan dinilai
3. Pilih jenis penilaian
4. Isi nilai untuk setiap kriteria (1-5)
5. Tambahkan komentar (opsional)
6. Klik "Simpan Penilaian"

### Langkah 3: Melihat Hasil
1. Klik menu "Penilaian Saya"
2. Lihat grafik dan statistik
3. Review detail penilaian per kriteria

### Langkah 4: Analisis Laporan
1. Klik menu "Laporan"
2. Gunakan filter untuk menyaring data
3. Analisis performa tim/organisasi

## 🔧 Troubleshooting

### Masalah Umum:

**1. Port sudah digunakan**
```
Error: Address already in use
Solusi: Ganti port di app.py atau hentikan aplikasi lain
```

**2. Database error**
```
Solusi: Jalankan ulang init_data.py
python init_data.py
```

**3. Template not found**
```
Solusi: Pastikan semua file template ada di folder templates/
```

### Reset Database:
```bash
# Hapus file database
del penilaian_360.db

# Inisialisasi ulang
python init_data.py
```

## 📞 Support

Untuk bantuan teknis:
- Cek file README.md untuk detail teknis
- Review kode di app.py untuk customization
- Hubungi tim IT YPPK

---
**Aplikasi Penilaian Kinerja 360° YPPK v1.0**  
*Sistem evaluasi kinerja yang komprehensif dan objektif*