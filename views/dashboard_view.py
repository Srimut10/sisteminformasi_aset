"""Dashboard – statistik + tabel peminjaman aktif."""
import tkinter as tk
from tkinter import ttk
from views.style import *
from views.widgets import stat_card, make_table, fill_table, make_btn, card
from models import loan_model


class DashboardView(tk.Frame):
    def __init__(self, parent, user, **kw):
        super().__init__(parent, bg=BG, **kw)
        self.user = user
        self._populate()

    # ── Build konten langsung di self ────────────────────
    def _populate(self):
        loan_model.update_overdue()
        data = loan_model.dashboard_summary()

        # ── Header ───────────────────────────────────────
        hdr = tk.Frame(self, bg=BG)
        hdr.pack(fill="x", padx=PAD_XL, pady=(PAD_LG, PAD_SM))

        tk.Label(hdr,
                 text=f"Halo, {self.user['full_name']} 👋",
                 font=(FONT_FAMILY, 18, "bold"),
                 fg=TEXT_DARK, bg=BG).pack(side="left")

        make_btn(hdr, "🔄  Refresh", self._refresh,
                 color=PRIMARY, width=12).pack(side="right")

        tk.Label(self,
                 text="Ringkasan data sistem hari ini.",
                 font=FONT_NORMAL, fg=TEXT_MUTED, bg=BG
                 ).pack(anchor="w", padx=PAD_XL, pady=(0, PAD_LG))

        # ── Stat cards ───────────────────────────────────
        stats_data = [
            ("📦", "Total Barang",    data["total_assets"],    PRIMARY),
            ("✅", "Tersedia",        data["total_tersedia"],  SUCCESS),
            ("🔄", "Sedang Dipinjam", data["total_dipinjam"],  ACCENT),
            ("⚠️",  "Terlambat",      data["total_terlambat"], DANGER),
            ("👥", "Total Peminjam",  data["total_peminjam"],  SECONDARY),
        ]

        grid = tk.Frame(self, bg=BG)
        grid.pack(fill="x", padx=PAD_XL, pady=(0, PAD_LG))

        for col_idx, (icon, label, val, color) in enumerate(stats_data):
            sc = stat_card(grid, icon, label, val, color)
            sc.grid(row=0, column=col_idx, padx=6, pady=4, sticky="nsew")
            grid.grid_columnconfigure(col_idx, weight=1)

        # ── Tabel peminjaman aktif ────────────────────────
        tbl_card = card(self,
                        title="📋  Peminjaman Aktif",
                        subtitle=f"  ({data['total_dipinjam']} aktif, "
                                 f"{data['total_terlambat']} terlambat)",
                        accent_color=PRIMARY)
        tbl_card.pack(fill="both", expand=True,
                      padx=PAD_XL, pady=(0, PAD_XL))

        cols = ["Kode Pinjam", "Barang", "Peminjam",
                "Tgl Pinjam", "Jatuh Tempo", "Status"]
        tbl_frame, self.tree = make_table(
            tbl_card, cols,
            col_widths={"Kode Pinjam": 150, "Barang": 220,
                        "Peminjam": 180, "Tgl Pinjam": 110,
                        "Jatuh Tempo": 110, "Status": 110},
            height=14
        )
        tbl_frame.pack(fill="both", expand=True, padx=PAD, pady=(0, PAD))

        rows = loan_model.get_active()
        mapped = [{
            "Kode Pinjam": r["loan_code"],
            "Barang":      r["asset_name"],
            "Peminjam":    r["borrower_name"],
            "Tgl Pinjam":  str(r["loan_date"]),
            "Jatuh Tempo": str(r["due_date"]),
            "Status":      r["status"],
        } for r in rows]
        fill_table(self.tree, mapped, cols)

    def _refresh(self):
        for w in self.winfo_children():
            w.destroy()
        self._populate()
