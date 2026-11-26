"""Halaman Proses Peminjaman – modern layout."""
import tkinter as tk
from tkinter import messagebox
from datetime import date, timedelta
from views.style import *
from views.widgets import (make_btn, make_entry, make_combo,
                            make_table, fill_table, card, field_label)
from models import loan_model, asset_model, borrower_model


class LoanView(tk.Frame):
    def __init__(self, parent, user, **kw):
        super().__init__(parent, bg=BG, **kw)
        self.user = user
        self._build()
        self.load_data()

    def _build(self):
        pane = tk.PanedWindow(self, orient="horizontal",
                              bg=BG, sashrelief="flat", sashwidth=6)
        pane.pack(fill="both", expand=True, padx=PAD_LG, pady=PAD_LG)

        # ── Kiri: riwayat ────────────────────────────────
        left_card = card(self, title="📋  Riwayat Peminjaman",
                         accent_color=PRIMARY)

        bar = tk.Frame(left_card, bg=CARD_BG, padx=PAD, pady=10)
        bar.pack(fill="x")
        self.var_search = tk.StringVar()
        self.var_search.trace_add("write", lambda *_: self.load_data())
        make_entry(bar, self.var_search, width=20).pack(side="left")

        self.var_filter = tk.StringVar(value="")
        flt = make_combo(bar, ["","Dipinjam","Dikembalikan","Terlambat"],
                         self.var_filter, width=14)
        flt.pack(side="left", padx=8)
        self.var_filter.trace_add("write", lambda *_: self.load_data())

        make_btn(bar, "🔄", self.load_data, color=BG_DARK, fg=TEXT_BODY, width=4
                 ).pack(side="right")

        cols = ["ID","Kode Pinjam","Barang","Peminjam",
                "Qty","Tgl Pinjam","Jatuh Tempo","Status"]
        tbl_frame, self.tree = make_table(
            left_card, cols,
            col_widths={"ID":40,"Kode Pinjam":130,"Barang":160,"Peminjam":140,
                        "Qty":40,"Tgl Pinjam":100,"Jatuh Tempo":100,"Status":95},
            height=20
        )
        tbl_frame.pack(fill="both", expand=True, padx=PAD, pady=(0,PAD))

        # ── Kanan: form ───────────────────────────────────
        right_card = card(self, title="📝  Form Peminjaman Baru",
                          accent_color=SUCCESS)
        f = tk.Frame(right_card, bg=CARD_BG, padx=PAD_LG, pady=PAD)
        f.pack(fill="both", expand=True)

        # Peminjam
        field_label(f, "PEMINJAM *").pack(anchor="w", pady=(PAD_SM,2))
        self.var_borrower = tk.StringVar()
        self.combo_borrower = make_combo(f, [], self.var_borrower, width=32)
        self.combo_borrower.pack(fill="x")

        # Barang
        asset_lbl_row = tk.Frame(f, bg=CARD_BG)
        asset_lbl_row.pack(fill="x", pady=(PAD, 2))
        field_label(asset_lbl_row, "BARANG *").pack(side="left")
        make_btn(asset_lbl_row, "📷 Scan QR", self._open_scan,
                 color=SECONDARY, width=14).pack(side="right")

        self.var_asset = tk.StringVar()
        self.combo_asset = make_combo(f, [], self.var_asset, width=32)
        self.combo_asset.pack(fill="x")
        self.var_asset.trace_add("write", self._on_asset_change)

        # Stok badge
        self.stok_frame = tk.Frame(f, bg=CARD_BG)
        self.stok_frame.pack(fill="x", pady=(4,0))
        self.lbl_stok = tk.Label(self.stok_frame, text="",
                                 font=(FONT_FAMILY,9,"bold"),
                                 fg=SUCCESS, bg=CARD_BG)
        self.lbl_stok.pack(side="left")

        # Qty
        field_label(f, "JUMLAH (QTY) *").pack(anchor="w", pady=(PAD,2))
        self.var_qty = tk.StringVar(value="1")
        make_entry(f, self.var_qty, width=10).pack(anchor="w")

        # Tanggal row
        date_row = tk.Frame(f, bg=CARD_BG)
        date_row.pack(fill="x", pady=(PAD,0))
        date_row.grid_columnconfigure(0, weight=1)
        date_row.grid_columnconfigure(1, weight=1)

        dl = tk.Frame(date_row, bg=CARD_BG)
        dl.grid(row=0, column=0, sticky="ew", padx=(0,6))
        field_label(dl,"TGL PINJAM *").pack(anchor="w")
        self.var_loan_date = tk.StringVar(value=str(date.today()))
        make_entry(dl, self.var_loan_date, width=13).pack(fill="x")

        dr = tk.Frame(date_row, bg=CARD_BG)
        dr.grid(row=0, column=1, sticky="ew")
        field_label(dr,"JATUH TEMPO *").pack(anchor="w")
        self.var_due_date = tk.StringVar(value=str(date.today()+timedelta(days=7)))
        make_entry(dr, self.var_due_date, width=13).pack(fill="x")

        # Keperluan
        field_label(f,"KEPERLUAN").pack(anchor="w", pady=(PAD,2))
        self.txt_purpose = tk.Text(f, height=3, font=FONT_NORMAL,
                                   relief="flat", bd=0, bg=SURFACE,
                                   fg=TEXT_BODY, insertbackground=PRIMARY,
                                   padx=10, pady=8,
                                   highlightbackground=BORDER,
                                   highlightthickness=1)
        self.txt_purpose.pack(fill="x")

        btn_row = tk.Frame(f, bg=CARD_BG, pady=PAD_LG)
        btn_row.pack(fill="x")
        self.btn_save = make_btn(btn_row, "✅  Proses Pinjam", self._save,
                 color=SUCCESS, width=16)
        self.btn_save.pack(side="left", padx=(0,8))
        make_btn(btn_row, "✖  Reset", self._reset_form,
                 color=BG_DARK, fg=TEXT_BODY, width=10).pack(side="left")

        pane.add(left_card,  minsize=520, stretch="always")
        pane.add(right_card, minsize=340, stretch="never")

        self._reload_combos()

    # ── Logic ───────────────────────────────────────────────
    def _reload_combos(self):
        brows = borrower_model.get_all()
        self.borrower_map = {f"{b['id_number']} – {b['full_name']}": b["id"] for b in brows}
        self.combo_borrower["values"] = list(self.borrower_map.keys())
        if brows: self.var_borrower.set(list(self.borrower_map.keys())[0])

        assets = asset_model.get_available()
        self.asset_map = {f"{a['asset_code']} – {a['name']}": a for a in assets}
        self.combo_asset["values"] = list(self.asset_map.keys())
        if assets: self.var_asset.set(list(self.asset_map.keys())[0])

    def _open_scan(self):
        from views.qr_dialog import QRScanDialog
        QRScanDialog(self, self._on_scan_found)

    def _on_scan_found(self, asset: dict):
        """Callback saat barcode ditemukan – set combo ke barang tsb."""
        # Reload dulu supaya asset_map fresh
        self._reload_combos()
        key = f"{asset['asset_code']} – {asset['name']}"
        if key in self.asset_map:
            self.var_asset.set(key)
        else:
            # Barang ada tapi stok 0 – tetap tampilkan info
            from tkinter import messagebox
            messagebox.showwarning(
                "Stok Habis / Tidak Tersedia",
                f"Barang '{asset['name']}' ditemukan tetapi tidak tersedia untuk dipinjam.\n"
                f"Stok: {asset['available_qty']}  |  Kondisi: {asset['condition_status']}"
            )

    def _on_asset_change(self, *_):
        key = self.var_asset.get()
        if key in self.asset_map:
            a = self.asset_map[key]
            color = SUCCESS if a["available_qty"] > 0 else DANGER
            self.lbl_stok.config(
                text=f"  ● Stok: {a['available_qty']}  |  Kondisi: {a['condition_status']}",
                fg=color
            )
        else:
            self.lbl_stok.config(text="")

    def load_data(self):
        rows = loan_model.get_all(self.var_search.get(), self.var_filter.get())
        cols = ["ID","Kode Pinjam","Barang","Peminjam",
                "Qty","Tgl Pinjam","Jatuh Tempo","Status"]
        mapped = [{
            "ID": r["id"], "Kode Pinjam": r["loan_code"],
            "Barang": r["asset_name"], "Peminjam": r["borrower_name"],
            "Qty": r["qty"], "Tgl Pinjam": str(r["loan_date"]),
            "Jatuh Tempo": str(r["due_date"]), "Status": r["status"]
        } for r in rows]
        fill_table(self.tree, mapped, cols)

    def _reset_form(self):
        self.var_qty.set("1")
        self.var_loan_date.set(str(date.today()))
        self.var_due_date.set(str(date.today()+timedelta(days=7)))
        self.txt_purpose.delete("1.0","end")
        self._reload_combos()

    def _save(self):
        b_key = self.var_borrower.get()
        a_key = self.var_asset.get()
        if b_key not in self.borrower_map:
            messagebox.showwarning("Validasi","Pilih peminjam yang valid."); return
        if a_key not in self.asset_map:
            messagebox.showwarning("Validasi","Pilih barang yang valid."); return
        try:
            qty = int(self.var_qty.get())
            if qty < 1: raise ValueError
        except ValueError:
            messagebox.showwarning("Validasi","Qty harus angka ≥ 1."); return
        try:
            from datetime import datetime
            ld = datetime.strptime(self.var_loan_date.get().strip(), "%Y-%m-%d").date()
            dd = datetime.strptime(self.var_due_date.get().strip(), "%Y-%m-%d").date()
            if dd < ld: raise ValueError("Jatuh tempo lebih awal dari tanggal pinjam.")
        except ValueError as e:
            messagebox.showwarning("Validasi",f"Tanggal tidak valid.\n{e}"); return

        # Konfirmasi sebelum simpan
        asset  = self.asset_map[a_key]
        b_name = b_key.split(" – ", 1)[-1] if " – " in b_key else b_key
        if not messagebox.askyesno(
            "Konfirmasi Peminjaman",
            f"Pastikan data sudah benar:\n\n"
            f"  Peminjam : {b_name}\n"
            f"  Barang   : {asset['name']}  ({asset['asset_code']})\n"
            f"  Qty      : {qty}\n"
            f"  Pinjam   : {ld}\n"
            f"  Kembali  : {dd}\n\n"
            f"Proses peminjaman?"
        ):
            return

        # Nonaktifkan tombol sementara (cegah double-klik)
        self.btn_save.config(state="disabled", text="⏳ Memproses…")
        self.update_idletasks()

        ok, msg, code = loan_model.add(
            asset["id"],
            self.borrower_map[b_key],
            qty, ld, dd,
            self.txt_purpose.get("1.0","end").strip(),
            self.user["id"]
        )

        self.btn_save.config(state="normal", text="✅  Proses Pinjam")

        if ok:
            messagebox.showinfo("✅ Peminjaman Berhasil",
                                f"Transaksi disimpan.\nKode: {code}")
            self._reset_form(); self.load_data()
        else:
            messagebox.showerror("❌ Gagal – Tidak Dapat Dipinjam", msg)
