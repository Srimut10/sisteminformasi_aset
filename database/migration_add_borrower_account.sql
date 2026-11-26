-- ============================================================
-- Migration: Tambah kolom akun + status ke tabel borrowers
-- Jalankan sekali di phpMyAdmin jika sudah punya tabel lama
-- ============================================================

USE db_peminjaman_aset;

ALTER TABLE borrowers
  ADD COLUMN username VARCHAR(50)  UNIQUE        AFTER email,
  ADD COLUMN password VARCHAR(255)               AFTER username,
  ADD COLUMN status   ENUM('pending','active','rejected')
                      NOT NULL DEFAULT 'active'  AFTER password;
