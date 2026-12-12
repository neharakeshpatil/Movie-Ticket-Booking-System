"""Shared look & feel + small reusable widgets."""
import os
import tkinter as tk

from PIL import Image, ImageOps, ImageTk

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

PRIMARY = "#9f2230"
PRIMARY_DARK = "#7d1a26"
BG = "#faf7f5"
CARD = "#ffffff"
TEXT = "#222222"
MUTED = "#777777"
BORDER = "#e3dcd8"
SUCCESS = "#2e9e5b"
DANGER = "#c0392b"
SEAT_FREE = "#d9d9d9"
SEAT_TAKEN = "#c0392b"
SEAT_PICK = "#2e9e5b"

FONT = "Helvetica"


def font(size=11, weight="normal"):
    return (FONT, size, weight)


_image_cache = {}


def load_image(name, size=None, crop=True):
    """Load an image from assets/, optionally cropped/resized to `size` (w, h).

    Returned PhotoImages are cached so Tk does not garbage-collect them.
    """
    key = (name, size, crop)
    if key not in _image_cache:
        img = Image.open(os.path.join(ASSETS, name)).convert("RGB")
        if size:
            img = ImageOps.fit(img, size, Image.LANCZOS) if crop else img.resize(size, Image.LANCZOS)
        _image_cache[key] = ImageTk.PhotoImage(img)
    return _image_cache[key]


class FlatButton(tk.Label):
    """A button built from a Label, so colours work on Windows, Linux AND macOS."""

    STYLES = {
        "primary": (PRIMARY, "white", PRIMARY_DARK),
        "ghost": (BG, PRIMARY, "#efe6e3"),
        "nav": (PRIMARY, "white", PRIMARY_DARK),
        "danger": (DANGER, "white", "#962d22"),
        "light": ("#ece6e3", TEXT, "#ddd5d1"),
    }

    def __init__(self, parent, text, command=None, style="primary", size=12, padx=18, pady=8,
                 bold=True, **kw):
        bg, fg, hover = self.STYLES[style]
        # a parent-coloured bg for 'nav'/'ghost' keeps them flush with their surroundings
        super().__init__(parent, text=text, bg=bg, fg=fg, cursor="hand2",
                         font=font(size, "bold" if bold else "normal"),
                         padx=padx, pady=pady, **kw)
        self._bg, self._hover, self._command, self._enabled = bg, hover, command, True
        self.bind("<Enter>", lambda e: self._enabled and self.config(bg=self._hover))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg if self._enabled else "#bbbbbb"))
        self.bind("<Button-1>", self._click)

    def _click(self, _event):
        if self._enabled and self._command:
            self._command()

    def set_enabled(self, enabled):
        self._enabled = enabled
        self.config(bg=self._bg if enabled else "#bbbbbb",
                    cursor="hand2" if enabled else "arrow")


def labeled_entry(parent, label, show=None, width=32):
    """A label + entry stacked vertically. Returns the Entry."""
    tk.Label(parent, text=label, bg=parent["bg"], fg=MUTED, font=font(10), anchor="w").pack(
        fill="x", pady=(10, 2))
    entry = tk.Entry(parent, show=show, width=width, font=font(12), relief="solid", bd=1,
                     highlightthickness=0)
    entry.pack(fill="x", ipady=5)
    return entry


class ScrollFrame(tk.Frame):
    """A vertically scrollable area. Put your widgets in `.inner`."""

    def __init__(self, parent, bg=BG):
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0)
        bar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner = tk.Frame(self.canvas, bg=bg)
        self._win = self.canvas.create_window((0, 0), window=self.inner, anchor="n")
        self.inner.bind("<Configure>",
                        lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        # keep the content centred when the window is resized
        self.canvas.bind("<Configure>",
                         lambda e: self.canvas.coords(self._win, e.width // 2, 0))
        # mouse wheel (Windows/macOS use <MouseWheel>, Linux uses Button-4/5)
        self.bind_all("<MouseWheel>", self._wheel)
        self.bind_all("<Button-4>", lambda e: self.canvas.yview_scroll(-2, "units"))
        self.bind_all("<Button-5>", lambda e: self.canvas.yview_scroll(2, "units"))

    def _wheel(self, event):
        step = -1 * (event.delta // 120) if abs(event.delta) >= 120 else -event.delta
        self.canvas.yview_scroll(step * 2, "units")

    def destroy(self):
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.unbind_all(seq)
        super().destroy()
