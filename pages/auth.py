"""Login and registration pages."""
import tkinter as tk
from tkinter import messagebox

import db
import theme
from theme import FlatButton, labeled_entry


class _AuthPage(tk.Frame):
    """Shared layout: illustration on the left, a white form card on the right."""

    def __init__(self, parent, app, next_page=None):
        super().__init__(parent, bg=theme.BG)
        self.app = app
        self.next_page = next_page
        tk.Label(self, image=theme.load_image("bg.png", (380, 380)), bg=theme.BG).pack(
            side="left", padx=(40, 0))
        self.card = tk.Frame(self, bg=theme.CARD, highlightbackground=theme.BORDER,
                             highlightthickness=1, padx=36, pady=24)
        self.card.pack(side="left", expand=True, padx=40)

    def _title(self, text):
        tk.Label(self.card, text=text, bg=theme.CARD, fg=theme.TEXT,
                 font=theme.font(22, "bold")).pack(anchor="w")

    def _finish(self, user):
        """Log the user in, then continue to wherever they were heading."""
        self.app.set_user(user)
        if self.next_page:
            self.next_page()
        else:
            self.app.show_home()


class LoginPage(_AuthPage):
    def __init__(self, parent, app, next_page=None):
        super().__init__(parent, app, next_page)
        self._title("Welcome back")
        self.email = labeled_entry(self.card, "Email")
        self.password = labeled_entry(self.card, "Password", show="*")
        FlatButton(self.card, "Login", self.submit, size=13).pack(fill="x", pady=(22, 10))

        row = tk.Frame(self.card, bg=theme.CARD)
        row.pack()
        tk.Label(row, text="Don't have an account?", bg=theme.CARD, fg=theme.MUTED,
                 font=theme.font(10)).pack(side="left")
        link = tk.Label(row, text=" Create one", bg=theme.CARD, fg=theme.PRIMARY,
                        cursor="hand2", font=theme.font(10, "bold"))
        link.pack(side="left")
        link.bind("<Button-1>", lambda e: app.show_register(next_page=next_page))

        self.email.focus_set()
        self.password.bind("<Return>", lambda e: self.submit())
        self.email.bind("<Return>", lambda e: self.password.focus_set())

    def submit(self):
        try:
            user = db.login_user(self.email.get(), self.password.get())
        except db.DBError as err:
            messagebox.showerror("Login failed", str(err))
            return
        self._finish(user)


class RegisterPage(_AuthPage):
    def __init__(self, parent, app, next_page=None):
        super().__init__(parent, app, next_page)
        self._title("Create your account")
        self.name = labeled_entry(self.card, "Full name")
        self.email = labeled_entry(self.card, "Email")

        row = tk.Frame(self.card, bg=theme.CARD)
        row.pack(fill="x", pady=(10, 0))
        self.gender = tk.StringVar(value="")
        for text in ("Male", "Female", "Other"):
            tk.Radiobutton(row, text=text, variable=self.gender, value=text, bg=theme.CARD,
                           activebackground=theme.CARD, font=theme.font(11)).pack(side="left")
        tk.Label(row, text="Age", bg=theme.CARD, fg=theme.MUTED, font=theme.font(10)).pack(
            side="left", padx=(16, 4))
        self.age = tk.Entry(row, width=5, font=theme.font(12), relief="solid", bd=1)
        self.age.pack(side="left", ipady=3)

        self.password = labeled_entry(self.card, "Password (min 6 characters)", show="*")
        self.password2 = labeled_entry(self.card, "Re-enter password", show="*")
        FlatButton(self.card, "Register", self.submit, size=13).pack(fill="x", pady=(22, 10))

        link = tk.Label(self.card, text="Already have an account? Login", bg=theme.CARD,
                        fg=theme.PRIMARY, cursor="hand2", font=theme.font(10, "bold"))
        link.pack()
        link.bind("<Button-1>", lambda e: app.show_login(next_page=next_page))
        self.name.focus_set()

    def submit(self):
        try:
            db.register_user(self.name.get(), self.email.get(), self.gender.get(),
                             self.age.get(), self.password.get(), self.password2.get())
            user = db.login_user(self.email.get(), self.password.get())
        except db.DBError as err:
            messagebox.showerror("Registration failed", str(err))
            return
        messagebox.showinfo("Welcome!", "Your account has been created.")
        self._finish(user)


class AdminLoginPage(tk.Frame):
    """Separate sign-in for staff. A customer account is refused here."""

    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app
        card = tk.Frame(self, bg=theme.CARD, highlightbackground=theme.BORDER, highlightthickness=1)
        card.place(relx=0.5, rely=0.45, anchor="center")
        band = tk.Frame(card, bg=theme.PRIMARY)
        band.pack(fill="x")
        tk.Label(band, text="ADMIN SIGN IN", bg=theme.PRIMARY, fg="white",
                 font=theme.font(13, "bold"), padx=30, pady=12).pack()
        body = tk.Frame(card, bg=theme.CARD, padx=40, pady=22)
        body.pack()
        tk.Label(body, text="Cinemagic staff only", bg=theme.CARD, fg=theme.MUTED,
                 font=theme.font(10)).pack(anchor="w")
        self.email = labeled_entry(body, "Admin email", width=34)
        self.password = labeled_entry(body, "Password", show="*", width=34)
        FlatButton(body, "Sign in", self.submit, size=13).pack(fill="x", pady=(22, 10))
        back = tk.Label(body, text="< Back to customer login", bg=theme.CARD, fg=theme.PRIMARY,
                        cursor="hand2", font=theme.font(10, "bold"))
        back.pack()
        back.bind("<Button-1>", lambda e: app.show_login())

        # First-run help, shown only while the default password is still in use.
        admin = db.get_user_by_email(db.ADMIN_EMAIL)
        if admin and db.verify_password(db.ADMIN_PASSWORD, admin["password_hash"]):
            tk.Label(body, bg=theme.CARD, fg=theme.MUTED, font=theme.font(9), justify="left",
                     text=f"First run? Use {db.ADMIN_EMAIL}\nwith password {db.ADMIN_PASSWORD}"
                          " (you'll be asked to change it).").pack(pady=(14, 0))
        self.email.focus_set()
        self.email.bind("<Return>", lambda e: self.password.focus_set())
        self.password.bind("<Return>", lambda e: self.submit())

    def submit(self):
        try:
            user = db.login_user(self.email.get(), self.password.get())
            if user["role"] != "admin":
                raise db.DBError("Invalid admin email or password.")   # same message on purpose
        except db.DBError as err:
            messagebox.showerror("Sign in failed", str(err))
            self.password.delete(0, tk.END)
            return
        self.app.set_user(user)
        if db.verify_password(db.ADMIN_PASSWORD, user["password_hash"]):
            messagebox.showinfo("Change your password",
                                "You are still using the default admin password.\n"
                                "Please choose a new one now.")
            self.app.show_account()
        else:
            self.app.show_admin()
