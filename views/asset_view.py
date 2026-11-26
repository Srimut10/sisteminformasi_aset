"""Halaman Kelola Data Barang – layout modern."""
import tkinter as tk
from tkinter import messagebox
from views.style import *
from views.widgets import (make_btn, make_entry, make_combo,
                            make_table, fill_table, card,
                            field_label, badge)
from models import asset_model, category_model


class AssetView(tk.Frame):
    def __init__(self, parent, user, **kw):
        super().__init__(parent, bg=BG, **kw)
        self.user = user
        self.selected_id = None
        self._build()
        self.load_data()

    def _build(self):
        pane = tk.PanedWindow(self, orient="horizontal",
                              bg=BG, sashrelief="flat",
                              sashwidth=6, sashpad=0)
        pane.pack(fill="both", expand=True, padx=PAD_LG, pady=PAD_LG)

        # ── Kiri: tabel ──────────────────────────────────
        left_card = card(self, title="📦  Daftar Barang",
                         accent_color=PRIMARY)

        toolbar = tk.Frame(left_card, bg=CARD_BG, padx=PAD, pady=10)
        toolbar.pack(fill="x")

        self.var_search = tk.StringVar()
        self.var_search.trace_add("write", lambda *_: self.load_data())
        srch_frame = make_entry(toolbar, self.var_search, width=22)
        srch_frame.pack(side="left", padx=(0, 8))

        # Placeholder
        srch_frame.entry.insert(0, "🔍  Cari barang…")
        srch_frame.entry.config(fg=TEXT_MUTED)
        srch_frame.entry.bind("<FocusIn>",  self._clear_placeholder)
        srch_frame.entry.bind("<FocusOut>", self._restore_placeholder)

        make_btn(toolbar, "+ Tambah", self._clear_form,
                 color=SUCCESS, width=10).pack(side="right", padx=2)
        make_btn(toolbar, "🗑  Hapus", self._delete,
                 color=DANGER, width=10).pack(side="right", padx=2)
        make_btn(toolbar, "📱  QR Code", self._show_qr,
                 color=SECONDARY, width=11).pack(side="right", padx=2)

        cols = ["ID","Kode","Nama Barang","Kategori",
                "Total","Tersedia","Kondisi","Status","Lokasi"]
        tbl_frame, self.tree = make_table(
            left_card, cols,
            col_widths={"ID":40,"Kode":90,"Nama Barang":170,"Kategori":100,
                        "Total":55,"Tersedia":65,"Kondisi":85,"Status":85,"Lokasi":100},
            height=20
        )
        tbl_frame.pack(fill="both", expand=True, padx=PAD, pady=(0,PAD))
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        # ── Kanan: form ───────────────────────────────────
        right_card = card(self, title="✏️  Form Barang",
                          accent_color=SECONDARY)

        f = tk.Frame(right_card, bg=CARD_BG, padx=PAD_LG, pady=PAD)
        f.pack(fill="both", expand=True)

        self.lbl_code = tk.Label(f, text="BARANG BARU",
                                 font=(FONT_FAMILY, 11, "bold"),
                                 fg=PRIMARY, bg=CARD_BG)
        self.lbl_code.pack(anchor="w", pady=(0, PAD))

        # Fields
        self.var_name = self._field(f, "NAMA BARANG *")
        self.var_loc  = self._field(f, "LOKASI")

        # Kategori
        field_label(f, "KATEGORI *").pack(anchor="w", pady=(PAD_SM, 2))
        self.var_cat = tk.StringVar()
        self.combo_cat = make_combo(f, [], self.var_cat, width=30)
        self.combo_cat.pack(fill="x", pady=(0, PAD_SM))
        self._reload_cats()

        # Qty + Kondisi berdampingan
        row2 = tk.Frame(f, bg=CARD_BG)
        row2.pack(fill="x")
        row2.grid_columnconfigure(0, weight=1)
        row2.grid_columnconfigure(1, weight=1)

        lq = tk.Frame(row2, bg=CARD_BG)
        lq.grid(row=0, column=0, sticky="ew", padx=(0,6))
        field_label(lq, "TOTAL QTY *").pack(anchor="w")
        self.var_qty = tk.StringVar(value="1")
        make_entry(lq, self.var_qty, width=10).pack(fill="x")

        lc = tk.Frame(row2, bg=CARD_BG)
        lc.grid(row=0, column=1, sticky="ew")
        field_label(lc, "KONDISI *").pack(anchor="w")
        self.var_cond = tk.StringVar(value="Baik")
        make_combo(lc, ["Baik","Perbaikan","Rusak"], self.var_cond, width=14).pack(fill="x")

        # Deskripsi
        field_label(f, "DESKRIPSI").pack(anchor="w", pady=(PAD, 2))
        self.txt_desc = tk.Text(f, height=4, font=FONT_NORMAL,
                                relief="flat", bd=0, bg=SURFACE,
                                fg=TEXT_BODY, insertbackground=PRIMARY,
                                padx=10, pady=8,
                                highlightbackground=BORDER,
                                highlightthickness=1)
        self.txt_desc.pack(fill="x")

        # Tombol
        btn_row = tk.Frame(f, bg=CARD_BG, pady=PAD_LG)
        btn_row.pack(fill="x")
        make_btn(btn_row, "💾  Simpan", self._save,
                 color=PRIMARY, width=14).pack(side="left", padx=(0,8))
        make_btn(btn_row, "✖  Batal", self._clear_form,
                 color=BG_DARK, fg=TEXT_BODY, width=10).pack(side="left")

        pane.add(left_card,  minsize=520, stretch="always")
        pane.add(right_card, minsize=320, stretch="never")

    # ── Helpers ─────────────────────────────────────────────
    def _field(self, parent, label_text):
        field_label(parent, label_text).pack(anchor="w", pady=(PAD_SM, 2))
        var = tk.StringVar()
        make_entry(parent, var, width=30).pack(fill="x", pady=(0, PAD_SM))
        return var

    def _reload_cats(self):
        cats = category_model.get_all()
        self.cat_map = {c["name"]: c["id"] for c in cats}
        self.combo_cat["values"] = list(self.cat_map.keys())
        if cats:
            self.var_cat.set(cats[0]["name"])

    def _clear_placeholder(self, _):
        e = self.tree.master  # not used here
        entry = self.var_search
        # handled by var trace

    def _restore_placeholder(self, _):
        pass

    def load_data(self):
        rows = asset_model.get_all(self.var_search.get().replace("🔍  Cari barang…","").strip())
        cols = ["ID","Kode","Nama Barang","Kategori",
                "Total","Tersedia","Kondisi","Status","Lokasi"]
        mapped = [{
            "ID": r["id"], "Kode": r["asset_code"],
            "Nama Barang": r["name"], "Kategori": r["category_name"],
            "Total": r["total_qty"], "Tersedia": r["available_qty"],
            "Kondisi": r["condition_status"], "Status": r["item_status"],
            "Lokasi": r["location"] or "-"
        } for r in rows]
        fill_table(self.tree, mapped, cols)

    def _on_select(self, _=None):
        sel = self.tree.selection()
        if not sel: return
        vals = self.tree.item(sel[0])["values"]
        a = asset_model.get_by_id(vals[0])
        if not a: return
        self.selected_id = a["id"]
        self.var_name.set(a["name"])
        self.var_loc.set(a["location"] or "")
        self.var_qty.set(a["total_qty"])
        self.var_cond.set(a["condition_status"])
        self.var_cat.set(a["category_name"])
        self.txt_desc.delete("1.0","end")
        self.txt_desc.insert("1.0", a["description"] or "")
        self.lbl_code.config(text=f"Kode: {a['asset_code']}", fg=PRIMARY)

    def _clear_form(self):
        self.selected_id = None
        self.var_name.set(""); self.var_loc.set("")
        self.var_qty.set("1"); self.var_cond.set("Baik")
        self.txt_desc.delete("1.0","end")
        self.lbl_code.config(text="BARANG BARU", fg=PRIMARY)
        self._reload_cats()

    def _save(self):
        name = self.var_name.get().strip()
        cat  = self.var_cat.get()
        loc  = self.var_loc.get().strip()
        desc = self.txt_desc.get("1.0","end").strip()
        cond = self.var_cond.get()
        if not name:
            messagebox.showwarning("Validasi","Nama barang wajib diisi."); return
        if cat not in self.cat_map:
            messagebox.showwarning("Validasi","Pilih kategori yang valid."); return
        try:
            qty = int(self.var_qty.get())
            if qty < 1: raise ValueError
        except ValueError:
            messagebox.showwarning("Validasi","Total qty harus angka ≥ 1."); return

        cat_id = self.cat_map[cat]
        try:
            if self.selected_id:
                asset_model.update(self.selected_id,name,cat_id,qty,cond,loc,desc)
                messagebox.showinfo("✅ Sukses","Data barang berhasil diperbarui.")
            else:
                code = asset_model.add(name,cat_id,qty,cond,loc,desc)
                messagebox.showinfo("✅ Sukses",f"Barang ditambahkan.\nKode: {code}")
        except Exception as e:
            messagebox.showerror("Error",str(e)); return
        self._clear_form(); self.load_data()

    def _delete(self):
        if not self.selected_id:
            messagebox.showwarning("Peringatan","Pilih barang terlebih dahulu."); return
        if not messagebox.askyesno("Konfirmasi","Hapus barang ini?"): return
        try:
            asset_model.delete(self.selected_id)
            messagebox.showinfo("Sukses","Barang dihapus.")
        except Exception as e:
            messagebox.showerror("Error",f"Tidak dapat hapus:\n{e}")
        self._clear_form(); self.load_data()

    def _show_qr(self):
        if not self.selected_id:
            messagebox.showwarning("Peringatan","Pilih barang terlebih dahulu."); return
        asset = asset_model.get_by_id(self.selected_id)
        if not asset: return
        from views.qr_dialog import QRShowDialog
        QRShowDialog(self, asset)
