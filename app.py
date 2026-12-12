"""Main application window: one Tk root, a navbar that never goes away, and swappable pages."""
import tkinter as tk
from tkinter import messagebox

import db
import theme
from theme import FlatButton


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cinemagic - Movie Ticket Booking")
        self.geometry("1000x740")
        self.minsize(900, 700)
        self.configure(bg=theme.BG)
        self.user = None          # the logged-in user row (or None)
        self.page = None

        self._build_navbar()
        self.container = tk.Frame(self, bg=theme.BG)
        self.container.pack(fill="both", expand=True)

        self.show_home()

    # ------------------------------------------------------------------ navbar
    def _build_navbar(self):
        nav = tk.Frame(self, bg=theme.PRIMARY)
        nav.pack(fill="x")
        brand = tk.Label(nav, text="Cinemagic", bg=theme.PRIMARY, fg="white",
                         font=theme.font(26, "bold"), cursor="hand2", padx=24, pady=12)
        brand.pack(side="left")
        brand.bind("<Button-1>", lambda e: self.show_home())

        for text, cmd in (("Movies", self.show_home), ("My Tickets", self.show_tickets),
                          ("About Us", self.show_about)):
            FlatButton(nav, text, cmd, style="nav", size=13, bold=False).pack(side="left")

        self.auth_frame = tk.Frame(nav, bg=theme.PRIMARY)
        self.auth_frame.pack(side="right", padx=16)
        self._refresh_auth_area()

    def _refresh_auth_area(self):
        for w in self.auth_frame.winfo_children():
            w.destroy()
        if self.user:
            if self.user["role"] == "admin":
                FlatButton(self.auth_frame, "Admin Panel", self.show_admin, style="light", size=11,
                           pady=4).pack(side="left", padx=(0, 8))
            hi = tk.Label(self.auth_frame, text=f"Hi, {self.user['full_name'].split()[0]}",
                          bg=theme.PRIMARY, fg="white", font=theme.font(12), cursor="hand2")
            hi.pack(side="left", padx=8)
            hi.bind("<Button-1>", lambda e: self.show_account())      # opens My Account
            FlatButton(self.auth_frame, "Logout", self.logout, style="nav", size=12,
                       bold=False).pack(side="left")
        else:
            FlatButton(self.auth_frame, "Admin", self.show_admin_login, style="light", size=11,
                       pady=4).pack(side="left", padx=(0, 10))
            FlatButton(self.auth_frame, "Login", self.show_login, style="nav", size=12,
                       bold=False).pack(side="left")
            FlatButton(self.auth_frame, "Register", self.show_register, style="nav", size=12,
                       bold=False).pack(side="left")

    # ------------------------------------------------------------------ session
    def set_user(self, user):
        self.user = user
        self._refresh_auth_area()

    def logout(self):
        self.set_user(None)
        messagebox.showinfo("Logged out", "You have been logged out.")
        self.show_home()

    def require_login(self, resume):
        """Return True if logged in. Otherwise send the user to login, then call `resume()`."""
        if self.user:
            return True
        messagebox.showinfo("Login required", "Please log in to continue.")
        self.show_login(next_page=resume)
        return False

    # ------------------------------------------------------------------ navigation
    def show_page(self, page_class, **kwargs):
        if self.page is not None:
            self.page.destroy()
        self.page = page_class(self.container, self, **kwargs)
        self.page.pack(fill="both", expand=True)

    # imports are done lazily so pages can import `app` types without cycles
    def show_home(self):
        from pages.home import HomePage
        self.show_page(HomePage)

    def show_movie(self, movie_id):
        from pages.movie import MoviePage
        self.show_page(MoviePage, movie_id=movie_id)

    def show_booking(self, movie_id, show_id=None, seats=None):
        from pages.booking import BookingPage
        self.show_page(BookingPage, movie_id=movie_id, show_id=show_id, seats=seats)

    def show_ticket(self, booking_id):
        from pages.tickets import TicketPage
        self.show_page(TicketPage, booking_id=booking_id)

    def show_tickets(self):
        if not self.require_login(self.show_tickets):
            return
        from pages.tickets import MyTicketsPage
        self.show_page(MyTicketsPage)

    def show_login(self, next_page=None):
        from pages.auth import LoginPage
        self.show_page(LoginPage, next_page=next_page)

    def show_register(self, next_page=None):
        from pages.auth import RegisterPage
        self.show_page(RegisterPage, next_page=next_page)

    def show_admin(self, section="dashboard"):
        if not (self.user and self.user["role"] == "admin"):
            self.show_admin_login()            # not signed in as admin: ask them to
            return
        from pages.admin import AdminPage
        self.show_page(AdminPage, section=section)

    def show_admin_login(self):
        from pages.auth import AdminLoginPage
        self.show_page(AdminLoginPage)

    def show_account(self):
        if not self.user:
            self.show_login()
            return
        from pages.account import AccountPage
        self.show_page(AccountPage)

    def show_about(self):
        from pages.about import AboutPage
        self.show_page(AboutPage)


def run():
    db.init_db()
    App().mainloop()
