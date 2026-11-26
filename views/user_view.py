"""Halaman Kelola User (Admin only)."""
import tkinter as tk
from tkinter import messagebox
from views.style import *
from views.widgets import (make_btn, make_entry, make_combo,
                            make_table, fill_table, card, field_label)
from models import user_model


class UserView(tk.Frame):
    def __init__(self, parent, user, **kw):
        super().__init__(parent, bg=BG, **kw)
        self.current_user = user
        self.selected_id  = None
        self._build()
        self.load_data()

    def _build(self):
        pane = tk.PanedWindow(self, orient="horizontal",
                              bg=BG, sashrelief="flat", sashwidth=6)
        pane.pack(fill="both", expand=True, padx=PAD_LG, pady=PAD_LG)

        # ── Kiri: tabel ──────────────────────────────────
        left_card = card(self, title="👤  Daftar User", accent_color=PRIMARY)

        bar = tk.Frame(left_card, bg=CARD_BG, padx=PAD, pady=10)
        bar.pack(fill="x")
        self.var_search = tk.StringVar()
        self.var_search.trace_add("write", lambda *_: self.load_data())
        make_entry(bar, self.var_search, width=22).pack(side="left")
        make_btn(bar, "+ Tambah", self._clear_form,
                 color=SUCCESS, width=10).pack(side="right", padx=2)
        make_btn(bar, "🗑  Hapus", self._delete,
                 color=DANGER, width=10).pack(side="right", padx=2)

        cols = ["ID", "Username", "Nama Lengkap", "Role", "Dibuat"]
        tbl_frame, self.tree = make_table(
            left_card, cols,
            col_widths={"ID": 40, "Username": 130, "Nama Lengkap": 200,
                        "Role": 100, "Dibuat": 160},
            height=20
        )
        tbl_frame.pack(fill="both", expand=True, padx=PAD, pady=(0, PAD))
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        # ── Kanan: form ───────────────────────────────────
        right_card = card(self, title="✏️  Form User", accent_color=SECONDARY)
        f = tk.Frame(right_card, bg=CARD_BG, padx=PAD_LG, pady=PAD)
        f.pack(fill="both", expand=True)

        self.lbl_header = tk.Label(f, text="USER BARU",
                                   font=(FONT_FAMILY, 11, "bold"),
                                   fg=SECONDARY, bg=CARD_BG)
        self.lbl_header.pack(anchor="w", pady=(0, PAD))

        # Username
        field_label(f, "USERNAME *").pack(anchor="w", pady=(PAD_SM, 2))
        self.var_username = tk.StringVar()
        make_entry(f, self.var_username, width=30).pack(fill="x", pady=(0, PAD_SM))

        # Nama lengkap
        field_label(f, "NAMA LENGKAP *").pack(anchor="w", pady=(PAD_SM, 2))
        self.var_fullname = tk.StringVar()
        make_entry(f, self.var_fullname, width=30).pack(fill="x", pady=(0, PAD_SM))

        # Role
        field_label(f, "ROLE *").pack(anchor="w", pady=(PAD_SM, 2))
        self.var_role = tk.StringVar(value="petugas")
        make_combo(f, ["admin", "petugas"], self.var_role, width=30).pack(fill="x", pady=(0, PAD_SM))

        # Password
        field_label(f, "PASSWORD *").pack(anchor="w", pady=(PAD_SM, 2))
        self.var_pass = tk.StringVar()
        self.entry_pass = make_entry(f, self.var_pass, width=30, show="●")
        self.entry_pass.pack(fill="x", pady=(0, 2))

        # Konfirmasi password
        field_label(f, "KONFIRMASI PASSWORD *").pack(anchor="w", pady=(PAD_SM, 2))
        self.var_pass2 = tk.StringVar()
        make_entry(f, self.var_pass2, width=30, show="●").pack(fill="x", pady=(0, PAD_SM))

        # Info edit
        self.lbl_pass_info = tk.Label(
            f, text="💡 Kosongkan password jika tidak ingin mengubah",
            font=FONT_SMALL, fg=TEXT_MUTED, bg=CARD_BG, anchor="w"
        )
        self.lbl_pass_info.pack(fill="x", pady=(0, PAD))

        # Tombol
        btn_row = tk.Frame(f, bg=CARD_BG, pady=PAD_LG)
        btn_row.pack(fill="x")
        make_btn(btn_row, "💾  Simpan", self._save,
                 color=PRIMARY, width=14).pack(side="left", padx=(0, 8))
        make_btn(btn_row, "✖  Batal", self._clear_form,
                 color=BG_DARK, fg=TEXT_BODY, width=10).pack(side="left")

        pane.add(left_card,  minsize=520, stretch="always")
        pane.add(right_card, minsize=340, stretch="never")

    # ── Logic ───────────────────────────────────────────────
    def load_data(self):
        rows = user_model.get_all()
        srch = self.var_search.get().lower()
        if srch:
            rows = [r for r in rows if
                    srch in r["username"].lower() or
                    srch in r["full_name"].lower()]
        cols = ["ID", "Username", "Nama Lengkap", "Role", "Dibuat"]
        mapped = [{
            "ID": r["id"],
            "Username": r["username"],
            "Nama Lengkap": r["full_name"],
            "Role": r["role"].capitalize(),
            "Dibuat": str(r["created_at"])[:16]
        } for r in rows]
        fill_table(self.tree, mapped, cols)

    def _on_select(self, _=None):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0])["values"]
        rows = user_model.get_all()
        u = next((r for r in rows if r["id"] == int(vals[0])), None)
        if not u:
            return
        self.selected_id = u["id"]
        self.var_username.set(u["username"])
        self.var_fullname.set(u["full_name"])
        self.var_role.set(u["role"])
        self.var_pass.set("")
        self.var_pass2.set("")
        self.lbl_header.config(text=f"Edit: {u['full_name']}")
        self.lbl_pass_info.config(
            text="💡 Kosongkan password jika tidak ingin mengubah"
        )

    def _clear_form(self):
        self.selected_id = None
        self.var_username.set("")
        self.var_fullname.set("")
        self.var_role.set("petugas")
        self.var_pass.set("")
        self.var_pass2.set("")
        self.lbl_header.config(text="USER BARU")
        self.lbl_pass_info.config(text="")

    def _save(self):
        username = self.var_username.get().strip()
        fullname = self.var_fullname.get().strip()
        role     = self.var_role.get()
        pw1      = self.var_pass.get()
        pw2      = self.var_pass2.get()

        if not username:
            messagebox.showwarning("Validasi", "Username wajib diisi."); return
        if not fullname:
            messagebox.showwarning("Validasi", "Nama lengkap wajib diisi."); return

        # Validasi password
        if self.selected_id is None:
            # Mode tambah – password wajib
            if not pw1:
                messagebox.showwarning("Validasi", "Password wajib diisi untuk user baru."); return
            if pw1 != pw2:
                messagebox.showwarning("Validasi", "Password dan konfirmasi tidak sama."); return
        else:
            # Mode edit – password opsional
            if pw1 and pw1 != pw2:
                messagebox.showwarning("Validasi", "Password dan konfirmasi tidak sama."); return

        # Proteksi: jangan hapus role admin diri sendiri
        if (self.selected_id == self.current_user["id"]
                and role != "admin"
                and self.current_user["role"] == "admin"):
            messagebox.showwarning("Peringatan",
                                   "Anda tidak dapat mengubah role akun Anda sendiri.")
            return

        try:
            if self.selected_id:
                user_model.update_user(
                    self.selected_id, fullname, role,
                    pw1 if pw1 else None
                )
                messagebox.showinfo("✅ Sukses", "Data user berhasil diperbarui.")
            else:
                user_model.add_user(username, pw1, fullname, role)
                messagebox.showinfo("✅ Sukses", f"User '{username}' berhasil ditambahkan.")
        except Exception as e:
            messagebox.showerror("Error", str(e)); return

        self._clear_form()
        self.load_data()

    def _delete(self):
        if not self.selected_id:
            messagebox.showwarning("Peringatan", "Pilih user yang akan dihapus."); return
        if self.selected_id == self.current_user["id"]:
            messagebox.showwarning("Peringatan", "Tidak dapat menghapus akun Anda sendiri.")
            return
        if not messagebox.askyesno("Konfirmasi", "Hapus user ini?"): return
        try:
            user_model.delete_user(self.selected_id)
            messagebox.showinfo("Sukses", "User dihapus.")
        except Exception as e:
            messagebox.showerror("Error", f"Tidak dapat hapus:\n{e}")
        self._clear_form()
        self.load_data()
