"""Halaman Laporan – modern filter + tabel lengkap + export."""
import tkinter as tk
from tkinter import messagebox, filedialog
from views.style import *
from views.widgets import (make_btn, make_entry, make_combo,
                            make_table, fill_table, card, field_label)
from models import loan_model


class ReportView(tk.Frame):
    def __init__(self, parent, user, **kw):
        super().__init__(parent, bg=BG, **kw)
        self.user = user
        self._build()
        self.load_data()

    def _build(self):
        # ── Filter bar ────────────────────────────────────
        filter_card = card(self, title="🔍  Filter Laporan",
                           accent_color=INFO)
        filter_card.pack(fill="x", padx=PAD_LG, pady=(PAD_LG, PAD))

        bar = tk.Frame(filter_card, bg=CARD_BG, padx=PAD, pady=12)
        bar.pack(fill="x")

        # Cari
        tk.Label(bar, text="Cari:", font=FONT_BOLD,
                 fg=TEXT_MUTED, bg=CARD_BG).pack(side="left")
        self.var_search = tk.StringVar()
        self.var_search.trace_add("write", lambda *_: self.load_data())
        make_entry(bar, self.var_search, width=22).pack(side="left", padx=(4,16))

        # Status filter
        tk.Label(bar, text="Status:", font=FONT_BOLD,
                 fg=TEXT_MUTED, bg=CARD_BG).pack(side="left")
        self.var_status = tk.StringVar(value="")
        make_combo(bar, ["","Dipinjam","Dikembalikan","Terlambat"],
                   self.var_status, width=16).pack(side="left", padx=4)
        self.var_status.trace_add("write", lambda *_: self.load_data())

        # Buttons
        make_btn(bar, "📄  Export CSV", self._export_csv,
                 color=ACCENT, width=14).pack(side="right", padx=4)
        make_btn(bar, "🔄  Refresh", self.load_data,
                 color=BG_DARK, fg=TEXT_BODY, width=10).pack(side="right", padx=4)

        # Stat badges
        self.lbl_count = tk.Label(bar, text="",
                                  font=(FONT_FAMILY,9,"bold"),
                                  fg=TEXT_MUTED, bg=CARD_BG)
        self.lbl_count.pack(side="left", padx=16)

        # ── Tabel ─────────────────────────────────────────
        tbl_card = card(self, title="📊  Semua Transaksi Peminjaman",
                        accent_color=PRIMARY)
        tbl_card.pack(fill="both", expand=True, padx=PAD_LG, pady=(0, PAD_LG))

        cols = ["ID","Kode","Barang","Peminjam","NIM/NIP","Qty",
                "Tgl Pinjam","Jatuh Tempo","Tgl Kembali","Status","Petugas"]
        tbl_frame, self.tree = make_table(
            tbl_card, cols,
            col_widths={"ID":40,"Kode":130,"Barang":150,"Peminjam":130,
                        "NIM/NIP":100,"Qty":40,"Tgl Pinjam":100,
                        "Jatuh Tempo":100,"Tgl Kembali":100,
                        "Status":95,"Petugas":120},
            height=22
        )
        tbl_frame.pack(fill="both", expand=True, padx=PAD, pady=PAD)

    def load_data(self):
        rows = loan_model.get_all(self.var_search.get(), self.var_status.get())
        self.lbl_count.config(text=f"Menampilkan {len(rows)} transaksi")

        cols = ["ID","Kode","Barang","Peminjam","NIM/NIP","Qty",
                "Tgl Pinjam","Jatuh Tempo","Tgl Kembali","Status","Petugas"]
        mapped = [{
            "ID": r["id"], "Kode": r["loan_code"],
            "Barang": r["asset_name"], "Peminjam": r["borrower_name"],
            "NIM/NIP": r["id_number"], "Qty": r["qty"],
            "Tgl Pinjam": str(r["loan_date"]),
            "Jatuh Tempo": str(r["due_date"]),
            "Tgl Kembali": str(r["return_date"]) if r["return_date"] else "–",
            "Status": r["status"], "Petugas": r["petugas_name"]
        } for r in rows]
        fill_table(self.tree, mapped, cols)

    def _export_csv(self):
        rows = loan_model.get_all(self.var_search.get(), self.var_status.get())
        if not rows:
            messagebox.showinfo("Info","Tidak ada data untuk diekspor."); return

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files","*.csv"),("All Files","*.*")],
            title="Simpan Laporan CSV"
        )
        if not path: return

        import csv
        headers = ["ID","Kode","Barang","Kode Barang","Peminjam","NIM/NIP",
                   "Qty","Tgl Pinjam","Jatuh Tempo","Tgl Kembali","Status","Petugas"]
        try:
            with open(path,"w",newline="",encoding="utf-8-sig") as fh:
                w = csv.writer(fh)
                w.writerow(headers)
                for r in rows:
                    w.writerow([
                        r["id"], r["loan_code"], r["asset_name"], r["asset_code"],
                        r["borrower_name"], r["id_number"], r["qty"],
                        r["loan_date"], r["due_date"],
                        r["return_date"] or "–", r["status"], r["petugas_name"]
                    ])
            messagebox.showinfo("✅ Sukses",f"Laporan diekspor ke:\n{path}")
        except Exception as e:
            messagebox.showerror("Error",str(e))
