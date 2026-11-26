"""
Dialog QR Code:
  QRShowDialog  – tampilkan QR aset + tombol unduh PNG
  QRScanDialog  – scan QR via kamera webcam, auto-fill form pinjam
"""
import tkinter as tk
from tkinter import messagebox, filedialog
from views.style import *
from views.widgets import make_btn, field_label


# ══════════════════════════════════════════════════════════════
#  SHOW – Tampilkan QR + Unduh
# ══════════════════════════════════════════════════════════════

class QRShowDialog(tk.Toplevel):
    def __init__(self, parent, asset: dict):
        super().__init__(parent)
        self.asset  = asset
        self._photo = None
        self.title(f"QR Code – {asset['name']}")
        self.configure(bg=CARD_BG)
        self.resizable(True, True)
        self._build()
        self._center(parent)
        self.grab_set()
        self.after(80, self._load_qr)

    def _center(self, parent):
        self.update_idletasks()
        w, h = 460, 640
        # pastikan muat di layar
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = max(0, (sw - w) // 2)
        y  = max(0, (sh - h) // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")
        self.minsize(420, 580)

    def _build(self):
        # ── Header ───────────────────────────────────────
        tk.Frame(self, bg=PRIMARY, height=4).pack(fill="x")
        hdr = tk.Frame(self, bg=SIDEBAR_BG, padx=20, pady=14)
        hdr.pack(fill="x")
        tk.Label(hdr, text="📱  QR Code Barang",
                 font=(FONT_FAMILY, 13, "bold"),
                 bg=SIDEBAR_BG, fg=TEXT_WHITE).pack(side="left")
        tk.Button(hdr, text="✖", font=FONT_BOLD,
                  bg=SIDEBAR_BG, fg=SIDEBAR_FG,
                  relief="flat", cursor="hand2", bd=0,
                  activebackground=DANGER, activeforeground=TEXT_WHITE,
                  command=self.destroy).pack(side="right")

        # ── Info aset ─────────────────────────────────────
        info_f = tk.Frame(self, bg=SURFACE,
                          highlightbackground=BORDER, highlightthickness=1)
        info_f.pack(fill="x", padx=20, pady=(12, 0))
        for lbl, val in [
            ("Kode",     self.asset["asset_code"]),
            ("Nama",     self.asset["name"]),
            ("Kategori", self.asset.get("category_name", "-")),
            ("Lokasi",   self.asset.get("location") or "-"),
            ("Stok",     f"{self.asset['available_qty']} / {self.asset['total_qty']}"),
        ]:
            row = tk.Frame(info_f, bg=SURFACE)
            row.pack(fill="x", padx=12, pady=2)
            tk.Label(row, text=f"{lbl}:", font=(FONT_FAMILY, 9, "bold"),
                     fg=TEXT_MUTED, bg=SURFACE, width=9, anchor="w").pack(side="left")
            tk.Label(row, text=val, font=FONT_NORMAL,
                     fg=TEXT_DARK, bg=SURFACE, anchor="w").pack(side="left")

        # ── QR Image ──────────────────────────────────────
        qr_frame = tk.Frame(self, bg=CARD_BG)
        qr_frame.pack(fill="both", expand=True, pady=12)

        self.lbl_qr = tk.Label(qr_frame,
                               text="⏳  Memuat QR Code…",
                               font=FONT_NORMAL, fg=TEXT_MUTED,
                               bg=CARD_BG)
        self.lbl_qr.pack(expand=True)

        # Kode teks
        self.lbl_code = tk.Label(self,
                                 text=self.asset["asset_code"],
                                 font=("Consolas", 12, "bold"),
                                 fg=PRIMARY_DARK, bg=CARD_BG)
        self.lbl_code.pack(pady=(0, 4))

        # ── Tombol ────────────────────────────────────────
        # Unduh — prominent
        btn_dl = tk.Button(
            self,
            text="⬇   UNDUH QR CODE (PNG)",
            font=(FONT_FAMILY, 11, "bold"),
            bg=PRIMARY, fg=TEXT_WHITE,
            relief="flat", cursor="hand2",
            pady=12, bd=0,
            activebackground=PRIMARY_HOVER,
            activeforeground=TEXT_WHITE,
            command=self._download
        )
        btn_dl.pack(fill="x", padx=20, pady=(4, 4))
        btn_dl.bind("<Enter>", lambda e: btn_dl.config(bg=PRIMARY_HOVER))
        btn_dl.bind("<Leave>", lambda e: btn_dl.config(bg=PRIMARY))

        # Row: Regenerasi + Tutup
        btn_row = tk.Frame(self, bg=CARD_BG)
        btn_row.pack(fill="x", padx=20, pady=(0, 16))
        make_btn(btn_row, "🔄  Regenerasi", self._regen,
                 color=ACCENT, width=16).pack(side="left", padx=(0, 8))
        make_btn(btn_row, "✖  Tutup", self.destroy,
                 color=BG_DARK, fg=TEXT_BODY, width=12).pack(side="left")

    # ── QR load ─────────────────────────────────────────────
    def _load_qr(self, force=False):
        try:
            from utils.qr_util import get_qr_photoimage, generate_qr
            generate_qr(self.asset["asset_code"], force=force)
            self._photo = get_qr_photoimage(self.asset["asset_code"], size=260)
            self.lbl_qr.config(image=self._photo, text="",
                               bg=CARD_BG, width=260, height=260)
        except Exception as e:
            self.lbl_qr.config(text=f"⚠ Gagal render QR:\n{e}",
                               fg=DANGER, font=FONT_NORMAL)

    def _regen(self):
        self.lbl_qr.config(image="", text="⏳  Regenerasi…",
                           width=0, height=0)
        self.after(60, lambda: self._load_qr(force=True))

    def _download(self):
        import shutil
        from utils.qr_util import generate_qr
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")],
            initialfile=f"QR_{self.asset['asset_code']}.png",
            title="Simpan QR Code"
        )
        if not path:
            return
        try:
            src = generate_qr(self.asset["asset_code"])
            shutil.copy(src, path)
            messagebox.showinfo("✅ Berhasil",
                                f"QR Code berhasil disimpan ke:\n{path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))


# ══════════════════════════════════════════════════════════════
#  SCAN – Kamera webcam, decode QR, auto-fill pinjam
# ══════════════════════════════════════════════════════════════

class QRScanDialog(tk.Toplevel):
    """Scan QR via webcam. on_found(asset) dipanggil saat berhasil."""

    FRAME_DELAY = 30

    def __init__(self, parent, on_found):
        super().__init__(parent)
        self.on_found  = on_found
        self._cap      = None
        self._running  = False
        self._photo    = None
        self.title("Scan QR Code Barang")
        self.configure(bg=CARD_BG)
        self.resizable(False, False)
        self._build()
        self._center(parent)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.after(200, self._start_camera)

    def _center(self, parent):
        self.update_idletasks()
        w, h = 580, 580
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = max(0, (sw - w) // 2)
        y  = max(0, (sh - h) // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build(self):
        tk.Frame(self, bg=SUCCESS, height=4).pack(fill="x")
        hdr = tk.Frame(self, bg=SIDEBAR_BG, padx=20, pady=14)
        hdr.pack(fill="x")
        tk.Label(hdr, text="📷  Scan QR Code – Kamera",
                 font=(FONT_FAMILY, 13, "bold"),
                 bg=SIDEBAR_BG, fg=TEXT_WHITE).pack(side="left")
        tk.Button(hdr, text="✖", font=FONT_BOLD,
                  bg=SIDEBAR_BG, fg=SIDEBAR_FG,
                  relief="flat", cursor="hand2", bd=0,
                  command=self._on_close).pack(side="right")

        body = tk.Frame(self, bg=CARD_BG, padx=16, pady=12)
        body.pack(fill="both", expand=True)

        # Feed kamera
        cam_wrap = tk.Frame(body, bg="#0F172A",
                            highlightbackground=PRIMARY,
                            highlightthickness=2,
                            width=480, height=340)
        cam_wrap.pack()
        cam_wrap.pack_propagate(False)
        self.lbl_cam = tk.Label(cam_wrap, bg="#0F172A",
                                text="⏳  Membuka kamera…",
                                font=(FONT_FAMILY, 11),
                                fg="#94A3B8")
        self.lbl_cam.place(relx=.5, rely=.5, anchor="center")

        # Status
        self.lbl_status = tk.Label(body,
                                   text="Arahkan QR Code ke kamera…",
                                   font=(FONT_FAMILY, 10, "bold"),
                                   fg=TEXT_MUTED, bg=CARD_BG)
        self.lbl_status.pack(pady=(8, 0))

        tk.Frame(body, bg=BORDER, height=1).pack(fill="x", pady=10)

        # Input manual fallback
        manual_row = tk.Frame(body, bg=CARD_BG)
        manual_row.pack(fill="x")
        tk.Label(manual_row, text="Input manual:",
                 font=(FONT_FAMILY, 9, "bold"),
                 fg=TEXT_MUTED, bg=CARD_BG).pack(side="left")

        entry_f = tk.Frame(manual_row, bg=CARD_BG,
                           highlightbackground=BORDER,
                           highlightthickness=1)
        entry_f.pack(side="left", padx=8, fill="x", expand=True)
        self.var_manual = tk.StringVar()
        e = tk.Entry(entry_f, textvariable=self.var_manual,
                     font=(FONT_FAMILY, 11, "bold"),
                     relief="flat", bd=0, bg=CARD_BG,
                     fg=PRIMARY, insertbackground=PRIMARY)
        e.pack(fill="x", padx=10, pady=6)
        e.bind("<Return>", lambda _: self._manual_search())
        e.bind("<FocusIn>",  lambda _: entry_f.config(
            highlightbackground=BORDER_FOCUS, highlightthickness=2))
        e.bind("<FocusOut>", lambda _: entry_f.config(
            highlightbackground=BORDER, highlightthickness=1))

        make_btn(manual_row, "🔍 Cari", self._manual_search,
                 color=PRIMARY, width=8).pack(side="left")

        # Tombol bawah
        btn_row = tk.Frame(body, bg=CARD_BG, pady=10)
        btn_row.pack(fill="x")
        make_btn(btn_row, "🔄 Restart Kamera", self._restart_camera,
                 color=BG_DARK, fg=TEXT_BODY, width=18).pack(side="left", padx=(0, 8))
        make_btn(btn_row, "✖  Tutup", self._on_close,
                 color=DANGER, width=10).pack(side="right")

    # ── Kamera ──────────────────────────────────────────────

    def _start_camera(self):
        try:
            import cv2
            for idx in [0, 1, 2]:
                cap = cv2.VideoCapture(idx)
                if cap.isOpened():
                    self._cap = cap
                    break
            if not self._cap or not self._cap.isOpened():
                self.lbl_cam.config(
                    text="⚠  Kamera tidak terdeteksi.\nGunakan input manual di bawah.",
                    fg="#F59E0B")
                return
            self._running = True
            self.lbl_status.config(
                text="✅ Kamera aktif – arahkan QR Code ke kotak biru",
                fg=SUCCESS)
            self._update_frame()
        except ImportError:
            self.lbl_cam.config(
                text="⚠  opencv-python belum terinstall.\n"
                     "pip install opencv-python\n\nGunakan input manual.",
                fg=DANGER)

    def _update_frame(self):
        if not self._running or self._cap is None:
            return
        try:
            import cv2
            from PIL import Image as PILImage, ImageTk

            ret, frame = self._cap.read()
            if not ret:
                self.after(self.FRAME_DELAY, self._update_frame)
                return

            # Decode QR
            code = self._decode_qr(frame)
            if code:
                self._running = False
                self._cap.release()
                self._cap = None
                self.lbl_status.config(
                    text=f"✅ QR terbaca: {code}", fg=SUCCESS)
                self.after(200, lambda: self._search_asset(code))
                return

            # Overlay panduan
            h, w = frame.shape[:2]
            m = 60
            cv2.rectangle(frame, (m, m), (w-m, h-m), (37, 99, 235), 2)
            # Sudut-sudut lebih tebal
            L = 20
            for (x0, y0, dx, dy) in [
                (m, m, L, 0), (m, m, 0, L),
                (w-m, m, -L, 0), (w-m, m, 0, L),
                (m, h-m, L, 0), (m, h-m, 0, -L),
                (w-m, h-m, -L, 0), (w-m, h-m, 0, -L),
            ]:
                cv2.line(frame, (x0, y0), (x0+dx, y0+dy),
                         (37, 99, 235), 4)
            cv2.putText(frame, "Scan QR",
                        (m+6, m-8), cv2.FONT_HERSHEY_SIMPLEX,
                        0.5, (37, 99, 235), 1)

            rgb   = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil   = PILImage.fromarray(rgb).resize((480, 340), PILImage.LANCZOS)
            self._photo = ImageTk.PhotoImage(pil)
            self.lbl_cam.config(image=self._photo, text="")
        except Exception:
            pass
        self.after(self.FRAME_DELAY, self._update_frame)

    def _decode_qr(self, frame):
        # pyzbar (lebih akurat)
        try:
            from pyzbar.pyzbar import decode as pz_decode
            for r in pz_decode(frame):
                if r.type in ("QRCODE", "CODE128", "CODE39", "EAN13"):
                    return r.data.decode("utf-8")
        except Exception:
            pass
        # fallback cv2
        try:
            import cv2
            data, _, _ = cv2.QRCodeDetector().detectAndDecode(frame)
            if data:
                return data
        except Exception:
            pass
        return None

    def _restart_camera(self):
        self._running = False
        if self._cap:
            try:
                self._cap.release()
            except Exception:
                pass
            self._cap = None
        self.lbl_cam.config(image="",
                            text="⏳  Memuat ulang kamera…",
                            fg="#94A3B8")
        self.lbl_status.config(text="Memuat ulang…", fg=TEXT_MUTED)
        self.after(600, self._start_camera)

    # ── Search ──────────────────────────────────────────────

    def _manual_search(self):
        code = self.var_manual.get().strip()
        if code:
            self._search_asset(code)

    def _search_asset(self, code: str):
        from models import asset_model
        rows  = asset_model.get_all(code)
        asset = next(
            (r for r in rows if r["asset_code"].lower() == code.lower()),
            None
        )
        if not asset:
            self.lbl_status.config(
                text=f"❌  Kode '{code}' tidak ditemukan.", fg=DANGER)
            # restart kamera untuk scan ulang
            if not self._running:
                self._running = True
                self.after(400, self._update_frame)
            return

        if asset["available_qty"] <= 0 or asset["condition_status"] != "Baik":
            reason = ("Stok habis" if asset["available_qty"] <= 0
                      else f"Kondisi: {asset['condition_status']}")
            messagebox.showwarning(
                "Tidak Tersedia",
                f"Barang '{asset['name']}' tidak dapat dipinjam.\n{reason}"
            )
            if not self._running:
                self._running = True
                self.after(200, self._update_frame)
            return

        self.destroy()
        self.on_found(asset)

    def _on_close(self):
        self._running = False
        if self._cap:
            try:
                self._cap.release()
            except Exception:
                pass
        self.destroy()
