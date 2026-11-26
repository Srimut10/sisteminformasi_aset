"""Model untuk tabel loans (transaksi peminjaman & pengembalian)"""
from datetime import date
from config.database import get_connection
from models import asset_model


def _next_code():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM loans")
    n = cur.fetchone()[0] + 1
    cur.close(); conn.close()
    today = date.today().strftime("%Y%m%d")
    return f"LNS-{today}-{n:04d}"


def get_all(search="", status_filter=""):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    sql = """
        SELECT l.*,
               a.name AS asset_name, a.asset_code,
               b.full_name AS borrower_name, b.id_number,
               u.full_name AS petugas_name
        FROM loans l
        JOIN assets   a ON l.asset_id    = a.id
        JOIN borrowers b ON l.borrower_id = b.id
        JOIN users     u ON l.processed_by = u.id
        WHERE (a.name LIKE %s OR b.full_name LIKE %s OR l.loan_code LIKE %s)
    """
    params = [f"%{search}%", f"%{search}%", f"%{search}%"]
    if status_filter:
        sql += " AND l.status = %s"
        params.append(status_filter)
    sql += " ORDER BY l.id DESC"
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows


def get_active():
    """Ambil semua transaksi berstatus Dipinjam."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT l.*, a.name AS asset_name, a.asset_code, "
        "b.full_name AS borrower_name, b.id_number "
        "FROM loans l "
        "JOIN assets a ON l.asset_id=a.id "
        "JOIN borrowers b ON l.borrower_id=b.id "
        "WHERE l.status='Dipinjam' ORDER BY l.due_date ASC"
    )
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows


def check_stock(asset_id: int, qty: int):
    """
    Return (ok: bool, msg: str)
    Cek apakah barang bisa dipinjam sejumlah qty.
    """
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM assets WHERE id=%s", (asset_id,))
    asset = cur.fetchone()
    cur.close(); conn.close()

    if not asset:
        return False, "Barang tidak ditemukan."
    if asset["condition_status"] in ("Perbaikan", "Rusak"):
        return False, f"Barang sedang dalam kondisi {asset['condition_status']}, tidak dapat dipinjam."
    if asset["available_qty"] < qty:
        return False, (
            f"Stok tidak mencukupi. Tersedia: {asset['available_qty']}, "
            f"diminta: {qty}."
        )
    return True, "OK"


def add(asset_id, borrower_id, qty, loan_date, due_date, purpose, processed_by):
    """Simpan transaksi baru & kurangi stok. Return (ok, msg, loan_code)."""
    ok, msg = check_stock(asset_id, qty)
    if not ok:
        return False, msg, None

    # ── Cek duplikasi: peminjam & barang yang sama masih aktif ──
    conn = get_connection()
    cur  = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT l.loan_code FROM loans l "
        "WHERE l.asset_id=%s AND l.borrower_id=%s "
        "AND l.status IN ('Dipinjam','Terlambat')",
        (asset_id, borrower_id)
    )
    existing = cur.fetchone()
    cur.close(); conn.close()
    if existing:
        return False, (
            f"Peminjam ini sudah memiliki transaksi aktif untuk barang yang sama.\n"
            f"Kode: {existing['loan_code']}\n\n"
            f"Selesaikan pengembalian terlebih dahulu."
        ), None

    conn = get_connection()
    try:
        cur = conn.cursor()
        code = _next_code()
        cur.execute(
            "INSERT INTO loans (loan_code, asset_id, borrower_id, qty, loan_date, "
            "due_date, purpose, status, processed_by) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,'Dipinjam',%s)",
            (code, asset_id, borrower_id, qty, loan_date, due_date, purpose, processed_by)
        )
        asset_model.reduce_stock(asset_id, qty, conn_ext=conn)
        conn.commit()
        cur.close()
        return True, "Peminjaman berhasil disimpan.", code
    except Exception as e:
        conn.rollback()
        return False, str(e), None
    finally:
        conn.close()


def return_loan(loan_id: int, return_date, notes: str = ""):
    """Proses pengembalian. Return (ok, msg)."""
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM loans WHERE id=%s AND status='Dipinjam'", (loan_id,))
        loan = cur.fetchone()
        if not loan:
            return False, "Transaksi tidak ditemukan atau sudah dikembalikan."

        cur = conn.cursor()
        cur.execute(
            "UPDATE loans SET return_date=%s, status='Dikembalikan', notes=%s, updated_at=NOW() "
            "WHERE id=%s",
            (return_date, notes, loan_id)
        )
        asset_model.restore_stock(loan["asset_id"], loan["qty"], conn_ext=conn)
        conn.commit()
        cur.close()
        return True, "Pengembalian berhasil dicatat."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()


def update_overdue():
    """Update status 'Terlambat' untuk yang melewati due_date."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE loans SET status='Terlambat' "
        "WHERE status='Dipinjam' AND due_date < CURDATE()"
    )
    conn.commit()
    cur.close(); conn.close()


def dashboard_summary():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT
          (SELECT COUNT(*) FROM assets)                             AS total_assets,
          (SELECT COUNT(*) FROM assets WHERE item_status='Tersedia') AS total_tersedia,
          (SELECT COUNT(*) FROM loans WHERE status='Dipinjam')      AS total_dipinjam,
          (SELECT COUNT(*) FROM loans WHERE status='Terlambat')     AS total_terlambat,
          (SELECT COUNT(*) FROM borrowers)                          AS total_peminjam
    """)
    row = cur.fetchone()
    cur.close(); conn.close()
    return row
