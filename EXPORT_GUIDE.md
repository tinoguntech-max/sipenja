# Panduan Export Laporan

## Fitur Export yang Tersedia

Sistem Penilaian Kinerja 360° menyediakan tiga jenis export laporan:

### 1. Export Excel (Admin/Operator)
- **Lokasi**: Halaman Laporan (`http://localhost:5001/laporan`)
- **Tombol**: "Excel" (hijau) di bagian atas tabel
- **Akses**: Hanya Admin dan Operator
- **Konten**:
  - Daftar semua pegawai dengan penilaian mereka
  - Kolom: No, Nama Pegawai, Jabatan, Unit Kerja, Rata-rata Nilai, Jumlah Penilaian, Status
  - Format: File .xlsx dengan styling profesional
  - Header berwarna biru dengan teks putih
  - Border pada semua cell
  - Lebar kolom otomatis disesuaikan

### 2. Export PDF Keseluruhan (Admin/Operator)
- **Lokasi**: Halaman Laporan (`http://localhost:5001/laporan`)
- **Tombol**: "PDF" (merah) di bagian atas tabel
- **Akses**: Hanya Admin dan Operator
- **Konten**:
  - Daftar semua pegawai dalam format tabel
  - Orientasi landscape untuk tampilan lebih lebar
  - Ringkasan statistik (Total Pegawai, Rata-rata Keseluruhan)
  - Format profesional dengan header berwarna

### 3. Export PDF Individual
- **Lokasi**: Halaman Laporan (`http://localhost:5001/laporan`)
- **Tombol**: Icon download di kolom "Aksi" untuk setiap pegawai
- **Akses**: 
  - Admin/Operator: Bisa export semua pegawai
  - Pegawai: Hanya bisa export data diri sendiri
- **Konten**:
  - Informasi pegawai (Nama, Jabatan, Unit Kerja)
  - Rata-rata keseluruhan dan total penilaian
  - Breakdown per jenis penilai (Atasan, Rekan, Bawahan, Diri Sendiri)
  - Breakdown per kriteria penilaian
  - Format portrait dengan layout detail

## Cara Menggunakan

### Export Excel/PDF Keseluruhan (Admin/Operator)
1. Login sebagai Admin atau Operator
2. Buka menu "Laporan"
3. Klik tombol "Excel" atau "PDF" di bagian atas tabel
4. File akan otomatis terdownload

### Export PDF Individual
1. Login ke sistem
2. Buka menu "Laporan"
3. Untuk Admin/Operator: Klik icon download pada baris pegawai yang ingin di-export
4. Untuk Pegawai: Klik tombol "Download PDF" di bagian atas (hanya muncul untuk data sendiri)
5. File akan otomatis terdownload

## Format File

### Excel (.xlsx)
- Nama file: `Laporan_Penilaian_[Nama_Periode].xlsx`
- Contoh: `Laporan_Penilaian_Semester_1_2024.xlsx`

### PDF Keseluruhan
- Nama file: `Laporan_Penilaian_[Nama_Periode].pdf`
- Contoh: `Laporan_Penilaian_Semester_1_2024.pdf`

### PDF Individual
- Nama file: `Laporan_[Nama_Pegawai]_[Nama_Periode].pdf`
- Contoh: `Laporan_Evan_Semester_1_2024.pdf`

## Troubleshooting

### Export tidak berfungsi
1. Pastikan ada periode penilaian yang aktif
2. Pastikan Anda sudah login dengan role yang sesuai
3. Pastikan ada data penilaian yang tersedia
4. Cek console browser untuk error (F12)

### File tidak terdownload
1. Cek pengaturan browser untuk download
2. Pastikan tidak ada popup blocker yang aktif
3. Coba browser lain jika masalah berlanjut

### Data tidak lengkap di export
1. Pastikan periode penilaian sudah selesai
2. Pastikan semua penilaian sudah diinput
3. Refresh halaman dan coba lagi

## Teknologi yang Digunakan

- **Excel**: Library `openpyxl` untuk generate file .xlsx
- **PDF**: Library `reportlab` untuk generate file PDF
- **Styling**: Custom styling untuk tampilan profesional
- **Security**: Authorization check untuk memastikan hanya user yang berhak bisa export

## Catatan Penting

1. Export hanya tersedia jika ada periode penilaian yang aktif
2. Pegawai hanya bisa export data diri sendiri
3. Admin dan Operator bisa export semua data
4. File export menggunakan data real-time dari database
5. Tidak ada batasan jumlah export yang bisa dilakukan
