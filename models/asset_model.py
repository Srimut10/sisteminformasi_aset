"""Model untuk tabel assets"""
from config.database import get_connection


def get_all(search=""):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    sql = """
        SELECT a.*, c.name AS category_name
        FROM assets a
        JOIN categories c ON a.category_id = c.id
        WHERE a.name LIKE %s OR a.asset_code LIKE %s
        ORDER BY a.id DESC
    """
    like = f"%{search}%"
    cur.execute(sql, (like, like))
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows


def get_by_id(asset_id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT a.*, c.name AS category_name FROM assets a "
        "JOIN categories c ON a.category_id=c.id WHERE a.id=%s",
        (asset_id,)
    )
    row = cur.fetchone()
    cur.close(); conn.close()
    return row


def get_available():
    """Barang yang bisa dipinjam (tersedia & cukup stok)."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT a.*, c.name AS category_name FROM assets a "
        "JOIN categories c ON a.category_id=c.id "
        "WHERE a.available_qty > 0 AND a.condition_status='Baik' "
        "ORDER BY a.name"
    )
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows


def _next_code():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM assets")
    n = cur.fetchone()[0] + 1
    cur.close(); conn.close()
    return f"AST-{n:04d}"


def add(name, category_id, total_qty, condition_status, location, description):
    conn = get_connection()
    cur = conn.cursor()
    code = _next_code()
    cur.execute(
        "INSERT INTO assets (asset_code, name, category_id, total_qty, available_qty, "
        "condition_status, item_status, location, description) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (code, name, category_id, total_qty, total_qty,
         condition_status, 'Tersedia' if total_qty > 0 else 'Habis',
         location, description)
    )
    conn.commit()
    cur.close(); conn.close()
    return code


def update(asset_id, name, category_id, total_qty, condition_status, location, description):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    # hitung qty yang sedang dipinjam
    cur.execute(
        "SELECT COALESCE(SUM(qty),0) AS borrowed FROM loans "
        "WHERE asset_id=%s AND status='Dipinjam'", (asset_id,)
    )
    borrowed = cur.fetchone()["borrowed"]
    available = max(0, total_qty - borrowed)
    if condition_status in ('Perbaikan', 'Rusak'):
        item_status = 'Perbaikan' if condition_status == 'Perbaikan' else 'Rusak'
    elif available == 0:
        item_status = 'Habis'
    else:
        item_status = 'Tersedia'
    cur = conn.cursor()
    cur.execute(
        "UPDATE assets SET name=%s, category_id=%s, total_qty=%s, available_qty=%s, "
        "condition_status=%s, item_status=%s, location=%s, description=%s WHERE id=%s",
        (name, category_id, total_qty, available, condition_status, item_status,
         location, description, asset_id)
    )
    conn.commit()
    cur.close(); conn.close()


def delete(asset_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM assets WHERE id=%s", (asset_id,))
    conn.commit()
    cur.close(); conn.close()


def reduce_stock(asset_id, qty, conn_ext=None):
    """Kurangi available_qty, update item_status jika perlu."""
    conn = conn_ext or get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE assets SET available_qty = available_qty - %s, "
        "item_status = CASE WHEN (available_qty - %s) <= 0 THEN 'Habis' ELSE 'Dipinjam' END "
        "WHERE id = %s",
        (qty, qty, asset_id)
    )
    if not conn_ext:
        conn.commit(); cur.close(); conn.close()
    else:
        cur.close()


def restore_stock(asset_id, qty, conn_ext=None):
    """Tambah available_qty saat pengembalian, update item_status."""
    conn = conn_ext or get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE assets SET available_qty = available_qty + %s, "
        "item_status = CASE WHEN condition_status IN ('Perbaikan','Rusak') "
        "THEN condition_status ELSE 'Tersedia' END "
        "WHERE id = %s",
        (qty, asset_id)
    )
    if not conn_ext:
        conn.commit(); cur.close(); conn.close()
    else:
        cur.close()
