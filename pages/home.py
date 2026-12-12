"""Home page: grid of now-showing movies (searchable), loaded from the database."""
import tkinter as tk

import db
import theme
from theme import FlatButton

COLUMNS = 3
POSTER_SIZE = (270, 180)


class HomePage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app
        self.movies = db.get_movies()

        head = tk.Frame(self, bg=theme.BG)
        head.pack(fill="x", padx=40, pady=(24, 4))
        tk.Label(head, text="Now Showing", bg=theme.BG, fg=theme.TEXT,
                 font=theme.font(22, "bold")).pack(side="left")
        self.query = tk.StringVar()
        tk.Entry(head, textvariable=self.query, width=24, font=theme.font(12), relief="solid",
                 bd=1).pack(side="right", ipady=4)
        tk.Label(head, text="Search title, language or actor:", bg=theme.BG, fg=theme.MUTED,
                 font=theme.font(10)).pack(side="right", padx=8)
        tk.Label(self, text="Click a movie or Details to read about it, or Book Now to pick seats.",
                 bg=theme.BG, fg=theme.MUTED, font=theme.font(11)).pack(anchor="w", padx=40)

        self.scroll = theme.ScrollFrame(self)
        self.scroll.pack(fill="both", expand=True)
        self.query.trace_add("write", lambda *a: self._render())
        self._render()

    def _render(self):
        grid = self.scroll.inner
        for w in grid.winfo_children():
            w.destroy()
        q = self.query.get().strip().lower()
        shown = [m for m in self.movies if q in " ".join(
            (m["title"], m["languages"], m["actors"] or "")).lower()]
        if not shown:
            tk.Label(grid, text="No movies match your search.", bg=theme.BG, fg=theme.MUTED,
                     font=theme.font(13)).grid(row=0, column=0, padx=200, pady=80)
        for i, movie in enumerate(shown):
            self._card(grid, movie).grid(row=i // COLUMNS, column=i % COLUMNS, padx=14, pady=12)
        tk.Frame(grid, height=10, bg=theme.BG).grid(row=99, column=0)

    def _card(self, parent, movie):
        card = tk.Frame(parent, bg=theme.CARD, highlightbackground=theme.BORDER,
                        highlightthickness=1)
        img = theme.load_image(movie["poster"], POSTER_SIZE)
        poster = tk.Label(card, image=img, bg=theme.CARD, cursor="hand2")
        poster.pack()
        open_movie = lambda e=None, mid=movie["id"]: self.app.show_movie(mid)
        title = tk.Label(card, text=movie["title"], bg=theme.CARD, fg=theme.TEXT, wraplength=250,
                         font=theme.font(13, "bold"), height=2, cursor="hand2")
        title.pack(padx=10, pady=(8, 0))
        meta = tk.Label(card, text=f"{movie['runtime']} min  |  {movie['languages'].replace(',', ', ')}",
                        bg=theme.CARD, fg=theme.MUTED, font=theme.font(10), cursor="hand2")
        meta.pack()
        # clicking the poster, the title or the info line opens the movie's details page
        for w in (poster, title, meta):
            w.bind("<Button-1>", open_movie)
        buttons = tk.Frame(card, bg=theme.CARD)
        buttons.pack(pady=12)
        FlatButton(buttons, "Details", open_movie, style="light", size=11).pack(side="left", padx=4)
        FlatButton(buttons, "Book Now", lambda mid=movie["id"]: self.app.show_booking(mid),
                   size=11).pack(side="left", padx=4)
        return card
