"""Account page: who you are + change password (customers and admins)."""
import tkinter as tk
from tkinter import messagebox

import db
import theme
from theme import FlatButton, labeled_entry


class AccountPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app
        user = app.user
        card = tk.Frame(self, bg=theme.CARD, highlightbackground=theme.BORDER,
                        highlightthickness=1, padx=40, pady=26)
        card.place(relx=0.5, rely=0.46, anchor="center")

        tk.Label(card, text="My Account", bg=theme.CARD, fg=theme.TEXT,
                 font=theme.font(22, "bold")).pack(anchor="w")
        role = "Administrator" if user["role"] == "admin" else "Customer"
        tk.Label(card, text=f"{user['full_name']}  |  {user['email']}  |  {role}", bg=theme.CARD,
                 fg=theme.MUTED, font=theme.font(11)).pack(anchor="w", pady=(2, 10))

        tk.Label(card, text="Change password", bg=theme.CARD, fg=theme.PRIMARY,
                 font=theme.font(14, "bold")).pack(anchor="w", pady=(10, 0))
        self.old = labeled_entry(card, "Current password", show="*", width=38)
        self.new = labeled_entry(card, "New password (min 6 characters)", show="*", width=38)
        self.new2 = labeled_entry(card, "Re-enter new password", show="*", width=38)
        row = tk.Frame(card, bg=theme.CARD)
        row.pack(fill="x", pady=(20, 0))
        FlatButton(row, "Update password", self.submit).pack(side="left")
        if user["role"] == "admin":
            FlatButton(row, "Back to Admin Panel", app.show_admin, style="light").pack(side="left", padx=10)
        self.old.focus_set()
        self.new2.bind("<Return>", lambda e: self.submit())

    def submit(self):
        try:
            db.change_password(self.app.user["id"], self.old.get(), self.new.get(), self.new2.get())
        except db.DBError as err:
            messagebox.showerror("Cannot change password", str(err))
            return
        for e in (self.old, self.new, self.new2):
            e.delete(0, tk.END)
        messagebox.showinfo("Done", "Your password has been changed.")
