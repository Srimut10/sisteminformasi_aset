"""Jendela utama – sidebar modern dark + topbar + content."""
import tkinter as tk
from tkinter import messagebox
from views.style import *


NAV_ITEMS = [
    ("🏠", "Dashboard",          "dashboard"),
    ("📦", "Kelola Barang",       "assets"),
    ("👥", "Data Peminjam",       "borrowers"),
    ("📋", "Proses Peminjaman",   "loans"),
    ("📥", "Proses Pengembalian", "returns"),
    ("📊", "Laporan",             "reports"),
]

# Hanya tampil untuk admin
NAV_ADMIN_ONLY = [
    ("🔑", "Kelola User", "users"),
]


class MainWindow(tk.Tk):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.title("SIMAP – Peminjaman Aset Kampus")
        self.state("zoomed")
        self.configure(bg=BG)
        self.minsize(1100, 680)

        self._active_key  = None
        self._nav_buttons = {}
        self._build()
        self._show_page("dashboard")

    # ── Layout ──────────────────────────────────────────────
    def _build(self):
        # Sidebar
        self.sidebar = tk.Frame(self, bg=SIDEBAR_BG, width=240)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Main area (topbar + content)
        main = tk.Frame(self, bg=BG)
        main.pack(side="left", fill="both", expand=True)

        self._build_sidebar()
        self._build_topbar(main)

        self.content = tk.Frame(main, bg=BG)
        self.content.pack(fill="both", expand=True)

    # ── Sidebar ─────────────────────────────────────────────
    def _build_sidebar(self):
        sb = self.sidebar

        # Accent line
        tk.Frame(sb, bg=PRIMARY, height=3).pack(fill="x")

        # Logo
        logo_f = tk.Frame(sb, bg=SIDEBAR_BG, pady=24)
        logo_f.pack(fill="x")
        tk.Label(logo_f, text="🏛  SIMAP",
                 font=(FONT_FAMILY, 15, "bold"),
                 bg=SIDEBAR_BG, fg=TEXT_WHITE).pack()
        tk.Label(logo_f, text="Peminjaman Aset Kampus",
                 font=(FONT_FAMILY, 8),
                 bg=SIDEBAR_BG, fg=SIDEBAR_FG).pack(pady=(2, 0))

        tk.Frame(sb, bg=SIDEBAR_ITEM, height=1).pack(fill="x", padx=20)

        # Nav items (semua user)
        nav_wrap = tk.Frame(sb, bg=SIDEBAR_BG, pady=12)
        nav_wrap.pack(fill="x")
        for icon, label, key in NAV_ITEMS:
            self._nav_btn(nav_wrap, icon, label, key)

        # Nav items (admin only)
        if self.user["role"] == "admin":
            tk.Frame(sb, bg=SIDEBAR_ITEM, height=1).pack(fill="x", padx=20, pady=4)
            tk.Label(sb, text="  ADMIN",
                     font=(FONT_FAMILY, 8, "bold"),
                     fg=SIDEBAR_FG, bg=SIDEBAR_BG,
                     anchor="w").pack(fill="x", padx=20, pady=(0, 4))
            admin_wrap = tk.Frame(sb, bg=SIDEBAR_BG)
            admin_wrap.pack(fill="x")
            for icon, label, key in NAV_ADMIN_ONLY:
                self._nav_btn(admin_wrap, icon, label, key)

        # Spacer
        tk.Frame(sb, bg=SIDEBAR_BG).pack(fill="both", expand=True)

        # User card
        user_f = tk.Frame(sb, bg=SIDEBAR_ITEM, padx=16, pady=12)
        user_f.pack(fill="x")
        tk.Label(user_f, text="👤  " + self.user["full_name"],
                 font=(FONT_FAMILY, 10, "bold"),
                 bg=SIDEBAR_ITEM, fg=TEXT_WHITE,
                 anchor="w", wraplength=180).pack(fill="x")
        tk.Label(user_f, text=self.user["role"].capitalize(),
                 font=FONT_SMALL,
                 bg=SIDEBAR_ITEM, fg=SIDEBAR_FG,
                 anchor="w").pack(fill="x")

        # Logout
        logout = tk.Button(
            sb, text="  🚪  Logout",
            font=FONT_BTN, bg=SIDEBAR_BG, fg=DANGER,
            relief="flat", cursor="hand2", pady=14, anchor="w",
            padx=20, bd=0,
            activebackground=SIDEBAR_ITEM,
            activeforeground=DANGER,
            command=self._logout
        )
        logout.pack(fill="x")
        logout.bind("<Enter>", lambda e: logout.config(bg=SIDEBAR_ITEM))
        logout.bind("<Leave>", lambda e: logout.config(bg=SIDEBAR_BG))

    def _nav_btn(self, parent, icon, label, key):
        f = tk.Frame(parent, bg=SIDEBAR_BG, cursor="hand2")
        f.pack(fill="x", padx=12, pady=2)

        inner = tk.Frame(f, bg=SIDEBAR_BG, padx=12, pady=10)
        inner.pack(fill="x")

        icon_lbl = tk.Label(inner, text=icon,
                            font=("Segoe UI Emoji", 13),
                            bg=SIDEBAR_BG, fg=SIDEBAR_FG)
        icon_lbl.pack(side="left")

        text_lbl = tk.Label(inner, text=f"  {label}",
                            font=FONT_NAV,
                            bg=SIDEBAR_BG, fg=SIDEBAR_FG,
                            anchor="w")
        text_lbl.pack(side="left", fill="x", expand=True)

        def on_click():
            self._show_page(key)
        def on_enter(_):
            if self._active_key != key:
                f.config(bg=SIDEBAR_HOVER)
                inner.config(bg=SIDEBAR_HOVER)
                for w in inner.winfo_children():
                    w.config(bg=SIDEBAR_HOVER)
        def on_leave(_):
            if self._active_key != key:
                f.config(bg=SIDEBAR_BG)
                inner.config(bg=SIDEBAR_BG)
                for w in inner.winfo_children():
                    w.config(bg=SIDEBAR_BG)

        for widget in [f, inner, icon_lbl, text_lbl]:
            widget.bind("<Button-1>", lambda e, k=key: self._show_page(k))
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)

        self._nav_buttons[key] = {
            "frame": f, "inner": inner,
            "icon": icon_lbl, "text": text_lbl
        }

    def _set_active_nav(self, key):
        # Reset semua ke default
        for k, widgets in self._nav_buttons.items():
            # Frame tidak punya fg — set bg saja
            widgets["frame"].config(bg=SIDEBAR_BG)
            widgets["inner"].config(bg=SIDEBAR_BG)
            # Label boleh set fg
            widgets["icon"].config(bg=SIDEBAR_BG, fg=SIDEBAR_FG,
                                   font=("Segoe UI Emoji", 13))
            widgets["text"].config(bg=SIDEBAR_BG, fg=SIDEBAR_FG,
                                   font=FONT_NAV)

        # Aktifkan yang dipilih
        w = self._nav_buttons[key]
        w["frame"].config(bg=SIDEBAR_ACTIVE)
        w["inner"].config(bg=SIDEBAR_ACTIVE)
        w["icon"].config(bg=SIDEBAR_ACTIVE, fg=TEXT_WHITE)
        w["text"].config(bg=SIDEBAR_ACTIVE, fg=TEXT_WHITE,
                         font=(FONT_FAMILY, 10, "bold"))

    # ── Topbar ──────────────────────────────────────────────
    def _build_topbar(self, parent):
        topbar = tk.Frame(parent, bg=CARD_BG, height=58,
                          highlightbackground=CARD_BORDER,
                          highlightthickness=1)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)

        self.lbl_page_title = tk.Label(
            topbar, text="Dashboard",
            font=(FONT_FAMILY, 14, "bold"),
            fg=TEXT_DARK, bg=CARD_BG
        )
        self.lbl_page_title.pack(side="left", padx=PAD_LG)

        # Right: tanggal + nama user
        right = tk.Frame(topbar, bg=CARD_BG)
        right.pack(side="right", padx=PAD_LG)

        import datetime
        today = datetime.date.today().strftime("%A, %d %B %Y")
        tk.Label(right, text=f"📅  {today}",
                 font=FONT_SMALL, fg=TEXT_MUTED,
                 bg=CARD_BG).pack(side="left", padx=PAD)

        # Separator
        tk.Frame(right, bg=BORDER, width=1).pack(side="left", fill="y", pady=14)

        # Avatar + name
        av = tk.Frame(right, bg=PRIMARY, width=32, height=32)
        av.pack(side="left", padx=(PAD, 4))
        av.pack_propagate(False)
        tk.Label(av, text=self.user["full_name"][0].upper(),
                 font=(FONT_FAMILY, 11, "bold"),
                 bg=PRIMARY, fg=TEXT_WHITE).place(relx=.5, rely=.5, anchor="center")
        tk.Label(right, text=self.user["full_name"],
                 font=FONT_BOLD, fg=TEXT_DARK,
                 bg=CARD_BG).pack(side="left")

    # ── Halaman ─────────────────────────────────────────────
    _PAGE_TITLES = {
        "dashboard": "Dashboard",
        "assets":    "Kelola Barang",
        "borrowers": "Data Peminjam",
        "loans":     "Proses Peminjaman",
        "returns":   "Proses Pengembalian",
        "reports":   "Laporan",
        "users":     "Kelola User",
    }

    def _show_page(self, key: str):
        # Blokir akses halaman admin untuk non-admin
        admin_pages = {"users"}
        if key in admin_pages and self.user["role"] != "admin":
            from tkinter import messagebox
            messagebox.showerror("Akses Ditolak",
                                 "Halaman ini hanya dapat diakses oleh Admin.")
            return

        self._active_key = key
        self._set_active_nav(key)
        self.lbl_page_title.config(text=self._PAGE_TITLES.get(key, key))

        for w in self.content.winfo_children():
            w.destroy()

        if key == "dashboard":
            from views.dashboard_view import DashboardView
            page = DashboardView(self.content, self.user)
        elif key == "assets":
            from views.asset_view import AssetView
            page = AssetView(self.content, self.user)
        elif key == "borrowers":
            from views.borrower_view import BorrowerView
            page = BorrowerView(self.content, self.user)
        elif key == "loans":
            from views.loan_view import LoanView
            page = LoanView(self.content, self.user)
        elif key == "returns":
            from views.return_view import ReturnView
            page = ReturnView(self.content, self.user)
        elif key == "reports":
            from views.report_view import ReportView
            page = ReportView(self.content, self.user)
        elif key == "users":
            from views.user_view import UserView
            page = UserView(self.content, self.user)
        else:
            return

        page.pack(fill="both", expand=True)

    def _logout(self):
        if messagebox.askyesno("Logout", "Yakin ingin keluar dari aplikasi?"):
            self.destroy()
            _run_login()


def _run_login():
    from views.login_view import LoginView

    def on_success(user):
        app = MainWindow(user)
        app.mainloop()

    LoginView(on_success).mainloop()
