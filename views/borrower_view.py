"""Halaman Kelola Data Peminjam – tanpa email & akun login."""
import tkinter as tk
from tkinter import messagebox
from views.style import *
from views.widgets import (make_btn, make_entry, make_combo,
                            make_table, fill_table, card, field_label)
from models import borrower_model


class BorrowerView(tk.Frame):
    def __init__(self, parent, user, **kw):
        super().__init__(parent, bg=BG, **kw)
        self.user        = user
        self.selected_id = None
        self._build()
        self.load_data()

    # ── UI ──────────────────────────────────────────────────
    def _build(self):
        pane = tk.PanedWindow(self, orient="horizontal",
                              bg=BG, sashrelief="flat", sashwidth=6)
        pane.pack(fill="both", expand=True, padx=PAD_LG, pady=PAD_LG)

        # ── Kiri: tabel ──────────────────────────────────
        left_card = card(self, title="👥  Daftar Peminjam",
                         accent_color=SECONDARY)

        bar = tk.Frame(left_card, bg=CARD_BG, padx=PAD, pady=10)
        bar.pack(fill="x")
        self.var_search = tk.StringVar()
        self.var_search.trace_add("write", lambda *_: self.load_data())
        make_entry(bar, self.var_search, width=22).pack(side="left")
        make_btn(bar, "+ Tambah", self._clear_form,
                 color=SUCCESS, width=10).pack(side="right", padx=2)
        make_btn(bar, "🗑  Hapus", self._delete,
                 color=DANGER, width=10).pack(side="right", padx=2)

        cols = ["ID", "NIM/NIP", "Nama Lengkap", "Tipe", "Fakultas", "No. HP"]
        tbl_frame, self.tree = make_table(
            left_card, cols,
            col_widths={"ID": 45, "NIM/NIP": 120, "Nama Lengkap": 200,
                        "Tipe": 100, "Fakultas": 170, "No. HP": 120},
            height=20
        )
        tbl_frame.pack(fill="both", expand=True, padx=PAD, pady=(0, PAD))
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        # ── Kanan: form ───────────────────────────────────
        right_card = card(self, title="✏️  Form Peminjam",
                          accent_color=SECONDARY)
        f = tk.Frame(right_card, bg=CARD_BG, padx=PAD_LG, pady=PAD)
        f.pack(fill="both", expand=True)

        self.lbl_header = tk.Label(f, text="PEMINJAM BARU",
                                   font=(FONT_FAMILY, 11, "bold"),
                                   fg=SECONDARY, bg=CARD_BG)
        self.lbl_header.pack(anchor="w", pady=(0, PAD))

        self.var_idnum   = self._field(f, "NIM / NIP *")
        self.var_name    = self._field(f, "NAMA LENGKAP *")
        self.var_faculty = self._field(f, "FAKULTAS / PRODI")
        self.var_phone   = self._field(f, "NO. HP")

        field_label(f, "TIPE *").pack(anchor="w", pady=(PAD_SM, 2))
        self.var_type = tk.StringVar(value="Mahasiswa")
        make_combo(f, ["Mahasiswa", "Dosen", "Staff"],
                   self.var_type, width=30).pack(fill="x")

        btn_row = tk.Frame(f, bg=CARD_BG, pady=PAD_LG)
        btn_row.pack(fill="x")
        make_btn(btn_row, "💾  Simpan", self._save,
                 color=PRIMARY, width=14).pack(side="left", padx=(0, 8))
        make_btn(btn_row, "✖  Batal", self._clear_form,
                 color=BG_DARK, fg=TEXT_BODY, width=10).pack(side="left")

        pane.add(left_card,  minsize=480, stretch="always")
        pane.add(right_card, minsize=300, stretch="never")

    def _field(self, parent, label):
        field_label(parent, label).pack(anchor="w", pady=(PAD_SM, 2))
        var = tk.StringVar()
        make_entry(parent, var, width=30).pack(fill="x", pady=(0, PAD_SM))
        return var

    # ── Data ────────────────────────────────────────────────
    def load_data(self):
        rows = borrower_model.get_all(self.var_search.get())
        cols = ["ID", "NIM/NIP", "Nama Lengkap", "Tipe", "Fakultas", "No. HP"]
        mapped = [{
            "ID":           r["id"],
            "NIM/NIP":      r["id_number"],
            "Nama Lengkap": r["full_name"],
            "Tipe":         r["type"],
            "Fakultas":     r["faculty"] or "–",
            "No. HP":       r["phone"]   or "–",
        } for r in rows]
        fill_table(self.tree, mapped, cols)

    def _on_select(self, _=None):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0])["values"]
        b = borrower_model.get_by_id(vals[0])
        if not b:
            return
        self.selected_id = b["id"]
        self.var_idnum.set(b["id_number"])
        self.var_name.set(b["full_name"])
        self.var_faculty.set(b["faculty"] or "")
        self.var_phone.set(b["phone"]    or "")
        self.var_type.set(b["type"])
        self.lbl_header.config(text=f"Edit: {b['full_name']}")

    def _clear_form(self):
        self.selected_id = None
        for v in [self.var_idnum, self.var_name,
                  self.var_faculty, self.var_phone]:
            v.set("")
        self.var_type.set("Mahasiswa")
        self.lbl_header.config(text="PEMINJAM BARU")

    def _save(self):
        idnum = self.var_idnum.get().strip()
        name  = self.var_name.get().strip()

        if not idnum:
            messagebox.showwarning("Validasi", "NIM/NIP wajib diisi."); return
        if not name:
            messagebox.showwarning("Validasi", "Nama wajib diisi."); return

        try:
            if self.selected_id:
                borrower_model.update(
                    self.selected_id, idnum, name,
                    self.var_type.get(),
                    self.var_faculty.get().strip(),
                    self.var_phone.get().strip(),
                    ""   # email kosong
                )
                messagebox.showinfo("✅ Sukses", "Data peminjam diperbarui.")
            else:
                borrower_model.add(
                    idnum, name, self.var_type.get(),
                    self.var_faculty.get().strip(),
                    self.var_phone.get().strip(),
                    ""   # email kosong
                )
                messagebox.showinfo("✅ Sukses", "Peminjam berhasil ditambahkan.")
        except Exception as e:
            messagebox.showerror("Error", str(e)); return

        self._clear_form()
        self.load_data()

    def _delete(self):
        if not self.selected_id:
            messagebox.showwarning("Peringatan", "Pilih peminjam terlebih dahulu."); return
        if not messagebox.askyesno("Konfirmasi", "Hapus data peminjam ini?"): return
        try:
            borrower_model.delete(self.selected_id)
            messagebox.showinfo("Sukses", "Peminjam dihapus.")
        except Exception as e:
            messagebox.showerror("Error", f"Tidak dapat hapus:\n{e}")
        self._clear_form()
        self.load_data()
