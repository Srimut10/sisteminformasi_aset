"""Model untuk tabel users"""
import hashlib
from config.database import get_connection


def hash_password(plain: str) -> str:
    return hashlib.sha256(plain.encode()).hexdigest()


def login(username: str, password: str):
    """Return user dict jika berhasil, None jika gagal."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT * FROM users WHERE username = %s AND password = %s",
        (username, hash_password(password))
    )
    user = cur.fetchone()
    cur.close()
    conn.close()
    return user


def get_all():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, username, full_name, role, created_at FROM users ORDER BY id")
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows


def add_user(username, password, full_name, role):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, password, full_name, role) VALUES (%s,%s,%s,%s)",
        (username, hash_password(password), full_name, role)
    )
    conn.commit()
    cur.close(); conn.close()


def update_user(user_id, full_name, role, password=None):
    conn = get_connection()
    cur = conn.cursor()
    if password:
        cur.execute(
            "UPDATE users SET full_name=%s, role=%s, password=%s WHERE id=%s",
            (full_name, role, hash_password(password), user_id)
        )
    else:
        cur.execute(
            "UPDATE users SET full_name=%s, role=%s WHERE id=%s",
            (full_name, role, user_id)
        )
    conn.commit()
    cur.close(); conn.close()


def delete_user(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE id=%s", (user_id,))
    conn.commit()
    cur.close(); conn.close()
