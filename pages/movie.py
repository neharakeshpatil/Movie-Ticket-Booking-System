"""Movie detail page, with an optional trailer that plays without freezing the window."""
import os
import tkinter as tk

from PIL import Image, ImageOps, ImageTk

import db
import theme
from theme import FlatButton

try:
    import cv2  # optional - only needed for the trailer
except ImportError:  # pragma: no cover
    cv2 = None

VIDEO_SIZE = (400, 225)


class MoviePage(tk.Frame):
    def __init__(self, parent, app, movie_id):
        super().__init__(parent, bg=theme.BG)
        self.app = app
        self.movie = db.get_movie(movie_id)
        self._cap = None
        self._after_id = None

        m = self.movie
        back = tk.Label(self, text="< Back to movies", bg=theme.BG, fg=theme.PRIMARY,
                        cursor="hand2", font=theme.font(11, "bold"))
        back.pack(anchor="w", padx=40, pady=(16, 0))
        back.bind("<Button-1>", lambda e: app.show_home())

        body = tk.Frame(self, bg=theme.BG)
        body.pack(fill="both", expand=True, padx=40, pady=14)

        # left: poster / trailer
        left = tk.Frame(body, bg=theme.BG)
        left.pack(side="left", anchor="n")
        self.screen = tk.Label(left, image=theme.load_image(m["poster"], VIDEO_SIZE),
                               bg="black")
        self.screen.pack()
        self.trailer_btn = None
        if m["trailer"] and cv2 is not None and os.path.exists(
                os.path.join(theme.ASSETS, m["trailer"])):
            self.trailer_btn = FlatButton(left, "Play Trailer", self.toggle_trailer,
                                          style="light", size=11)
            self.trailer_btn.pack(pady=10)

        # right: details
        right = tk.Frame(body, bg=theme.BG)
        right.pack(side="left", fill="both", expand=True, padx=(30, 0), anchor="n")
        tk.Label(right, text=m["title"], bg=theme.BG, fg=theme.TEXT,
                 font=theme.font(24, "bold"), wraplength=460, justify="left").pack(anchor="w")
        tk.Label(right, text=m["description"], bg=theme.BG, fg=theme.TEXT, wraplength=460,
                 justify="left", font=theme.font(12)).pack(anchor="w", pady=(10, 14))

        facts = [("Actors", m["actors"]), ("Directed by", m["director"]),
                 ("Produced by", m["producer"]), ("Cinematography", m["cinematography"]),
                 ("Production", m["production"]),
                 ("Running time", f"{m['runtime']} min"),
                 ("Languages", m["languages"].replace(",", ", ")),
                 ("Type", m["formats"].replace(",", ", "))]
        facts = [(k, v) for k, v in facts if v]      # skip anything left blank
        for label, value in facts:
            row = tk.Frame(right, bg=theme.BG)
            row.pack(anchor="w", pady=2)
            tk.Label(row, text=label, width=14, anchor="w", bg=theme.BG, fg=theme.MUTED,
                     font=theme.font(11)).pack(side="left")
            tk.Label(row, text=value, bg=theme.BG, fg=theme.TEXT, wraplength=320, justify="left",
                     font=theme.font(11, "bold")).pack(side="left")

        FlatButton(right, "Book Tickets", lambda: app.show_booking(m["id"]),
                   size=14, padx=30, pady=10).pack(anchor="w", pady=26)

    # ------------------------------------------------------------------ trailer
    def toggle_trailer(self):
        if self._cap is not None:
            self.stop_trailer()
            return
        path = os.path.join(theme.ASSETS, self.movie["trailer"])
        self._cap = cv2.VideoCapture(path)
        fps = self._cap.get(cv2.CAP_PROP_FPS) or 25
        self._delay = max(1, int(1000 / fps))       # play at the video's real speed
        self.trailer_btn.config(text="Stop Trailer")
        self._next_frame()

    def _next_frame(self):
        if self._cap is None:
            return
        ok, frame = self._cap.read()
        if not ok:
            self.stop_trailer()
            return
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        # pad with black bars instead of stretching, so the picture is never squashed
        photo = ImageTk.PhotoImage(ImageOps.pad(Image.fromarray(frame), VIDEO_SIZE, color="black"))
        self.screen.config(image=photo)
        self.screen.image = photo
        # schedule the next frame instead of looping, so the UI stays responsive
        self._after_id = self.after(self._delay, self._next_frame)

    def stop_trailer(self):
        if self._after_id:
            self.after_cancel(self._after_id)
            self._after_id = None
        if self._cap is not None:
            self._cap.release()
            self._cap = None
        if self.trailer_btn is not None and self.trailer_btn.winfo_exists():
            self.trailer_btn.config(text="Play Trailer")
        poster = theme.load_image(self.movie["poster"], VIDEO_SIZE)
        if self.screen.winfo_exists():
            self.screen.config(image=poster)

    def destroy(self):
        # make sure the video stops when the user navigates away
        if self._after_id:
            self.after_cancel(self._after_id)
            self._after_id = None
        if self._cap is not None:
            self._cap.release()
            self._cap = None
        super().destroy()
