"""Ticket page (after booking) and the My Tickets page (view + cancel)."""
import os
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

from PIL import Image, ImageTk

import db
import theme
from theme import FlatButton


def _pretty_date(date_str):
    return datetime.strptime(date_str, "%Y-%m-%d").strftime("%a, %d %b %Y")


class TicketPage(tk.Frame):
    """A single ticket drawn like a real one."""

    def __init__(self, parent, app, booking_id):
        super().__init__(parent, bg=theme.BG)
        self.app = app
        b = db.get_booking(booking_id, app.user["id"])
        if b is None:
            tk.Label(self, text="Ticket not found.", bg=theme.BG, font=theme.font(14)).pack(pady=60)
            return

        status_ok = b["status"] == "confirmed"
        tk.Label(self, text="Booking confirmed!" if status_ok else "Booking cancelled",
                 bg=theme.BG, fg=theme.SUCCESS if status_ok else theme.DANGER,
                 font=theme.font(22, "bold")).pack(pady=(24, 10))

        self._draw_ticket(b, status_ok)
        FlatButton(self, "My Tickets", app.show_tickets, style="light").pack(pady=20)

    def _draw_ticket(self, b, status_ok):
        """Draw the golden ticket image on a Canvas, then write the details on top of it.

        A Canvas lets text sit *on* an image (Labels can't overlap like that).
        The image is opened as RGBA so its wavy transparent edges stay transparent.
        """
        img = Image.open(os.path.join(theme.ASSETS, "ticket2.png")).convert("RGBA")
        self._ticket_img = ImageTk.PhotoImage(img)   # keep a reference or it disappears
        w, h = img.size                               # 691 x 361
        c = tk.Canvas(self, width=w, height=h, bg=theme.BG, highlightthickness=0)
        c.pack()
        c.create_image(0, 0, image=self._ticket_img, anchor="nw")

        ink, faded = "#4a2a00", "#7a5a20"              # dark brown text suits the gold
        left, top = 100, 52                            # inside the ticket's printed border
        admit = f"  ★  ADMIT {len(b['seats'].split(', '))}" if b["seats"] else ""
        c.create_text(left, top, text="CINEMAGIC" + admit,
                      anchor="nw", fill=faded, font=theme.font(11, "bold"))
        c.create_text(w - 130, top, text=f"No. {b['id']:05d}", anchor="ne", fill=faded,
                      font=theme.font(11, "bold"))
        c.create_text(left, top + 26, text=b["title"], anchor="nw", fill=ink,
                      font=("Georgia", 22, "bold"), width=w - 2 * left)
        c.create_line(left, top + 70, w - 130, top + 70, fill=faded, dash=(4, 3))

        details = [("DATE", _pretty_date(b["show_date"])), ("TIME", db.slot_label(b["slot"])),
                   ("LANGUAGE", f"{b['language']}  |  {b['format']}"),
                   ("SEATS", b["seats"] or "-"), ("TOTAL PAID", f"₹{b['total']}"),
                   ("BOOKED ON", b["created_at"][:16])]
        for i, (k, v) in enumerate(details):          # two columns, three rows
            x = left + (i % 2) * 250
            y = top + 86 + (i // 2) * 50
            c.create_text(x, y, text=k, anchor="nw", fill=faded, font=theme.font(9, "bold"))
            c.create_text(x, y + 16, text=v, anchor="nw", fill=ink, font=theme.font(13, "bold"),
                          width=230)

        if not status_ok:                              # a tilted red stamp
            c.create_text(w // 2, h // 2, text="CANCELLED", angle=18, fill="#c0392b",
                          font=("Georgia", 44, "bold"))


class MyTicketsPage(tk.Frame):
    COLUMNS = (("id", "Ticket", 60), ("movie", "Movie", 220), ("when", "Date & time", 190),
               ("seats", "Seats", 150), ("total", "Total", 70), ("status", "Status", 90))

    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app
        tk.Label(self, text="My Tickets", bg=theme.BG, fg=theme.TEXT,
                 font=theme.font(22, "bold")).pack(anchor="w", padx=40, pady=(24, 8))

        wrap = tk.Frame(self, bg=theme.BG)
        wrap.pack(fill="both", expand=True, padx=40)
        self.tree = ttk.Treeview(wrap, columns=[c[0] for c in self.COLUMNS], show="headings",
                                 height=12, selectmode="browse")
        for key, title, width in self.COLUMNS:
            self.tree.heading(key, text=title)
            self.tree.column(key, width=width, anchor="w")
        self.tree.tag_configure("cancelled", foreground=theme.MUTED)
        scroll = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="left", fill="y")
        self.tree.bind("<Double-1>", lambda e: self.view())

        self.empty = tk.Label(self, text="", bg=theme.BG, fg=theme.MUTED, font=theme.font(12))
        self.empty.pack()
        buttons = tk.Frame(self, bg=theme.BG)
        buttons.pack(pady=16)
        FlatButton(buttons, "View Ticket", self.view).pack(side="left", padx=8)
        FlatButton(buttons, "Cancel Booking", self.cancel, style="danger").pack(side="left", padx=8)
        self.refresh()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        bookings = db.get_user_bookings(self.app.user["id"])
        for b in bookings:
            when = f"{_pretty_date(b['show_date'])}, {db.slot_label(b['slot'])}"
            self.tree.insert("", "end", iid=str(b["id"]),
                             values=(b["id"], b["title"], when, b["seats"] or "-",
                                     f"₹{b['total']}", b["status"].capitalize()),
                             tags=("cancelled",) if b["status"] == "cancelled" else ())
        self.empty.config(text="" if bookings else "You have no bookings yet.")

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select a ticket", "Please select a ticket from the list first.")
            return None
        return int(sel[0])

    def view(self):
        booking_id = self._selected_id()
        if booking_id is not None:
            self.app.show_ticket(booking_id)

    def cancel(self):
        booking_id = self._selected_id()
        if booking_id is None:
            return
        if not messagebox.askyesno("Cancel booking",
                                   f"Cancel ticket #{booking_id}? The seats will be released."):
            return
        try:
            db.cancel_booking(booking_id, self.app.user["id"])
        except db.DBError as err:
            messagebox.showerror("Cannot cancel", str(err))
            return
        messagebox.showinfo("Cancelled", "Your booking has been cancelled.")
        self.refresh()
