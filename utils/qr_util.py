"""
QR Code utility:
  - generate_qr(code)         → simpan PNG, return path
  - get_qr_photoimage(code)   → return ImageTk.PhotoImage untuk Tkinter
"""
import os
import qrcode
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer
from PIL import Image, ImageTk, ImageDraw, ImageFont

QR_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "qrcodes")
os.makedirs(QR_DIR, exist_ok=True)


def generate_qr(code: str, force: bool = False) -> str:
    """
    Generate QR Code untuk `code`, simpan sebagai PNG.
    Return path file PNG.
    """
    safe     = code.replace("/", "-").replace("\\", "-").replace(":", "-")
    out_path = os.path.join(QR_DIR, f"{safe}.png")

    if os.path.exists(out_path) and not force:
        return out_path

    qr = qrcode.QRCode(
        version=3,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=3,
    )
    qr.add_data(code)
    qr.make(fit=True)

    img = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=RoundedModuleDrawer(),
        fill_color="#1E293B",
        back_color="white",
    ).convert("RGB")

    # Tambah label kode di bawah QR
    qr_w, qr_h = img.size
    label_h = 36
    canvas = Image.new("RGB", (qr_w, qr_h + label_h), "white")
    canvas.paste(img, (0, 0))

    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("arial.ttf", 14)
    except Exception:
        font = ImageFont.load_default()

    # Hitung posisi teks tengah
    bbox = draw.textbbox((0, 0), code, font=font)
    tw = bbox[2] - bbox[0]
    tx = (qr_w - tw) // 2
    draw.text((tx, qr_h + 6), code, fill="#0F172A", font=font)

    canvas.save(out_path, "PNG", dpi=(150, 150))
    return out_path


def get_qr_photoimage(code: str, size: int = 220) -> "ImageTk.PhotoImage":
    """Return square PhotoImage untuk ditampilkan di Tkinter Label."""
    path = generate_qr(code)
    img  = Image.open(path).convert("RGB")
    img  = img.resize((size, size), Image.LANCZOS)
    return ImageTk.PhotoImage(img)
