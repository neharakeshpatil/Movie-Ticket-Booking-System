"""About page."""
import tkinter as tk

import theme

ABOUT = (
    "Established in 2005, Cinemagic Theatre has been a beacon for movie enthusiasts, delivering "
    "top-notch cinematic experiences. Our commitment to excellence is evident in our "
    "state-of-the-art facilities and diverse film selection, ensuring every visit is "
    "unforgettable. Whether it's action-packed blockbusters, heartwarming dramas or captivating "
    "documentaries, Cinemagic promises to captivate audiences of all ages and tastes."
)
EXTRA = (
    "We also specialise in private screenings, tailored to your wishes. Whether it's an old "
    "classic or a cherished favourite, our exclusive setting ensures an unforgettable cinematic "
    "journey, with themed decorations and interactive activities to make your event special."
)
CONTACT = (
    "CineMagic Cinema Hall, Mahatma Gandhi Rd, opposite Shaan Cinema, Navpada, Vile Parle East, "
    "Mumbai, Maharashtra 400057\n"
    "Instagram @cinemagictheatre   |   Phone +91 123-456-7890   |   info@cinemagic.com"
)


class AboutPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        body = tk.Frame(self, bg=theme.BG)
        body.pack(fill="both", expand=True, padx=60, pady=24)
        self._section(body, "Welcome to Cinemagic Theatre", ABOUT)
        self._section(body, "Additional activities offered by us", EXTRA)

        footer = tk.Frame(self, bg=theme.PRIMARY)
        footer.pack(side="bottom", fill="x")
        tk.Label(footer, text=CONTACT, bg=theme.PRIMARY, fg="white", font=theme.font(11),
                 wraplength=860, pady=14).pack()

    def _section(self, parent, title, text):
        tk.Label(parent, text=title, bg=theme.BG, fg=theme.PRIMARY,
                 font=theme.font(18, "bold")).pack(anchor="w", pady=(14, 6))
        tk.Label(parent, text=text, bg=theme.BG, fg=theme.TEXT, font=theme.font(12),
                 wraplength=860, justify="left").pack(anchor="w")
