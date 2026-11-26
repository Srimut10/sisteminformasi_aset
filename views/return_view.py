"""Halaman Proses Pengembalian – modern split layout."""
import tkinter as tk
from tkinter import messagebox
from datetime import date
from views.style import *
from views.widgets import (make_btn, make_entry,
                            make_table, fill_table, card, field_label)
from models import loan_model


class ReturnView(tk.Frame):
    def __init__(self, parent, user, **kw):
        super().__init__(parent, bg=BG, **kw)
        self.user = user
        self.selected_loan = None
        self._build()
        self.load_data()

    def _build(self):
        pane = tk.PanedWindow(self, orient="horizontal",
                              bg=BG, sashrelief="flat", sashwidth=6)
        pane.pack(fill="both", expand=True, padx=PAD_LG, pady=PAD_LG)

        # ── Kiri: daftar aktif ────────────────────────────
        left_card = card(self, title="🔄  Daftar Peminjaman Aktif",
                         accent_color=ACCENT)

        bar = tk.Frame(left_card, bg=CARD_BG, padx=PAD, pady=10)
        bar.pack(fill="x")
        self.var_search = tk.StringVar()
        self.var_search.trace_add("write", lambda *_: self.load_data())
        make_entry(bar, self.var_search, width=20).pack(side="left")
        make_btn(bar, "📷 Scan QR", self._open_scan,
                 color=SECONDARY, width=12).pack(side="left", padx=6)
        make_btn(bar, "🔄 Refresh", self.load_data,
                 color=BG_DARK, fg=TEXT_BODY, width=10).pack(side="right")

        cols = ["ID","Kode Pinjam","Barang","Peminjam",
                "Qty","Tgl Pinjam","Jatuh Tempo","Status"]
        tbl_frame, self.tree = make_table(
            left_card, cols,
            col_widths={"ID":40,"Kode Pinjam":130,"Barang":160,"Peminjam":140,
                        "Qty":40,"Tgl Pinjam":100,"Jatuh Tempo":100,"Status":95},
            height=20
        )
        tbl_frame.pack(fill="both", expand=True, padx=PAD, pady=(0,PAD))
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        # ── Kanan: detail + form kembali ──────────────────
        right_card = card(self, title="📥  Detail Pengembalian",
                          accent_color=SUCCESS)
        f = tk.Frame(right_card, bg=CARD_BG, padx=PAD_LG, pady=PAD)
        f.pack(fill="both", expand=True)

        # Info section
        info_card = tk.Frame(f, bg=SURFACE,
                             highlightbackground=BORDER,
                             highlightthickness=1)
        info_card.pack(fill="x", pady=(0, PAD))

        info_inner = tk.Frame(info_card, bg=SURFACE, padx=PAD, pady=PAD)
        info_inner.pack(fill="x")

        self._info_widgets = {}
        info_rows = [
            ("Kode Pinjam", "lbl_code"),
            ("Barang",      "lbl_asset"),
            ("Peminjam",    "lbl_borrower"),
            ("Qty",         "lbl_qty"),
            ("Tgl Pinjam",  "lbl_loan_date"),
            ("Jatuh Tempo", "lbl_due"),
            ("Status",      "lbl_status"),
        ]
        for lbl_txt, attr in info_rows:
            row = tk.Frame(info_inner, bg=SURFACE)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=lbl_txt + ":",
                     font=(FONT_FAMILY,9,"bold"),
                     fg=TEXT_MUTED, bg=SURFACE,
                     width=12, anchor="w").pack(side="left")
            lbl = tk.Label(row, text="–",
                           font=FONT_NORMAL,
                           fg=TEXT_DARK, bg=SURFACE, anchor="w")
            lbl.pack(side="left", fill="x", expand=True)
            setattr(self, attr, lbl)

        # Tanggal kembali
        field_label(f, "TANGGAL KEMBALI *").pack(anchor="w", pady=(PAD,2))
        self.var_ret_date = tk.StringVar(value=str(date.today()))
        make_entry(f, self.var_ret_date, width=14).pack(anchor="w")

        # Catatan
        field_label(f, "CATATAN").pack(anchor="w", pady=(PAD,2))
        self.txt_notes = tk.Text(f, height=3, font=FONT_NORMAL,
                                 relief="flat", bd=0, bg=SURFACE,
                                 fg=TEXT_BODY, insertbackground=PRIMARY,
                                 padx=10, pady=8,
                                 highlightbackground=BORDER,
                                 highlightthickness=1)
        self.txt_notes.pack(fill="x")

        btn_row = tk.Frame(f, bg=CARD_BG, pady=PAD_LG)
        btn_row.pack(fill="x")
        make_btn(btn_row, "📥  Proses Pengembalian",
                 self._process_return,
                 color=SUCCESS, width=22).pack(fill="x")

        pane.add(left_card,  minsize=520, stretch="always")
        pane.add(right_card, minsize=320, stretch="never")

    # ── Logic ───────────────────────────────────────────────
    def load_data(self):
        loan_model.update_overdue()
        rows = loan_model.get_active()
        srch = self.var_search.get().lower()
        if srch:
            rows = [r for r in rows if
                    srch in r["borrower_name"].lower() or
                    srch in r["asset_name"].lower() or
                    srch in r["loan_code"].lower()]
        cols = ["ID","Kode Pinjam","Barang","Peminjam",
                "Qty","Tgl Pinjam","Jatuh Tempo","Status"]
        mapped = [{
            "ID": r["id"], "Kode Pinjam": r["loan_code"],
            "Barang": r["asset_name"], "Peminjam": r["borrower_name"],
            "Qty": r["qty"], "Tgl Pinjam": str(r["loan_date"]),
            "Jatuh Tempo": str(r["due_date"]), "Status": r["status"]
        } for r in rows]
        fill_table(self.tree, mapped, cols)
        self._clear_panel()

    def _open_scan(self):
        """Buka kamera scan QR → cari transaksi aktif barang tersebut."""
        from views.qr_dialog import QRScanDialog
        QRScanDialog(self, self._on_qr_found)

    def _on_qr_found(self, asset: dict):
        """
        Setelah QR terbaca → cari loan aktif untuk aset tsb
        → pilih otomatis di tabel.
        """
        rows = loan_model.get_active()
        # Cari transaksi aktif yang meminjam aset ini
        matches = [r for r in rows if r["asset_id"] == asset["id"]]

        if not matches:
            messagebox.showinfo(
                "Tidak Ada Transaksi Aktif",
                f"Tidak ada peminjaman aktif untuk barang:\n"
                f"{asset['asset_code']} – {asset['name']}"
            )
            return

        # Jika lebih dari 1 transaksi aktif untuk barang ini,
        # pilih yang paling lama (ID terkecil / due_date paling awal)
        loan = sorted(matches, key=lambda r: r["due_date"])[0]

        # Reload tabel dulu (clear filter)
        self.var_search.set("")
        self.load_data()

        # Pilih baris yang sesuai di tabel
        for item in self.tree.get_children():
            vals = self.tree.item(item)["values"]
            if str(vals[0]) == str(loan["id"]):
                self.tree.selection_set(item)
                self.tree.focus(item)
                self.tree.see(item)
                self._on_select()
                break

    def _on_select(self, _=None):
        sel = self.tree.selection()
        if not sel: return
        vals = self.tree.item(sel[0])["values"]
        self.selected_loan = vals[0]

        rows = loan_model.get_active()
        loan = next((r for r in rows if r["id"] == int(self.selected_loan)), None)
        if not loan: return

        self.lbl_code.config(text=loan["loan_code"])
        self.lbl_asset.config(text=f"{loan['asset_code']} – {loan['asset_name']}")
        self.lbl_borrower.config(text=f"{loan['id_number']} – {loan['borrower_name']}")
        self.lbl_qty.config(text=str(loan["qty"]))
        self.lbl_loan_date.config(text=str(loan["loan_date"]))
        self.lbl_due.config(text=str(loan["due_date"]))

        if loan["status"] == "Terlambat":
            self.lbl_status.config(text="⚠  TERLAMBAT", fg=DANGER)
        else:
            self.lbl_status.config(text="● Dipinjam", fg=SUCCESS)

    def _clear_panel(self):
        self.selected_loan = None
        for attr in ["lbl_code","lbl_asset","lbl_borrower","lbl_qty",
                     "lbl_loan_date","lbl_due","lbl_status"]:
            getattr(self, attr).config(text="–", fg=TEXT_DARK)
        self.txt_notes.delete("1.0","end")
        self.var_ret_date.set(str(date.today()))

    def _process_return(self):
        if not self.selected_loan:
            messagebox.showwarning("Peringatan","Pilih transaksi terlebih dahulu.")
            return
        try:
            from datetime import datetime
            ret = datetime.strptime(self.var_ret_date.get().strip(), "%Y-%m-%d").date()
        except ValueError:
            messagebox.showwarning("Validasi","Format tanggal salah (YYYY-MM-DD)."); return

        if not messagebox.askyesno("Konfirmasi","Proses pengembalian barang ini?"): return

        ok, msg = loan_model.return_loan(
            int(self.selected_loan),
            ret,
            self.txt_notes.get("1.0","end").strip()
        )
        if ok:
            messagebox.showinfo("✅ Sukses", msg)
            self.load_data()
        else:
            messagebox.showerror("Error", msg)
