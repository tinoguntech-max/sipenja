# ALUR KERJA SISTEM PENILAIAN KINERJA 360° YPPK

## 1. ALUR UMUM SISTEM

```
┌─────────────────────────────────────────────────────────────────┐
│                         LOGIN SISTEM                             │
│                    (Username & Password)                         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │  Cek Role User       │
              └──────────┬───────────┘
                         │
         ┌───────────────┴───────────────┐
         │                               │
         ▼                               ▼
┌────────────────┐              ┌────────────────┐
│  ROLE: ADMIN   │              │ ROLE: PEGAWAI  │
└────────┬───────┘              └────────┬───────┘
         │                               │
         │                               │
         ▼                               ▼
┌─────────────────────────┐    ┌─────────────────────────┐
│   DASHBOARD ADMIN       │    │   DASHBOARD PEGAWAI     │
│   - Kelola Master Data  │    │   - Lihat Penilaian     │
│   - Kelola Periode      │    │   - Beri Penilaian      │
│   - Kelola Kriteria     │    │   - Lihat Laporan       │
│   - Lihat Laporan       │    └─────────────────────────┘
└─────────────────────────┘
```

---

## 2. ALUR KERJA ADMIN

### A. Setup Awal Sistem

```
┌──────────────────────┐
│  1. LOGIN ADMIN      │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────────────────────────────────────┐
│  2. KELOLA MASTER DATA                               │
│     ┌────────────────────────────────────────┐       │
│     │  a. Kelola Unit Kerja                  │       │
│     │     - Tambah unit kerja baru           │       │
│     │     - Edit unit kerja                  │       │
│     │     - Hapus unit kerja (jika tidak     │       │
│     │       digunakan)                       │       │
│     └────────────────────────────────────────┘       │
│                                                       │
│     ┌────────────────────────────────────────┐       │
│     │  b. Kelola Jabatan                     │       │
│     │     - Tambah jabatan baru              │       │
│     │     - Edit jabatan                     │       │
│     │     - Hapus jabatan (jika tidak        │       │
│     │       digunakan)                       │       │
│     └────────────────────────────────────────┘       │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│  3. KELOLA PEGAWAI                                   │
│     - Tambah pegawai baru                            │
│     - Edit data pegawai                              │
│     - Hapus pegawai (jika belum ada penilaian)       │
│     - Set role (Admin/Pegawai)                       │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│  4. KELOLA KRITERIA PENILAIAN                        │
│     - Tambah kriteria baru                           │
│     - Edit kriteria                                  │
│     - Hapus kriteria (jika belum digunakan)          │
│     - Set bobot & kategori                           │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│  5. KELOLA PERIODE PENILAIAN                         │
│     - Buat periode baru                              │
│     - Set tanggal mulai & selesai                    │
│     - Aktifkan periode                               │
│     - Tutup periode (set status selesai)             │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│  6. MONITORING & LAPORAN                             │
│     - Lihat progress penilaian                       │
│     - Export laporan (Excel/PDF)                     │
│     - Analisis hasil penilaian                       │
└──────────────────────────────────────────────────────┘
```

---

## 3. ALUR KERJA PEGAWAI (PENILAIAN 360°)

### A. Proses Penilaian

```
┌──────────────────────┐
│  1. LOGIN PEGAWAI    │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────────────────────────────────────┐
│  2. DASHBOARD                                        │
│     - Lihat periode aktif                            │
│     - Lihat statistik penilaian                      │
│     - Akses menu penilaian                           │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│  3. BERI PENILAIAN                                   │
│                                                       │
│     ┌─────────────────────────────────────┐          │
│     │  PILIH JENIS PENILAIAN:             │          │
│     │                                     │          │
│     │  ┌───────────────────────────────┐ │          │
│     │  │ A. PENILAIAN ATASAN           │ │          │
│     │  │    - Pilih bawahan            │ │          │
│     │  │    - Isi nilai per kriteria   │ │          │
│     │  │    - Beri komentar            │ │          │
│     │  │    - Submit                   │ │          │
│     │  └───────────────────────────────┘ │          │
│     │                                     │          │
│     │  ┌───────────────────────────────┐ │          │
│     │  │ B. PENILAIAN REKAN            │ │          │
│     │  │    - Pilih rekan setingkat    │ │          │
│     │  │    - Isi nilai per kriteria   │ │          │
│     │  │    - Beri komentar            │ │          │
│     │  │    - Submit                   │ │          │
│     │  └───────────────────────────────┘ │          │
│     │                                     │          │
│     │  ┌───────────────────────────────┐ │          │
│     │  │ C. PENILAIAN BAWAHAN          │ │          │
│     │  │    - Pilih atasan             │ │          │
│     │  │    - Isi nilai per kriteria   │ │          │
│     │  │    - Beri komentar            │ │          │
│     │  │    - Submit                   │ │          │
│     │  └───────────────────────────────┘ │          │
│     │                                     │          │
│     │  ┌───────────────────────────────┐ │          │
│     │  │ D. PENILAIAN DIRI SENDIRI     │ │          │
│     │  │    - Evaluasi diri sendiri    │ │          │
│     │  │    - Isi nilai per kriteria   │ │          │
│     │  │    - Beri komentar            │ │          │
│     │  │    - Submit                   │ │          │
│     │  └───────────────────────────────┘ │          │
│     └─────────────────────────────────────┘          │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│  4. LIHAT RIWAYAT PENILAIAN                          │
│     - Lihat penilaian yang sudah diberikan           │
│     - Lihat detail per penilaian                     │
│     - Filter berdasarkan jenis penilai               │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│  5. PENILAIAN SAYA                                   │
│     - Lihat penilaian yang diterima                  │
│     - Lihat rata-rata nilai                          │
│     - Lihat breakdown per kriteria                   │
│     - Lihat komentar dari penilai                    │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│  6. LAPORAN                                          │
│     - Lihat laporan keseluruhan                      │
│     - Lihat grafik performa                          │
│     - Export laporan pribadi                         │
└──────────────────────────────────────────────────────┘
```

---

## 4. ALUR DATA PENILAIAN 360°

```
                    ┌─────────────────┐
                    │   PEGAWAI A     │
                    │  (Yang Dinilai) │
                    └────────┬────────┘
                             │
                             │ Menerima Penilaian dari 4 Perspektif
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│  PENILAIAN    │    │  PENILAIAN    │    │  PENILAIAN    │
│   ATASAN      │    │    REKAN      │    │   BAWAHAN     │
│               │    │               │    │               │
│ (Supervisor)  │    │ (Peer/Kolega) │    │ (Subordinate) │
└───────────────┘    └───────────────┘    └───────────────┘
        │                    │                    │
        └────────────────────┼────────────────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  PENILAIAN      │
                    │  DIRI SENDIRI   │
                    │                 │
                    │ (Self-Assess)   │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  AGREGASI DATA  │
                    │                 │
                    │  - Rata-rata    │
                    │  - Per Kriteria │
                    │  - Per Penilai  │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  HASIL AKHIR    │
                    │  PENILAIAN 360° │
                    │                 │
                    │  - Skor Total   │
                    │  - Analisis     │
                    │  - Rekomendasi  │
                    └─────────────────┘
```

---

## 5. FLOW CHART SISTEM LENGKAP

```
START
  │
  ▼
┌─────────────────┐
│  Akses Sistem   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐      ┌──────────────┐
│  Login Page     │─────▶│  Validasi    │
└────────┬────────┘      │  Username &  │
         │               │  Password    │
         │               └──────┬───────┘
         │                      │
         │                      ▼
         │               ┌──────────────┐
         │               │  Valid?      │
         │               └──┬───────┬───┘
         │                  │       │
         │              NO  │       │ YES
         │                  │       │
         │                  ▼       ▼
         │            ┌─────────┐  ┌──────────────┐
         │            │ Error   │  │ Set Session  │
         │            │ Message │  │ - user_id    │
         │            └────┬────┘  │ - nama       │
         │                 │       │ - role       │
         │                 │       └──────┬───────┘
         │                 │              │
         └─────────────────┘              ▼
                                   ┌──────────────┐
                                   │ Cek Role     │
                                   └──┬───────┬───┘
                                      │       │
                              ADMIN   │       │ PEGAWAI
                                      │       │
                                      ▼       ▼
                            ┌──────────────┐ ┌──────────────┐
                            │  Dashboard   │ │  Dashboard   │
                            │  Admin       │ │  Pegawai     │
                            └──────┬───────┘ └──────┬───────┘
                                   │                │
                    ┌──────────────┼────────────────┤
                    │              │                │
                    ▼              ▼                ▼
            ┌──────────────┐ ┌──────────┐  ┌──────────────┐
            │ Kelola       │ │ Kelola   │  │ Beri         │
            │ Master Data  │ │ Periode  │  │ Penilaian    │
            └──────────────┘ └──────────┘  └──────────────┘
                    │              │                │
                    │              │                │
                    ▼              ▼                ▼
            ┌──────────────┐ ┌──────────┐  ┌──────────────┐
            │ Kelola       │ │ Kelola   │  │ Penilaian    │
            │ Pegawai      │ │ Kriteria │  │ Saya         │
            └──────────────┘ └──────────┘  └──────────────┘
                    │              │                │
                    └──────────────┼────────────────┘
                                   │
                                   ▼
                            ┌──────────────┐
                            │   Laporan    │
                            │   & Export   │
                            └──────┬───────┘
                                   │
                                   ▼
                            ┌──────────────┐
                            │   Logout     │
                            └──────────────┘
                                   │
                                   ▼
                                  END
```

---

## 6. DATABASE SCHEMA RELATIONSHIP

```
┌─────────────────┐
│     User        │
│─────────────────│
│ id (PK)         │◄────────┐
│ nama            │         │
│ username        │         │
│ password_hash   │         │
│ unit_kerja      │         │
│ jabatan         │         │
│ role            │         │
└─────────────────┘         │
         │                  │
         │                  │
         │                  │
┌────────┴──────────┐       │
│                   │       │
▼                   ▼       │
┌─────────────────┐ ┌─────────────────┐
│ UnitKerja       │ │   Jabatan       │
│─────────────────│ │─────────────────│
│ id (PK)         │ │ id (PK)         │
│ nama_unit       │ │ nama_jabatan    │
│ kode_unit       │ │ level           │
│ aktif           │ │ aktif           │
└─────────────────┘ └─────────────────┘


┌─────────────────────┐
│ PeriodePenilaian    │
│─────────────────────│
│ id (PK)             │◄────────┐
│ nama_periode        │         │
│ tahun               │         │
│ tanggal_mulai       │         │
│ tanggal_selesai     │         │
│ status              │         │
└─────────────────────┘         │
                                │
                                │
┌─────────────────────┐         │
│ KriteriaPenilaian   │         │
│─────────────────────│         │
│ id (PK)             │◄────┐   │
│ nama_kriteria       │     │   │
│ bobot               │     │   │
│ kategori            │     │   │
│ deskripsi           │     │   │
└─────────────────────┘     │   │
                            │   │
                            │   │
┌─────────────────────────────────────┐
│      PenilaianKinerja               │
│─────────────────────────────────────│
│ id (PK)                             │
│ periode_id (FK) ────────────────────┘
│ yang_dinilai_id (FK) ───────────────┐
│ penilai_id (FK) ─────────────────┐  │
│ kriteria_id (FK) ────────────────┘  │
│ nilai (1-5)                         │
│ komentar                            │
│ jenis_penilai                       │
│ (atasan/rekan/bawahan/diri_sendiri) │
│ created_at                          │
└─────────────────────────────────────┘
         │
         └──────────────────────────────┐
                                        │
                                        ▼
                                ┌───────────────┐
                                │     User      │
                                │ (Yang Dinilai │
                                │  & Penilai)   │
                                └───────────────┘
```

---

## 7. FITUR EXPORT LAPORAN

```
┌──────────────────┐
│  Halaman Laporan │
└────────┬─────────┘
         │
         ▼
┌─────────────────────────────────────┐
│  Pilih Format Export:               │
│                                     │
│  ┌─────────────┐  ┌──────────────┐ │
│  │   EXCEL     │  │     PDF      │ │
│  └──────┬──────┘  └──────┬───────┘ │
└─────────┼─────────────────┼─────────┘
          │                 │
          ▼                 ▼
┌──────────────────┐ ┌──────────────────┐
│ Generate Excel   │ │ Generate PDF     │
│                  │ │                  │
│ - Header styled  │ │ - Landscape A4   │
│ - Data tabel     │ │ - Styled table   │
│ - Auto width     │ │ - Charts         │
│ - Border         │ │ - Summary        │
└────────┬─────────┘ └────────┬─────────┘
         │                    │
         ▼                    ▼
┌──────────────────┐ ┌──────────────────┐
│ Download File    │ │ Download File    │
│ .xlsx            │ │ .pdf             │
└──────────────────┘ └──────────────────┘
```

---

## 8. SECURITY & VALIDATION

```
┌─────────────────────────────────────────┐
│         SECURITY LAYERS                 │
├─────────────────────────────────────────┤
│                                         │
│  1. Authentication                      │
│     - Password hashing (Werkzeug)      │
│     - Session management (Flask)       │
│                                         │
│  2. Authorization                       │
│     - Role-based access (Admin/Pegawai)│
│     - Route protection (@login_required)│
│                                         │
│  3. Data Validation                     │
│     - Form validation (required fields)│
│     - Username uniqueness check        │
│     - Foreign key constraints          │
│                                         │
│  4. Business Logic Validation           │
│     - Tidak bisa hapus data yang       │
│       sudah digunakan                  │
│     - Tidak bisa hapus admin           │
│     - Periode aktif hanya 1            │
│                                         │
└─────────────────────────────────────────┘
```

---

## KESIMPULAN

Sistem Penilaian Kinerja 360° YPPK dirancang dengan alur kerja yang jelas:

1. **Admin** mengelola master data, periode, dan kriteria
2. **Pegawai** memberikan penilaian dari 4 perspektif (360°)
3. **Sistem** mengagregasi data dan menghasilkan laporan
4. **Export** memudahkan analisis dan dokumentasi

Semua proses terintegrasi dengan database yang terstruktur dan UI yang responsive (AdminLTE style).
