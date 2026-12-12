"""Independent account view for the Wii companion. Brawl Online by Sarahkittyy."""
import queue
import re
import threading
import tkinter as tk
from tkinter import ttk

from accounts import Account, AccountError


class AccountWindow(tk.Toplevel):
    def __init__(self, root, *, staging=False):
        super().__init__(root)
        self.session = Account(staging=staging)
        self.title("Brawl Online   /   Account")
        self.transient(root)
        self.configure(bg="#1f1f1f", padx=24, pady=20)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.grab_set()
        self.events = queue.Queue()
        self.logout_failed = False
        self.busy = False
        self.register = False
        self.render()

    def render(self, message=""):
        for widget in self.winfo_children():
            widget.destroy()
        self.fields = {}
        self.actions = {}
        account = self.session

        def text(value, size=11, color="#e9e9e9"):
            label = tk.Label(self, text=value, font=("Segoe UI", size), bg="#1f1f1f",
                             fg=color, justify="left", anchor="w", wraplength=465)
            label.pack(fill="x", pady=4)
            return label

        def field(title, value=""):
            text(title, 10)
            entry = tk.Entry(self, bg="#303030", fg="white", insertbackground="white",
                             width=43, font=("Segoe UI", 12), relief="flat", exportselection=False,
                             show="*" if title == "Password" else "")
            entry.pack(fill="x", ipady=5)
            entry.insert(0, value)
            self.fields[title] = entry

        def action(title, fn, primary=False):
            button = ttk.Button(self, text=title, command=fn,
                                style="Primary.TButton" if primary else "TButton")
            button.pack(fill="x", pady=3)
            self.actions[title] = button

        text("BRAWL ONLINE    /    ACCOUNT", 10, "#b4b4b4")
        text("Brawl Online by Sarahkittyy    /    Wii development by Seimy", 10)
        if account._staging:
            text("Local test server   /   Test accounts only", 10, "#ffd695")
        if account.screen == "login":
            title = "Create account" if self.register else "Sign in"
            text(title, 20)
            text("Use your Brawl Online account. This preview checks your profile here. "
                 "Your SD card and PC launcher session stay separate.", 10)
            if self.register:
                field("Display name")
            field("Email")
            field("Password")
            self.status = text(message, 10, "#ffd695")
            action(title, self.submit, True)
            action("Already registered? Sign in" if self.register else "Create an account", self.toggle)
            self.bind("<Return>", lambda event: self.submit())
            next(iter(self.fields.values())).focus_set()
            return
        self.unbind("<Return>")
        text(account.name, 20)
        if account.screen == "verify":
            text("Open the verification link in your email, then refresh here.")
            action("Resend verification email", lambda: self.start(account.resend, "Check your inbox."))
        elif account.screen == "code":
            text("Choose 2 to 4 letters. Brawl Online adds your number.")
            field("Connect code", re.sub("[^A-Za-z]", "", account.name).upper()[:4])
            action("Activate online play", lambda: self.start(
                account.activate, "", self.fields["Connect code"].get()), True)
        else:
            text(account.code, 16)
            text("Recent Direct and Unranked games", 11)
            text("\n".join(account.matches) or "Refresh to check for recent games.", 10)
        self.status = text(message, 10, "#ffd695")
        action("Refresh", self.refresh, True)
        action("Sign out", lambda: self.start(account.logout, closing=False))
        if self.logout_failed:
            action("Close locally only", self.destroy)

    def toggle(self):
        self.register = not self.register
        self.render()

    def submit(self):
        if self.busy or "Password" not in self.fields:
            return
        password = self.fields["Password"].get()
        self.fields["Password"].delete(0, "end")
        self.start(self.session.sign_in, "", self.fields["Email"].get(), password,
                   self.fields["Display name"].get() if self.register else None)

    def refresh(self):
        self.start(self.session.refresh, "Up to date.")

    def start(self, fn, message="", *args, closing=False):
        if self.busy:
            return
        self.busy = True
        self.logout_failed = False
        self.signing_out = fn == self.session.logout
        self.status.configure(text="Contacting Brawl Online...")
        for widget in [*self.actions.values(), *self.fields.values()]:
            widget.configure(state="disabled")

        def work():
            try:
                fn(*args)
                self.events.put((message, closing))
            except AccountError as exc:
                self.events.put((str(exc), False))
            except Exception:
                self.events.put(("Unexpected response. Retry or sign out.", False))

        threading.Thread(target=work).start()
        self.after(40, self.poll)

    def poll(self):
        try:
            message, closing = self.events.get_nowait()
        except queue.Empty:
            self.after(40, self.poll)
            return
        self.busy = False
        if closing:
            self.destroy()
            return
        if self.signing_out and self.session.screen != "login":
            self.logout_failed = True
            message = "Sign-out failed. Retry or close locally. The server session may remain active."
        if self.session.screen != "login":
            self.register = False
        self.render(message)

    def close(self):
        if self.busy:
            return
        if self.session.screen == "login":
            self.destroy()
        else:
            self.start(self.session.logout, closing=True)
