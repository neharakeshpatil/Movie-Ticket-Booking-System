"""Admin panel: Dashboard (ratio), All Bookings, Movies (add / edit / hide).

This replaces the old admin.py, which was a separate window with no login that
anyone could open, edited movies by typing an attribute name, and permanently
deleted movies (breaking any tickets already sold for them).
"""
import os
import shutil
import tkinter as tk
from datetime import date, timedelta
from tkinter import filedialog, messagebox, simpledialog, ttk

import db
import theme
from theme import FlatButton


def _pretty(date_str):
    from datetime import datetime
    return datetime.strptime(date_str, "%Y-%m-%d").strftime("%d %b %Y")


class AdminPage(tk.Frame):
    SECTIONS = (("dashboard", "Dashboard"), ("bookings", "All Bookings"), ("shows", "Shows"),
                ("movies", "Movies"))

    def __init__(self, parent, app, section="dashboard"):
        super().__init__(parent, bg=theme.BG)
        self.app = app

        side = tk.Frame(self, bg=theme.BG, width=190)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        tk.Frame(self, bg=theme.BORDER, width=1).pack(side="left", fill="y")
        tk.Label(side, text="Admin Panel", bg=theme.BG, fg=theme.TEXT,
                 font=theme.font(15, "bold")).pack(pady=(22, 14))
        self.nav = {}
        for key, text in self.SECTIONS:
            b = FlatButton(side, text, lambda k=key: self.open(k), style="ghost", size=12, pady=10)
            b.pack(fill="x", padx=10, pady=2)
            self.nav[key] = b

        FlatButton(side, "Change Password", app.show_account, style="ghost", size=11,
                   pady=8).pack(side="bottom", fill="x", padx=10, pady=14)

        self.content = tk.Frame(self, bg=theme.BG)
        self.content.pack(side="left", fill="both", expand=True)
        self.open(section)

    def open(self, key):
        for w in self.content.winfo_children():
            w.destroy()
        for k, b in self.nav.items():              # highlight the current section
            active = k == key
            b._bg = theme.PRIMARY if active else theme.BG
            b._hover = theme.PRIMARY_DARK if active else "#efe6e3"
            b.config(bg=b._bg, fg="white" if active else theme.PRIMARY)
        getattr(self, "_show_" + key)()

    # ------------------------------------------------------------------ helpers
    def _title(self, text, sub=None):
        tk.Label(self.content, text=text, bg=theme.BG, fg=theme.TEXT,
                 font=theme.font(22, "bold")).pack(anchor="w", padx=30, pady=(22, 2))
        if sub:
            tk.Label(self.content, text=sub, bg=theme.BG, fg=theme.MUTED,
                     font=theme.font(11), wraplength=740, justify="left").pack(anchor="w", padx=30)

    def _table(self, columns, height=14):
        """columns: (key, heading, width). Returns the Treeview."""
        wrap = tk.Frame(self.content, bg=theme.BG)
        wrap.pack(fill="both", expand=True, padx=30, pady=(12, 0))
        tree = ttk.Treeview(wrap, columns=[c[0] for c in columns], show="headings",
                            height=height, selectmode="browse")
        for key, title, width in columns:
            tree.heading(key, text=title)
            tree.column(key, width=width, anchor="w")
        bar = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=bar.set)
        tree.pack(side="left", fill="both", expand=True)
        bar.pack(side="left", fill="y")
        tree.tag_configure("muted", foreground=theme.MUTED)
        return tree

    # ------------------------------------------------------------------ dashboard
    def _show_dashboard(self):
        self._title("Dashboard", "Tickets sold and money earned per movie (confirmed bookings only).")
        rows = db.admin_stats()
        tickets = sum(r["tickets"] for r in rows)
        revenue = sum(r["revenue"] for r in rows)
        bookings = sum(r["bookings"] for r in rows)
        cancelled = sum(r["cancelled"] for r in rows)

        cards = tk.Frame(self.content, bg=theme.BG)
        cards.pack(anchor="w", padx=30, pady=14)
        for label, value in (("Tickets sold", tickets), ("Revenue", f"₹{revenue}"),
                             ("Bookings", bookings), ("Cancelled", cancelled)):
            card = tk.Frame(cards, bg=theme.CARD, highlightbackground=theme.BORDER,
                            highlightthickness=1, padx=22, pady=10)
            card.pack(side="left", padx=(0, 12))
            tk.Label(card, text=str(value), bg=theme.CARD, fg=theme.PRIMARY,
                     font=theme.font(22, "bold")).pack()
            tk.Label(card, text=label, bg=theme.CARD, fg=theme.MUTED, font=theme.font(10)).pack()

        # bar chart of revenue per movie (drawn by hand on a Canvas)
        shown = rows[:8]
        chart = tk.Canvas(self.content, bg=theme.BG, highlightthickness=0, width=740,
                          height=max(len(shown), 1) * 24 + 4)
        chart.pack(anchor="w", padx=30)
        top = max((r["revenue"] for r in shown), default=0)
        for i, r in enumerate(shown):
            y = i * 24 + 2
            chart.create_text(0, y + 10, text=r["title"][:28], anchor="w", fill=theme.TEXT,
                              font=theme.font(10))
            w = int(380 * r["revenue"] / top) if top else 0
            chart.create_rectangle(215, y + 3, 215 + max(w, 3), y + 17, width=0,
                                   fill=theme.PRIMARY if r["revenue"] else theme.BORDER)
            chart.create_text(215 + max(w, 3) + 8, y + 10, text=f"₹{r['revenue']}", anchor="w",
                              fill=theme.MUTED, font=theme.font(10))

        tree = self._table((("movie", "Movie", 230), ("bookings", "Bookings", 80),
                            ("tickets", "Tickets sold", 100), ("revenue", "Revenue", 100),
                            ("share", "Share of revenue", 130), ("cancelled", "Cancelled", 80)), height=5)
        for r in rows:
            share = f"{r['revenue'] * 100 / revenue:.0f}%" if revenue else "-"
            tree.insert("", "end", values=(r["title"], r["bookings"], r["tickets"],
                                           f"₹{r['revenue']}", share, r["cancelled"]))

    # ------------------------------------------------------------------ bookings
    def _show_bookings(self):
        self._title("All Bookings", "Every booking made by every customer.")
        bar = tk.Frame(self.content, bg=theme.BG)
        bar.pack(anchor="w", padx=30, pady=(10, 0))
        tk.Label(bar, text="Show:", bg=theme.BG, fg=theme.MUTED).pack(side="left")
        self.status_filter = ttk.Combobox(bar, state="readonly", width=12,
                                          values=("All", "Confirmed", "Cancelled"))
        self.status_filter.current(0)
        self.status_filter.pack(side="left", padx=8)
        self.status_filter.bind("<<ComboboxSelected>>", lambda e: self._fill_bookings())

        self.btree = self._table((("id", "Ticket", 55), ("who", "Customer", 110),
                                  ("movie", "Movie", 150), ("when", "Date & time", 190),
                                  ("seats", "Seats", 100), ("total", "Total", 65),
                                  ("status", "Status", 80)))
        self._fill_bookings()
        row = tk.Frame(self.content, bg=theme.BG)
        row.pack(anchor="w", padx=30, pady=12)
        FlatButton(row, "Cancel Selected Booking", self._cancel_booking, style="danger").pack(side="left")

    def _cancel_booking(self):
        sel = self.btree.selection()
        if not sel:
            messagebox.showinfo("Select a booking", "Click a booking in the list first.")
            return
        bid = int(sel[0])
        if not messagebox.askyesno("Cancel booking", f"Cancel ticket #{bid} for the customer?\n"
                                   "Their seats will be released."):
            return
        try:
            db.admin_cancel_booking(bid)
        except db.DBError as err:
            messagebox.showerror("Cannot cancel", str(err))
            return
        self._fill_bookings()

    def _fill_bookings(self):
        self.btree.delete(*self.btree.get_children())
        want = self.status_filter.get().lower()
        for b in db.admin_all_bookings():
            if want != "all" and b["status"] != want:
                continue
            self.btree.insert("", "end", iid=str(b["id"]), tags=("muted",) if b["status"] == "cancelled" else (),
                              values=(b["id"], b["full_name"], b["title"],
                                      f"{_pretty(b['show_date'])}, {db.slot_label(b['slot'])}",
                                      b["seats"] or "-", f"₹{b['total']}", b["status"].capitalize()))

    # ------------------------------------------------------------------ shows
    def _show_shows(self):
        self._title("Shows", "Add shows, change a show's base price, or remove a show. "
                             "Seat prices are the base price x row tier (Silver 1.0, Gold 1.3, Platinum 1.6).")
        self.stree = self._table((("movie", "Movie", 200), ("date", "Date", 90), ("time", "Time", 90),
                                  ("lang", "Language", 70), ("fmt", "Type", 40), ("price", "Base price", 75),
                                  ("booked", "Seats sold", 70), ("vis", "Status", 65)), height=12)
        self._shows = {}
        for sh in db.admin_shows():
            self._shows[sh["id"]] = sh
            self.stree.insert("", "end", iid=str(sh["id"]), tags=() if sh["active"] else ("muted",),
                              values=(sh["title"], _pretty(sh["show_date"]), db.slot_label(sh["slot"]),
                                      sh["language"], sh["format"], f"₹{sh['base_price']}", sh["booked"],
                                      "Active" if sh["active"] else "Removed"))
        row = tk.Frame(self.content, bg=theme.BG)
        row.pack(anchor="w", padx=30, pady=14)
        FlatButton(row, "Add Show", self._show_form).pack(side="left", padx=(0, 8))
        FlatButton(row, "Change Price", self._change_price, style="light").pack(side="left", padx=8)
        FlatButton(row, "Remove / Restore", self._toggle_show, style="light").pack(side="left", padx=8)

    def _selected_show(self):
        sel = self.stree.selection()
        if not sel:
            messagebox.showinfo("Select a show", "Click a show in the list first.")
            return None
        return self._shows[int(sel[0])]

    def _change_price(self):
        sh = self._selected_show()
        if not sh:
            return
        price = simpledialog.askinteger(
            "Change price", f"New base price for {sh['title']}\n{_pretty(sh['show_date'])}, "
            f"{db.slot_label(sh['slot'])}  (now ₹{sh['base_price']}).\nTickets already sold keep their price.",
            initialvalue=sh["base_price"], parent=self)
        if price is None:
            return
        try:
            db.admin_set_show_price(sh["id"], price)
        except db.DBError as err:
            messagebox.showerror("Cannot change price", str(err))
            return
        self.open("shows")

    def _toggle_show(self):
        sh = self._selected_show()
        if not sh:
            return
        verb = "Remove" if sh["active"] else "Restore"
        if not messagebox.askyesno(f"{verb} show", f"{verb} {sh['title']} on {_pretty(sh['show_date'])}, "
                                   f"{db.slot_label(sh['slot'])} ({sh['language']} {sh['format']})?"):
            return
        try:
            db.admin_set_show_active(sh["id"], not sh["active"])
        except db.DBError as err:
            messagebox.showerror(f"Cannot {verb.lower()}", str(err))
            return
        self.open("shows")

    def _show_form(self):
        for w in self.content.winfo_children():
            w.destroy()
        self._title("Add Show")
        movies = db.get_movies()
        self._form_movies = movies
        form = tk.Frame(self.content, bg=theme.BG)
        form.pack(anchor="w", padx=30, pady=14)

        def combo(row, label, values, width=30):
            tk.Label(form, text=label, bg=theme.BG, fg=theme.MUTED, font=theme.font(10),
                     anchor="e").grid(row=row, column=0, sticky="e", padx=(0, 10), pady=8)
            c = ttk.Combobox(form, state="readonly", width=width, values=values, font=theme.font(11))
            c.grid(row=row, column=1, sticky="w", pady=8)
            return c

        self.f_movie = combo(0, "Movie", [m["title"] for m in movies])
        days = [date.today() + timedelta(days=i) for i in range(14)]
        self._form_days = [d.isoformat() for d in days]
        self.f_date = combo(1, "Date", [d.strftime("%a, %d %b %Y") for d in days])
        self.f_slot = combo(2, "Time", [db.slot_label(k) for k in db.SLOTS])
        self.f_lang = combo(3, "Language", [])
        self.f_fmt = combo(4, "Type", [])
        tk.Label(form, text="Base price (₹)", bg=theme.BG, fg=theme.MUTED, font=theme.font(10),
                 anchor="e").grid(row=5, column=0, sticky="e", padx=(0, 10), pady=8)
        self.f_price = tk.Entry(form, width=10, font=theme.font(11), relief="solid", bd=1)
        self.f_price.insert(0, "200")
        self.f_price.grid(row=5, column=1, sticky="w", pady=8, ipady=3)

        def movie_changed(_e=None):          # only offer the languages / types this movie has
            m = movies[self.f_movie.current()]
            self.f_lang.config(values=m["languages"].split(","))
            self.f_fmt.config(values=m["formats"].split(","))
            self.f_lang.current(0)
            self.f_fmt.current(0)
        self.f_movie.bind("<<ComboboxSelected>>", movie_changed)
        self.f_movie.current(0)
        movie_changed()
        self.f_date.current(0)
        self.f_slot.current(2)

        row = tk.Frame(self.content, bg=theme.BG)
        row.pack(anchor="w", padx=30, pady=10)
        FlatButton(row, "Add Show", self._save_show).pack(side="left", padx=(0, 8))
        FlatButton(row, "Cancel", lambda: self.open("shows"), style="light").pack(side="left")

    def _save_show(self):
        try:
            db.admin_add_show(self._form_movies[self.f_movie.current()]["id"],
                              self._form_days[self.f_date.current()], self.f_slot.current() + 1,
                              self.f_lang.get(), self.f_fmt.get(), self.f_price.get())
        except db.DBError as err:
            messagebox.showerror("Cannot add show", str(err))
            return
        self.open("shows")

    # ------------------------------------------------------------------ movies list
    def _show_movies(self):
        self._title("Movies", "Add a movie, edit its details, or hide it from customers.")
        self.mtree = self._table((("id", "ID", 40), ("title", "Movie", 220), ("lang", "Languages", 130),
                                  ("type", "Type", 70), ("min", "Minutes", 70), ("vis", "Visible", 70)),
                                 height=10)
        self.mtree.bind("<Double-1>", lambda e: self._edit_selected())
        self._movies = {m["id"]: m for m in db.get_movies(include_hidden=True)}
        for m in self._movies.values():
            self.mtree.insert("", "end", iid=str(m["id"]), tags=() if m["active"] else ("muted",),
                              values=(m["id"], m["title"], m["languages"].replace(",", ", "),
                                      m["formats"].replace(",", ", "), m["runtime"],
                                      "Yes" if m["active"] else "Hidden"))
        row = tk.Frame(self.content, bg=theme.BG)
        row.pack(anchor="w", padx=30, pady=16)
        FlatButton(row, "Add Movie", lambda: self._movie_form(None)).pack(side="left", padx=(0, 8))
        FlatButton(row, "Edit Selected", self._edit_selected, style="light").pack(side="left", padx=8)
        FlatButton(row, "Hide / Show Selected", self._toggle_selected, style="light").pack(side="left", padx=8)

    def _selected_movie(self):
        sel = self.mtree.selection()
        if not sel:
            messagebox.showinfo("Select a movie", "Click a movie in the list first.")
            return None
        return self._movies[int(sel[0])]

    def _edit_selected(self):
        m = self._selected_movie()
        if m:
            self._movie_form(m)

    def _toggle_selected(self):
        m = self._selected_movie()
        if not m:
            return
        if m["active"]:
            ok = messagebox.askyesno("Hide movie", f"Hide '{m['title']}' from customers?\n"
                                     "Existing tickets stay valid.")
        else:
            ok = messagebox.askyesno("Show movie", f"Show '{m['title']}' to customers again?")
        if ok:
            db.set_movie_active(m["id"], not m["active"])
            self.open("movies")

    # ------------------------------------------------------------------ add / edit form
    def _movie_form(self, movie):
        for w in self.content.winfo_children():
            w.destroy()
        editing = movie is not None
        self._title("Edit Movie" if editing else "Add Movie")
        get = (lambda k: movie[k] or "") if editing else (lambda k: "")

        form = tk.Frame(self.content, bg=theme.BG)
        form.pack(anchor="w", padx=30, pady=14)
        self.entries = {}

        def field(row, col, key, label, width=24):
            tk.Label(form, text=label, bg=theme.BG, fg=theme.MUTED, font=theme.font(10),
                     anchor="e").grid(row=row, column=col * 2, sticky="e", padx=(0, 8), pady=6)
            e = tk.Entry(form, width=width, font=theme.font(11), relief="solid", bd=1)
            e.insert(0, str(get(key)))
            e.grid(row=row, column=col * 2 + 1, sticky="w", padx=(0, 22), pady=6, ipady=3)
            self.entries[key] = e

        field(0, 0, "title", "Movie name");            field(0, 1, "runtime", "Minutes", 10)
        field(1, 0, "director", "Director");           field(1, 1, "producer", "Producer")
        field(2, 0, "actors", "Actors");               field(2, 1, "cinematography", "Cinematography")
        field(3, 0, "production", "Production co.");   field(3, 1, "languages", "Languages (a, b)")

        tk.Label(form, text="Description", bg=theme.BG, fg=theme.MUTED, font=theme.font(10),
                 anchor="ne").grid(row=4, column=0, sticky="ne", padx=(0, 8), pady=6)
        self.desc = tk.Text(form, width=62, height=4, font=theme.font(11), relief="solid", bd=1, wrap="word")
        self.desc.insert("1.0", get("description"))
        self.desc.grid(row=4, column=1, columnspan=3, sticky="w", pady=6)

        tk.Label(form, text="Type", bg=theme.BG, fg=theme.MUTED, font=theme.font(10),
                 anchor="e").grid(row=5, column=0, sticky="e", padx=(0, 8), pady=6)
        types = tk.Frame(form, bg=theme.BG)
        types.grid(row=5, column=1, sticky="w")
        have = set(get("formats").split(",")) if editing else {"2D"}
        self.fmt_vars = {}
        for f in ("2D", "3D"):
            self.fmt_vars[f] = tk.BooleanVar(value=f in have)
            tk.Checkbutton(types, text=f, variable=self.fmt_vars[f], bg=theme.BG,
                           activebackground=theme.BG, font=theme.font(11)).pack(side="left", padx=(0, 10))

        self.poster = tk.StringVar(value=get("poster"))
        self.trailer = tk.StringVar(value=get("trailer"))
        self._file_row(form, 6, "Poster", self.poster,
                       [("Images", "*.jpg *.jpeg *.png *.webp")])
        self._file_row(form, 7, "Trailer (optional)", self.trailer, [("Video", "*.mp4 *.avi *.mov")])

        row = tk.Frame(self.content, bg=theme.BG)
        row.pack(anchor="w", padx=30, pady=10)
        FlatButton(row, "Save Changes" if editing else "Add Movie",
                   lambda: self._save(movie)).pack(side="left", padx=(0, 8))
        FlatButton(row, "Cancel", lambda: self.open("movies"), style="light").pack(side="left")

    def _file_row(self, form, row, label, var, kinds):
        tk.Label(form, text=label, bg=theme.BG, fg=theme.MUTED, font=theme.font(10),
                 anchor="e").grid(row=row, column=0, sticky="e", padx=(0, 8), pady=6)
        box = tk.Frame(form, bg=theme.BG)
        box.grid(row=row, column=1, columnspan=3, sticky="w")
        tk.Label(box, textvariable=var, bg=theme.BG, fg=theme.TEXT, font=theme.font(11),
                 width=30, anchor="w").pack(side="left")
        FlatButton(box, "Choose file...", lambda: self._browse(var, kinds), style="light",
                   size=10, pady=3).pack(side="left")

    def _browse(self, var, kinds):
        path = filedialog.askopenfilename(title="Choose a file", filetypes=kinds)
        if not path:
            return
        name = os.path.basename(path)
        dest = os.path.join(theme.ASSETS, name)
        # never overwrite a different file that already has this name
        stem, ext = os.path.splitext(name)
        n = 1
        while os.path.exists(dest) and os.path.abspath(dest) != os.path.abspath(path):
            name, n = f"{stem}_{n}{ext}", n + 1
            dest = os.path.join(theme.ASSETS, name)
        if os.path.abspath(dest) != os.path.abspath(path):
            shutil.copy(path, dest)
        var.set(name)

    def _save(self, movie):
        data = {k: e.get() for k, e in self.entries.items()}
        data["description"] = self.desc.get("1.0", "end")
        data["formats"] = ",".join(f for f, v in self.fmt_vars.items() if v.get())
        data["poster"], data["trailer"] = self.poster.get(), self.trailer.get()
        try:
            if movie is None:
                db.add_movie(data)
            else:
                db.update_movie(movie["id"], data)
        except db.DBError as err:
            messagebox.showerror("Cannot save", str(err))
            return
        messagebox.showinfo("Saved", "Movie saved.")
        self.open("movies")
