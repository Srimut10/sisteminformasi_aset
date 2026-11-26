"""
Konfigurasi koneksi database MySQL (XAMPP)
"""

import mysql.connector
from mysql.connector import Error


DB_CONFIG = {
    "host":     "localhost",
    "port":     3306,
    "user":     "root",
    "password": "",          # kosong = default XAMPP
    "database": "db_peminjaman_aset",
    "charset":  "utf8mb4",
    "autocommit": False,
}


def get_connection():
    """Mengembalikan objek koneksi MySQL."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        raise ConnectionError(f"Gagal konek ke database:\n{e}")


def test_connection():
    try:
        conn = get_connection()
        conn.close()
        return True, "Koneksi berhasil."
    except ConnectionError as e:
        return False, str(e)
