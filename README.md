# 🏛 Sistem Informasi Peminjaman Aset Kampus (SIMAP)

Aplikasi desktop manajemen peminjaman aset/barang kampus berbasis **Python + Tkinter** dengan database **MySQL (XAMPP)**.

---

## ✨ Fitur

| Menu | Fungsi |
|------|--------|
| 🏠 Dashboard | Statistik real-time & daftar peminjaman aktif |
| 📦 Kelola Barang | Tambah/edit/hapus aset + generate & unduh **QR Code** |
| 👥 Data Peminjam | Kelola data mahasiswa, dosen, staff |
| 📋 Proses Peminjaman | Form pinjam + **Scan QR** via kamera + proteksi duplikasi |
| 📥 Proses Pengembalian | Scan QR → pilih transaksi aktif → proses kembali |
| 📊 Laporan | Filter riwayat + export CSV |
| 🔑 Kelola User | Tambah/edit/hapus operator (admin only) |

---

## 🛠 Teknologi

- **Python 3.9+**
- **Tkinter** – GUI desktop
- **MySQL** via XAMPP
- **mysql-connector-python**
- **qrcode + Pillow** – Generate QR Code
- **opencv-python + pyzbar** – Scan QR via kamera

---

## ⚙️ Instalasi

### 1. Clone repo
```bash
git clone https://github.com/Srimut10/sisteminformasi_aset.git
cd sisteminformasi_aset
```

### 2. Install dependencies
```bash
pip install mysql-connector-python qrcode[pil] Pillow opencv-python pyzbar
```

### 3. Setup Database
1. Jalankan **XAMPP** → Start **Apache** & **MySQL**
2. Buka `http://localhost/phpmyadmin`
3. Import file `database/schema.sql`

### 4. Konfigurasi (opsional)
Edit `config/database.py` jika port/password berbeda:
```python
DB_CONFIG = {
    "host":     "localhost",
    "port":     3306,
    "user":     "root",
    "password": "",   # isi jika ada password
    "database": "db_peminjaman_aset",
}
```

### 5. Jalankan
```bash
python main.py
```

---

## 🔐 Akun Default

| Username | Password  | Role  |
|----------|-----------|-------|
| `admin`  | `admin123`| Admin |

---

## 📁 Struktur Proyek

```
sisteminformasi_aset/
├── main.py
├── config/
│   └── database.py
├── models/
│   ├── asset_model.py
│   ├── borrower_model.py
│   ├── category_model.py
│   ├── loan_model.py
│   └── user_model.py
├── views/
│   ├── style.py
│   ├── widgets.py
│   ├── login_view.py
│   ├── main_window.py
│   ├── dashboard_view.py
│   ├── asset_view.py
│   ├── borrower_view.py
│   ├── loan_view.py
│   ├── return_view.py
│   ├── report_view.py
│   ├── user_view.py
│   └── qr_dialog.py
├── utils/
│   └── qr_util.py
├── database/
│   ├── schema.sql
│   └── migration_add_borrower_account.sql
└── assets/
    └── qrcodes/   (auto-generated, tidak di-commit)
```

---

## 🔄 Alur Bisnis

```
PEMINJAMAN:
  Pilih Peminjam + Barang → Konfirmasi
    ├── Stok habis / kondisi buruk  → ❌ Tolak
    ├── Sudah ada transaksi aktif   → ❌ Tolak (cegah duplikasi)
    └── OK → Simpan → Kurangi stok (qty=0 → status Habis)

PENGEMBALIAN:
  Scan QR / Pilih transaksi aktif
    → Catat tanggal kembali
    → Status "Dikembalikan" + Stok bertambah kembali
```
