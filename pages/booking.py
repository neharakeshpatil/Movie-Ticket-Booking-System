"""Booking page: choose a show, pick seats on that show's seat map, confirm."""
import tkinter as tk
from datetime import datetime
from tkinter import messagebox

import db
import theme
from theme import FlatButton

AISLE_AFTER = 6  # gap in the middle of each row


class BookingPage(tk.Frame):
    def __init__(self, parent, app, movie_id, show_id=None, seats=None):
        super().__init__(parent, bg=theme.BG)
        self.app = app
        self.movie = db.get_movie(movie_id)
        self.shows = db.get_shows(movie_id)
        self.selected = set()
        self.taken = set()
        self.show = None
        self.seat_labels = {}
        self.date = None

        tk.Label(self, text=f"Book tickets - {self.movie['title']}", bg=theme.BG, fg=theme.TEXT,
                 font=theme.font(20, "bold")).pack(anchor="w", padx=40, pady=(14, 4))

        link = tk.Label(self, text="About this movie (cast, director, trailer)", bg=theme.BG,
                        fg=theme.PRIMARY, cursor="hand2", font=theme.font(10, "bold"))
        link.pack(anchor="w", padx=40)
        link.bind("<Button-1>", lambda e: app.show_movie(movie_id))

        self.date_bar = tk.Frame(self, bg=theme.BG)
        self.date_bar.pack(anchor="w", padx=40, pady=4)
        self.show_bar = tk.Frame(self, bg=theme.BG)
        self.show_bar.pack(anchor="w", padx=40, pady=4)
        self.seat_area = tk.Frame(self, bg=theme.BG)
        self.seat_area.pack(pady=6)
        self.legend = tk.Label(self, bg=theme.BG, fg=theme.MUTED, font=theme.font(10))
        self.legend.pack()
        self.summary = tk.Frame(self, bg=theme.CARD, highlightbackground=theme.BORDER,
                                highlightthickness=1)
        self.summary.pack(fill="x", padx=40, pady=10, side="bottom")
        self.summary_text = tk.Label(self.summary, bg=theme.CARD, fg=theme.TEXT,
                                     font=theme.font(12), anchor="w", justify="left")
        self.summary_text.pack(side="left", padx=16, pady=10)
        self.confirm_btn = FlatButton(self.summary, "Confirm Booking", self.confirm, size=12)
        self.confirm_btn.pack(side="right", padx=16, pady=8)

        if not self.shows:
            tk.Label(self.seat_area, text="No upcoming shows for this movie.", bg=theme.BG,
                     fg=theme.MUTED, font=theme.font(13)).pack(pady=60)
            self.confirm_btn.set_enabled(False)
            return

        # resume a previous selection (e.g. after being sent to the login page)
        chosen = next((s for s in self.shows if s["id"] == show_id), self.shows[0])
        self.date = chosen["show_date"]
        self._render_dates()
        self.select_show(chosen, keep=seats)

    # ------------------------------------------------------------------ date + show pickers
    def _render_dates(self):
        for w in self.date_bar.winfo_children():
            w.destroy()
        tk.Label(self.date_bar, text="Date", width=6, anchor="w", bg=theme.BG, fg=theme.MUTED,
                 font=theme.font(11)).pack(side="left")
        for d in sorted({s["show_date"] for s in self.shows}):
            label = datetime.strptime(d, "%Y-%m-%d").strftime("%a, %d %b")
            FlatButton(self.date_bar, label, lambda d=d: self._pick_date(d), size=11,
                       style="primary" if d == self.date else "light", pady=5).pack(
                side="left", padx=4)

    def _pick_date(self, date_str):
        self.date = date_str
        self._render_dates()
        first = next(s for s in self.shows if s["show_date"] == date_str)
        self.select_show(first)

    def _render_shows(self):
        for w in self.show_bar.winfo_children():
            w.destroy()
        tk.Label(self.show_bar, text="Show", width=6, anchor="w", bg=theme.BG, fg=theme.MUTED,
                 font=theme.font(11)).pack(side="left")
        for s in (x for x in self.shows if x["show_date"] == self.date):
            label = (f"{db.slot_label(s['slot'])}  |  {s['language']}  |  {s['format']}")
            FlatButton(self.show_bar, label, lambda s=s: self.select_show(s), size=10,
                       style="primary" if self.show and s["id"] == self.show["id"] else "light",
                       pady=5).pack(side="left", padx=4)

    # ------------------------------------------------------------------ seat map
    def select_show(self, show, keep=None):
        self.show = show
        self.selected = set(keep or [])
        self._render_shows()
        self.reload_seats()

    def reload_seats(self):
        """(Re)draw the seat map using the latest bookings from the database."""
        self.taken = db.booked_seats(self.show["id"])
        self.selected -= self.taken
        for w in self.seat_area.winfo_children():
            w.destroy()
        self.seat_labels = {}

        tk.Label(self.seat_area, text="SCREEN THIS WAY", bg="#cfc7c3", fg=theme.TEXT,
                 font=theme.font(9, "bold"), width=70, pady=3).grid(row=0, column=0,
                                                                     columnspan=40, pady=(0, 10))
        for r, row_letter in enumerate(db.ROWS, start=1):
            tk.Label(self.seat_area, text=row_letter, bg=theme.BG, fg=theme.MUTED,
                     font=theme.font(10, "bold"), width=2).grid(row=r, column=0)
            col = 1
            for n in range(1, db.SEATS_PER_ROW + 1):
                seat = f"{row_letter}{n}"
                lbl = tk.Label(self.seat_area, text=str(n), width=3, font=theme.font(9),
                               pady=4, cursor="hand2")
                lbl.grid(row=r, column=col, padx=2, pady=2)
                lbl.bind("<Button-1>", lambda e, s=seat: self.toggle(s))
                self.seat_labels[seat] = lbl
                col += 1
                if n == AISLE_AFTER:
                    tk.Label(self.seat_area, text="", width=3, bg=theme.BG).grid(row=r, column=col)
                    col += 1
        for seat in self.seat_labels:
            self._paint(seat)
        self._update_legend()
        self._update_summary()

    def _paint(self, seat):
        lbl = self.seat_labels[seat]
        if seat in self.taken:
            lbl.config(bg=theme.SEAT_TAKEN, fg="white", cursor="arrow")
        elif seat in self.selected:
            lbl.config(bg=theme.SEAT_PICK, fg="white", cursor="hand2")
        else:
            lbl.config(bg=theme.SEAT_FREE, fg=theme.TEXT, cursor="hand2")

    def toggle(self, seat):
        if seat in self.taken:
            return
        if seat in self.selected:
            self.selected.discard(seat)
        elif len(self.selected) >= db.MAX_SEATS_PER_BOOKING:
            messagebox.showinfo("Limit reached",
                                f"You can book at most {db.MAX_SEATS_PER_BOOKING} seats at a time.")
            return
        else:
            self.selected.add(seat)
        self._paint(seat)
        self._update_summary()

    # ------------------------------------------------------------------ legend / summary
    def _update_legend(self):
        b = self.show["base_price"]
        parts = []
        for tier, rows_, mult in (("Silver", "A-C", 1.0), ("Gold", "D-G", 1.3),
                                   ("Platinum", "H-I", 1.6)):
            parts.append(f"{tier} ({rows_}) ₹{round(b * mult)}")
        self.legend.config(
            text="Grey = available   Green = your pick   Red = booked      " + "   |   ".join(parts))

    def ordered_seats(self):
        return sorted(self.selected, key=lambda s: (s[0], int(s[1:])))

    def total(self):
        return sum(db.seat_price(self.show, s) for s in self.selected)

    def _update_summary(self):
        if self.selected:
            text = (f"{len(self.selected)} seat(s): {', '.join(self.ordered_seats())}"
                    f"\nTotal: ₹{self.total()}")
        else:
            text = "No seats selected yet.\nClick seats on the map above."
        self.summary_text.config(text=text)
        self.confirm_btn.set_enabled(bool(self.selected))

    # ------------------------------------------------------------------ confirm
    def confirm(self):
        if not self.selected:
            return
        seats = self.ordered_seats()
        resume = lambda: self.app.show_booking(self.movie["id"], self.show["id"], seats)
        if not self.app.require_login(resume):
            return
        s = self.show
        msg = (f"{self.movie['title']}\n{s['show_date']}, {db.slot_label(s['slot'])}\n"
               f"{s['language']} | {s['format']}\n\nSeats: {', '.join(seats)}\n"
               f"Total: ₹{self.total()}\n\nConfirm this booking?")
        if not messagebox.askyesno("Confirm booking", msg):
            return
        try:
            booking_id = db.create_booking(self.app.user["id"], s["id"], seats)
        except db.DBError as err:
            messagebox.showerror("Booking failed", str(err))
            self.reload_seats()  # show whichever seats were just taken
            return
        self.app.show_ticket(booking_id)
