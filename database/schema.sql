-- ============================================================
-- Sistem Informasi Manajemen Peminjaman Aset Kampus
-- Database Schema untuk MySQL (XAMPP)
-- ============================================================

CREATE DATABASE IF NOT EXISTS db_peminjaman_aset
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE db_peminjaman_aset;

-- ------------------------------------------------------------
-- Tabel: users (Admin / Petugas)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    username    VARCHAR(50)  NOT NULL UNIQUE,
    password    VARCHAR(255) NOT NULL,
    full_name   VARCHAR(100) NOT NULL,
    role        ENUM('admin','petugas') NOT NULL DEFAULT 'petugas',
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- Akun default: admin / admin123
INSERT IGNORE INTO users (username, password, full_name, role)
VALUES ('admin', SHA2('admin123', 256), 'Administrator', 'admin');

-- ------------------------------------------------------------
-- Tabel: categories (Kategori Barang)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS categories (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

INSERT IGNORE INTO categories (name, description) VALUES
  ('Elektronik',   'Laptop, proyektor, kamera, dll.'),
  ('Furnitur',     'Kursi, meja, lemari, dll.'),
  ('Alat Tulis',   'Spidol, penggaris, dll.'),
  ('Perlengkapan', 'Mic, speaker, kabel, dll.');

-- ------------------------------------------------------------
-- Tabel: assets (Data Barang)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS assets (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    asset_code      VARCHAR(50)  NOT NULL UNIQUE,
    name            VARCHAR(150) NOT NULL,
    category_id     INT          NOT NULL,
    total_qty       INT          NOT NULL DEFAULT 1,
    available_qty   INT          NOT NULL DEFAULT 1,
    condition_status ENUM('Baik','Perbaikan','Rusak') NOT NULL DEFAULT 'Baik',
    item_status     ENUM('Tersedia','Dipinjam','Habis') NOT NULL DEFAULT 'Tersedia',
    location        VARCHAR(100),
    description     TEXT,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Tabel: borrowers (Data Peminjam)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS borrowers (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    id_number   VARCHAR(20)  NOT NULL UNIQUE,   -- NIM / NIP
    full_name   VARCHAR(150) NOT NULL,
    type        ENUM('Mahasiswa','Dosen','Staff') NOT NULL DEFAULT 'Mahasiswa',
    faculty     VARCHAR(100),
    phone       VARCHAR(20),
    email       VARCHAR(100),
    username    VARCHAR(50)  UNIQUE,            -- untuk login portal mahasiswa
    password    VARCHAR(255),                   -- SHA256
    status      ENUM('pending','active','rejected') NOT NULL DEFAULT 'active',
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Tabel: loans (Transaksi Peminjaman)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS loans (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    loan_code       VARCHAR(50)  NOT NULL UNIQUE,
    asset_id        INT          NOT NULL,
    borrower_id     INT          NOT NULL,
    qty             INT          NOT NULL DEFAULT 1,
    loan_date       DATE         NOT NULL,
    due_date        DATE         NOT NULL,
    return_date     DATE,
    purpose         TEXT,
    status          ENUM('Dipinjam','Dikembalikan','Terlambat') NOT NULL DEFAULT 'Dipinjam',
    notes           TEXT,
    processed_by    INT          NOT NULL,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (asset_id)      REFERENCES assets(id)    ON DELETE RESTRICT,
    FOREIGN KEY (borrower_id)   REFERENCES borrowers(id) ON DELETE RESTRICT,
    FOREIGN KEY (processed_by)  REFERENCES users(id)     ON DELETE RESTRICT
) ENGINE=InnoDB;
