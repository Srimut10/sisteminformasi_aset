"""Halaman Login – Admin / Petugas saja."""
import tkinter as tk
from tkinter import messagebox
from views.style import *
from models import user_model


class LoginView(tk.Tk):
    def __init__(self, on_success):
        super().__init__()
        self.on_success = on_success
        self.title("SIMAP – Login")
        self.geometry("860x540")
        self.resizable(False, False)
        self.configure(bg=SIDEBAR_BG)
        self._entry_widgets = []
        self._center()
        self._build()

    def _center(self):
        self.update_idletasks()
        w, h = 860, 540
        x = (self.winfo_screenwidth()  - w) // 2
        y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build(self):
        # ── Kiri: branding ────────────────────────────────
        left = tk.Frame(self, bg=SIDEBAR_BG, width=380)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        tk.Frame(left, bg=PRIMARY, height=4).pack(fill="x")

        center_v = tk.Frame(left, bg=SIDEBAR_BG)
        center_v.place(relx=0.5, rely=0.45, anchor="center")

        tk.Label(center_v, text="🏛",
                 font=("Segoe UI Emoji", 52),
                 bg=SIDEBAR_BG, fg=TEXT_WHITE).pack(pady=(0, 8))
        tk.Label(center_v, text="SIMAP",
                 font=(FONT_FAMILY, 32, "bold"),
                 bg=SIDEBAR_BG, fg=TEXT_WHITE).pack()
        tk.Label(center_v,
                 text="Sistem Informasi Manajemen\nPeminjaman Aset Kampus",
                 font=(FONT_FAMILY, 11),
                 bg=SIDEBAR_BG, fg=SIDEBAR_FG, justify="center").pack(pady=(8, 28))

        for feat in ["📦  Kelola Data Barang",
                     "📋  Proses Peminjaman",
                     "📥  Proses Pengembalian",
                     "📱  Scan QR Code",
                     "📊  Laporan & Statistik"]:
            pill = tk.Frame(center_v, bg=SIDEBAR_ITEM)
            pill.pack(fill="x", pady=3, ipadx=12, ipady=6)
            tk.Label(pill, text=feat, font=(FONT_FAMILY, 10),
                     bg=SIDEBAR_ITEM, fg=SIDEBAR_FG).pack(anchor="w", padx=12)

        tk.Label(left, text="v2.0  •  2024",
                 font=FONT_SMALL, bg=SIDEBAR_BG,
                 fg=SIDEBAR_FG).place(relx=0.5, rely=0.97, anchor="s")

        # ── Kanan: form ───────────────────────────────────
        right = tk.Frame(self, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        form_wrap = tk.Frame(right, bg=BG)
        form_wrap.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(form_wrap, text="Selamat Datang 👋",
                 font=(FONT_FAMILY, 22, "bold"),
                 fg=TEXT_DARK, bg=BG).pack(anchor="w")
        tk.Label(form_wrap,
                 text="Masuk menggunakan akun operator.",
                 font=FONT_NORMAL, fg=TEXT_MUTED, bg=BG).pack(anchor="w", pady=(4, 24))

        # Card form
        form_card = tk.Frame(form_wrap, bg=CARD_BG,
                             highlightbackground=CARD_BORDER,
                             highlightthickness=1)
        form_card.pack(fill="x")
        tk.Frame(form_card, bg=PRIMARY, height=3).pack(fill="x")

        inner = tk.Frame(form_card, bg=CARD_BG, padx=32, pady=28)
        inner.pack(fill="x")

        # Username
        tk.Label(inner, text="USERNAME",
                 font=(FONT_FAMILY, 9, "bold"),
                 fg=TEXT_MUTED, bg=CARD_BG).pack(anchor="w")
        self.var_user = tk.StringVar()
        self._make_input(inner, self.var_user, "Masukkan username…")

        tk.Frame(inner, bg=BG, height=14).pack()

        # Password
        tk.Label(inner, text="PASSWORD",
                 font=(FONT_FAMILY, 9, "bold"),
                 fg=TEXT_MUTED, bg=CARD_BG).pack(anchor="w")
        self.var_pass = tk.StringVar()
        self._make_input(inner, self.var_pass, "Masukkan password…", show="●")

        tk.Frame(inner, bg=BG, height=20).pack()

        btn = tk.Button(
            inner, text="  MASUK  →",
            font=(FONT_FAMILY, 11, "bold"),
            bg=PRIMARY, fg=TEXT_WHITE,
            relief="flat", cursor="hand2",
            pady=12, bd=0,
            activebackground=PRIMARY_HOVER,
            activeforeground=TEXT_WHITE,
            command=self._do_login
        )
        btn.pack(fill="x")
        btn.bind("<Enter>", lambda e: btn.config(bg=PRIMARY_HOVER))
        btn.bind("<Leave>", lambda e: btn.config(bg=PRIMARY))

        tk.Label(inner, text="Default: admin  /  admin123",
                 font=FONT_SMALL, fg=TEXT_MUTED, bg=CARD_BG).pack(pady=(14, 0))

        self.bind("<Return>", lambda e: self._do_login())
        self._entry_widgets[0].focus_set()

    def _make_input(self, parent, var, placeholder, show=None):
        frame = tk.Frame(parent, bg=CARD_BG,
                         highlightbackground=BORDER,
                         highlightthickness=1)
        frame.pack(fill="x", pady=(4, 0))
        opts = dict(textvariable=var, font=(FONT_FAMILY, 11),
                    relief="flat", bd=0, bg=CARD_BG,
                    fg=TEXT_DARK, insertbackground=PRIMARY)
        if show:
            opts["show"] = show
        e = tk.Entry(frame, **opts)
        e.pack(fill="x", padx=12, pady=10)
        e.bind("<FocusIn>",
               lambda _: frame.config(highlightbackground=BORDER_FOCUS,
                                      highlightthickness=2))
        e.bind("<FocusOut>",
               lambda _: frame.config(highlightbackground=BORDER,
                                      highlightthickness=1))
        self._entry_widgets.append(e)
        return frame

    def _do_login(self):
        u = self.var_user.get().strip()
        p = self.var_pass.get().strip()
        if not u or not p:
            messagebox.showwarning("Peringatan", "Username dan password wajib diisi.")
            return
        user = user_model.login(u, p)
        if user:
            self.destroy()
            self.on_success(user, "admin")
        else:
            messagebox.showerror("Login Gagal", "Username atau password salah.")
