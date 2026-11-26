"""Model untuk tabel categories"""
from config.database import get_connection


def get_all():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM categories ORDER BY name")
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows


def get_by_id(cat_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM categories WHERE id=%s", (cat_id,))
    row = cur.fetchone()
    cur.close(); conn.close()
    return row


def add(name, description=""):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO categories (name, description) VALUES (%s,%s)", (name, description))
    conn.commit()
    cur.close(); conn.close()


def update(cat_id, name, description=""):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE categories SET name=%s, description=%s WHERE id=%s", (name, description, cat_id))
    conn.commit()
    cur.close(); conn.close()


def delete(cat_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM categories WHERE id=%s", (cat_id,))
    conn.commit()
    cur.close(); conn.close()
