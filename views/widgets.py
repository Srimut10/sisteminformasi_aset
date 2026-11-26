"""Widget reusable modern – tombol, entry, label, tabel, card."""
import tkinter as tk
from tkinter import ttk
from views.style import *


# ── Tombol ─────────────────────────────────────────────────

def make_btn(parent, text, cmd, color=PRIMARY, fg=TEXT_WHITE,
             width=14, icon="", **kw):
    label = f"{icon}  {text}" if icon else text
    btn = tk.Button(
        parent, text=label, command=cmd,
        bg=color, fg=fg, font=FONT_BTN,
        relief="flat", cursor="hand2",
        padx=16, pady=8, width=width,
        activebackground=_darken(color),
        activeforeground=fg,
        bd=0, **kw
    )
    btn.bind("<Enter>", lambda e: btn.config(bg=_darken(color)))
    btn.bind("<Leave>", lambda e: btn.config(bg=color))
    return btn


def make_icon_btn(parent, text, cmd, color=PRIMARY, size=32):
    """Tombol bulat kecil untuk icon aksi."""
    btn = tk.Button(
        parent, text=text, command=cmd,
        bg=color, fg=TEXT_WHITE,
        font=("Segoe UI Emoji", 11),
        relief="flat", cursor="hand2",
        width=3, pady=4,
        activebackground=_darken(color),
        activeforeground=TEXT_WHITE, bd=0
    )
    btn.bind("<Enter>", lambda e: btn.config(bg=_darken(color)))
    btn.bind("<Leave>", lambda e: btn.config(bg=color))
    return btn


def _darken(hex_color):
    """Gelap-kan warna hex ~15%."""
    try:
        h = hex_color.lstrip("#")
        r, g, b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
        r = max(0, int(r * 0.82))
        g = max(0, int(g * 0.82))
        b = max(0, int(b * 0.82))
        return f"#{r:02x}{g:02x}{b:02x}"
    except Exception:
        return hex_color


# ── Entry / Input ──────────────────────────────────────────

def make_entry(parent, textvariable=None, width=30, show=None, **kw):
    frame = tk.Frame(parent, bg=CARD_BG,
                     highlightbackground=BORDER,
                     highlightthickness=1)
    opts = dict(
        textvariable=textvariable,
        font=FONT_NORMAL,
        relief="flat", bd=0,
        bg=CARD_BG, fg=TEXT_DARK,
        insertbackground=PRIMARY,
        width=width,
    )
    if show:
        opts["show"] = show
    opts.update(kw)
    e = tk.Entry(frame, **opts)
    e.pack(fill="both", padx=10, pady=8)

    def on_focus_in(_):
        frame.config(highlightbackground=BORDER_FOCUS, highlightthickness=2)
    def on_focus_out(_):
        frame.config(highlightbackground=BORDER, highlightthickness=1)
    e.bind("<FocusIn>",  on_focus_in)
    e.bind("<FocusOut>", on_focus_out)

    # expose entry as attribute
    frame.entry = e
    return frame


def get_entry_val(frame_or_entry):
    """Ambil nilai dari make_entry frame atau Entry biasa."""
    if hasattr(frame_or_entry, 'entry'):
        return frame_or_entry.entry.get()
    return frame_or_entry.get()


# ── Combobox ───────────────────────────────────────────────

def make_combo(parent, values, textvariable=None, width=28, **kw):
    style = ttk.Style()
    style.configure("Modern.TCombobox",
                    fieldbackground=CARD_BG,
                    background=CARD_BG,
                    foreground=TEXT_DARK,
                    arrowcolor=PRIMARY,
                    borderwidth=1,
                    relief="flat")
    style.map("Modern.TCombobox",
              fieldbackground=[("readonly", CARD_BG)],
              selectbackground=[("readonly", CARD_BG)],
              selectforeground=[("readonly", TEXT_DARK)])
    cb = ttk.Combobox(
        parent, values=values,
        textvariable=textvariable,
        width=width, state="readonly",
        font=FONT_NORMAL,
        style="Modern.TCombobox",
        **kw
    )
    return cb


# ── Label ──────────────────────────────────────────────────

def make_label(parent, text, font=FONT_NORMAL, fg=TEXT_BODY,
               bg=CARD_BG, **kw):
    return tk.Label(parent, text=text, font=font, fg=fg, bg=bg, **kw)


def field_label(parent, text, bg=CARD_BG):
    """Label kecil abu-abu di atas input."""
    return tk.Label(parent, text=text, font=(FONT_FAMILY, 9, "bold"),
                    fg=TEXT_MUTED, bg=bg, anchor="w")


# ── Tabel ──────────────────────────────────────────────────

def make_table(parent, columns, col_widths=None, height=15):
    frame = tk.Frame(parent, bg=CARD_BG)

    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Modern.Treeview",
                    background=TABLE_EVEN,
                    foreground=TEXT_BODY,
                    rowheight=32,
                    fieldbackground=TABLE_EVEN,
                    font=FONT_NORMAL,
                    borderwidth=0,
                    relief="flat")
    style.configure("Modern.Treeview.Heading",
                    background=TABLE_HEAD_BG,
                    foreground=TABLE_HEAD_FG,
                    font=(FONT_FAMILY, 10, "bold"),
                    relief="flat",
                    padding=(8, 6))
    style.map("Modern.Treeview",
              background=[("selected", TABLE_SEL)],
              foreground=[("selected", TABLE_SEL_FG)])
    style.map("Modern.Treeview.Heading",
              background=[("active", PRIMARY_DARK)])

    tree = ttk.Treeview(frame, columns=columns,
                        show="headings", height=height,
                        style="Modern.Treeview")

    for col in columns:
        w = (col_widths or {}).get(col, 120)
        tree.heading(col, text=col)
        tree.column(col, width=w, anchor="w", minwidth=40)

    tree.tag_configure("odd",       background=TABLE_ODD)
    tree.tag_configure("even",      background=TABLE_EVEN)
    tree.tag_configure("terlambat", background=DANGER_LIGHT,  foreground=DANGER)
    tree.tag_configure("success",   background=SUCCESS_LIGHT, foreground=SUCCESS)

    vsb = ttk.Scrollbar(frame, orient="vertical",   command=tree.yview)
    hsb = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    hsb.grid(row=1, column=0, sticky="ew")
    frame.grid_rowconfigure(0, weight=1)
    frame.grid_columnconfigure(0, weight=1)
    return frame, tree


def fill_table(tree, rows, cols):
    tree.delete(*tree.get_children())
    for i, row in enumerate(rows):
        tag = "odd" if i % 2 == 0 else "even"
        if row.get("status") == "Terlambat":
            tag = "terlambat"
        elif row.get("status") == "Dikembalikan":
            tag = "success"
        values = [row.get(c, "") for c in cols]
        tree.insert("", "end", values=values, tags=(tag,))


# ── Card ───────────────────────────────────────────────────

def card(parent, title="", subtitle="", accent_color=PRIMARY, **kw):
    """Frame kartu putih dengan garis aksen atas."""
    outer = tk.Frame(parent, bg=CARD_BG,
                     highlightbackground=CARD_BORDER,
                     highlightthickness=1, **kw)
    # accent top bar
    tk.Frame(outer, bg=accent_color, height=3).pack(fill="x")

    if title:
        hdr = tk.Frame(outer, bg=CARD_BG, padx=PAD, pady=PAD_SM)
        hdr.pack(fill="x")
        tk.Label(hdr, text=title, font=FONT_SUBTITLE,
                 fg=TEXT_DARK, bg=CARD_BG).pack(side="left")
        if subtitle:
            tk.Label(hdr, text=subtitle, font=FONT_SMALL,
                     fg=TEXT_MUTED, bg=CARD_BG).pack(side="left", padx=8)
        tk.Frame(outer, bg=BORDER, height=1).pack(fill="x")
    return outer


def section_title(parent, text, bg=BG):
    return tk.Label(parent, text=text, font=FONT_TITLE,
                    fg=TEXT_DARK, bg=bg)


def badge(parent, text, color=SUCCESS, bg=CARD_BG):
    f = tk.Frame(parent, bg=color)
    tk.Label(f, text=f"  {text}  ",
             font=(FONT_FAMILY, 8, "bold"),
             fg=TEXT_WHITE, bg=color,
             pady=3).pack()
    return f


# ── Stat Card ──────────────────────────────────────────────

def stat_card(parent, icon, label, value, color=PRIMARY):
    f = tk.Frame(parent, bg=CARD_BG,
                 highlightbackground=color,
                 highlightthickness=2)
    # colored top bar
    tk.Frame(f, bg=color, height=4).pack(fill="x")
    inner = tk.Frame(f, bg=CARD_BG, padx=20, pady=16)
    inner.pack(fill="both", expand=True)

    top = tk.Frame(inner, bg=CARD_BG)
    top.pack(fill="x")
    # icon bubble
    icon_lbl = tk.Label(top, text=icon,
                        font=("Segoe UI Emoji", 20),
                        bg=color, fg=TEXT_WHITE,
                        width=3, pady=4)
    icon_lbl.pack(side="left")

    right = tk.Frame(top, bg=CARD_BG)
    right.pack(side="left", padx=12)
    tk.Label(right, text=str(value),
             font=(FONT_FAMILY, 26, "bold"),
             fg=color, bg=CARD_BG).pack(anchor="w")
    tk.Label(right, text=label,
             font=(FONT_FAMILY, 9),
             fg=TEXT_MUTED, bg=CARD_BG).pack(anchor="w")
    return f
