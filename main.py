"""SIMAP – Entry point (Admin / Petugas only)."""
import sys
import tkinter as tk
from tkinter import messagebox


def check_dependencies():
    missing = []
    for pkg, install in [
        ("mysql.connector", "mysql-connector-python"),
        ("qrcode",          "qrcode[pil]"),
        ("PIL",             "Pillow"),
        ("cv2",             "opencv-python"),
    ]:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(install)

    if missing:
        root = tk.Tk(); root.withdraw()
        messagebox.showerror(
            "Dependensi Kurang",
            "Package berikut belum terinstall:\n\n" +
            "\n".join(f"  pip install {m}" for m in missing)
        )
        sys.exit(1)


def main():
    check_dependencies()

    from config.database import test_connection
    ok, msg = test_connection()
    if not ok:
        root = tk.Tk(); root.withdraw()
        messagebox.showerror(
            "Koneksi Database Gagal",
            f"{msg}\n\nPastikan XAMPP/MySQL berjalan dan\n"
            "database sudah diimport dari database/schema.sql"
        )
        sys.exit(1)

    def on_login(user, _role):
        from views.main_window import MainWindow
        MainWindow(user).mainloop()

    from views.login_view import LoginView
    LoginView(on_login).mainloop()


if __name__ == "__main__":
    main()
