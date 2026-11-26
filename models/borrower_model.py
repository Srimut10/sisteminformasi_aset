"""Model untuk tabel borrowers.
Kompatibel dengan tabel lama (tanpa kolom username/password/status)
maupun tabel baru yang sudah dimigrasi.
"""
import hashlib
from config.database import get_connection


def hash_pw(plain: str) -> str:
    return hashlib.sha256(plain.encode()).hexdigest()


def _has_column(col: str) -> bool:
    """Cek apakah kolom ada di tabel borrowers."""
    try:
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute(
            "SELECT COUNT(*) FROM information_schema.COLUMNS "
            "WHERE TABLE_SCHEMA = DATABASE() "
            "AND TABLE_NAME = 'borrowers' AND COLUMN_NAME = %s",
            (col,)
        )
        exists = cur.fetchone()[0] > 0
        cur.close(); conn.close()
        return exists
    except Exception:
        return False


# Cache agar tidak query information_schema berulang kali
_col_cache: dict = {}

def _col(name: str) -> bool:
    if name not in _col_cache:
        _col_cache[name] = _has_column(name)
    return _col_cache[name]


# ── CRUD umum ──────────────────────────────────────────────

def get_all(search=""):
    conn = get_connection()
    cur  = conn.cursor(dictionary=True)
    like = f"%{search}%"
    cur.execute(
        "SELECT * FROM borrowers "
        "WHERE full_name LIKE %s OR id_number LIKE %s "
        "ORDER BY full_name ASC",
        (like, like)
    )
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows


def get_by_id(b_id):
    conn = get_connection()
    cur  = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM borrowers WHERE id=%s", (b_id,))
    row = cur.fetchone()
    cur.close(); conn.close()
    return row


def add(id_number, full_name, type_, faculty, phone, email,
        username=None, password=None, status="active"):
    conn = get_connection()
    cur  = conn.cursor()
    has_uname  = _col("username")
    has_status = _col("status")

    if has_uname and has_status:
        pw_hash = hash_pw(password) if password else None
        cur.execute(
            "INSERT INTO borrowers "
            "(id_number,full_name,type,faculty,phone,email,username,password,status) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (id_number, full_name, type_, faculty, phone, email,
             username or None, pw_hash, status)
        )
    elif has_uname:
        pw_hash = hash_pw(password) if password else None
        cur.execute(
            "INSERT INTO borrowers "
            "(id_number,full_name,type,faculty,phone,email,username,password) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
            (id_number, full_name, type_, faculty, phone, email,
             username or None, pw_hash)
        )
    else:
        cur.execute(
            "INSERT INTO borrowers "
            "(id_number,full_name,type,faculty,phone,email) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            (id_number, full_name, type_, faculty, phone, email)
        )
    conn.commit()
    cur.close(); conn.close()


def update(b_id, id_number, full_name, type_, faculty, phone, email,
           username=None, password=None):
    conn = get_connection()
    cur  = conn.cursor()
    has_uname = _col("username")

    if has_uname:
        if password:
            cur.execute(
                "UPDATE borrowers SET id_number=%s,full_name=%s,type=%s,"
                "faculty=%s,phone=%s,email=%s,username=%s,password=%s WHERE id=%s",
                (id_number, full_name, type_, faculty, phone, email,
                 username or None, hash_pw(password), b_id)
            )
        else:
            cur.execute(
                "UPDATE borrowers SET id_number=%s,full_name=%s,type=%s,"
                "faculty=%s,phone=%s,email=%s,username=%s WHERE id=%s",
                (id_number, full_name, type_, faculty, phone, email,
                 username or None, b_id)
            )
    else:
        cur.execute(
            "UPDATE borrowers SET id_number=%s,full_name=%s,type=%s,"
            "faculty=%s,phone=%s,email=%s WHERE id=%s",
            (id_number, full_name, type_, faculty, phone, email, b_id)
        )
    conn.commit()
    cur.close(); conn.close()


def delete(b_id):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("DELETE FROM borrowers WHERE id=%s", (b_id,))
    conn.commit()
    cur.close(); conn.close()


def set_status(b_id: int, status: str):
    if not _col("status"):
        return
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("UPDATE borrowers SET status=%s WHERE id=%s", (status, b_id))
    conn.commit()
    cur.close(); conn.close()


# ── Login mahasiswa (opsional, butuh kolom username/password) ─

def login_borrower(username: str, password: str):
    if not _col("username"):
        return None
    conn = get_connection()
    cur  = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT * FROM borrowers WHERE username=%s AND password=%s",
        (username, hash_pw(password))
    )
    row = cur.fetchone()
    cur.close(); conn.close()
    if not row:
        return None
    status = row.get("status", "active")
    if status == "pending":
        return "pending"
    if status == "rejected":
        return "rejected"
    return row


def get_my_loans(borrower_id: int):
    conn = get_connection()
    cur  = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT l.*, a.name AS asset_name, a.asset_code
        FROM loans l
        JOIN assets a ON l.asset_id = a.id
        WHERE l.borrower_id = %s
        ORDER BY l.id DESC
    """, (borrower_id,))
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows
