"""Independent account view for the Wii companion. Brawl Online by sarahkittyy."""
import queue
import re
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import wii_account
from link_pc import PcAccount, pc_path
from volumes import verify_volume

from accounts import Account, AccountError


class AccountWindow(tk.Toplevel):
    def __init__(self, root, *, staging=False):
        super().__init__(root)
        self.friends_open = False
        self.rooms_open = False
        self.room_timer = None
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
        if self.room_timer is not None:
            self.after_cancel(self.room_timer)
            self.room_timer = None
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

        def action(title, fn, primary=False, parent=None):
            button = ttk.Button(parent if parent is not None else self, text=title, command=fn,
                                style="Primary.TButton" if primary else "TButton")
            button.pack(side="left" if parent is not None else "top", fill="x", expand=parent is not None, pady=3)
            self.actions[title] = button

        text("BRAWL ONLINE    /    ACCOUNT", 10, "#b4b4b4")
        text("Brawl Online by sarahkittyy    /    Wii port by Hero88go and Seimy", 10)
        if account._staging:
            text("Local test server   /   Test accounts only", 10, "#ffd695")
        if account.screen == "login":
            self.rooms_open = False
            title = "Create account" if self.register else "Sign in"
            text(title, 20)
            text("Use your Brawl Online login or create an account. "
                 "After verification, choose Link Wii to save a game profile.", 10)
            if not account._staging and not self.register:
                action("Use my PC launcher login", self.link_pc, True)
                text("Or sign in below with email",10)
            if self.register:
                field("Display name")
            field("Email")
            field("Password")
            self.status = text(message, 10, "#ffd695")
            action(title, self.submit, True)
            action("Already registered? Sign in" if self.register else "Create an account", self.toggle)
            if not account._staging:
                action("Unlink Wii",lambda:self.card_link(True))
            self.bind("<Return>", lambda event: self.submit())
            next(iter(self.fields.values())).focus_set()
            return
        self.unbind("<Return>")
        if self.rooms_open and account.screen=="ready":
            text("Brawl Online   /   Rooms",18)
            if account.presence is not None:
                online,waiting,rooms=account.presence
                text(f"{online} online" + (f"    /    {waiting} searching Unranked" if waiting is not None else ""),14,"#90d8c9")
                box = tk.Listbox(self, height=8, width=48, bg="#303030", fg="white",
                                 relief="flat", exportselection=False, font=("Segoe UI",11))
                box.pack(fill="both", expand=True)
                for row in rooms or ["No rooms to show."]:
                    box.insert("end",row)
                text("View only. Refreshes every 15 seconds.",10)
            else:
                text("Live player counts unavailable.",11)
            self.status=text(message,10,"#ffd695")
            def back():
                self.rooms_open=False
                account.presence=None
                self.render()
            action("Refresh rooms",self.show_rooms)
            action("Back to account",back)
            if account.presence is not None:
                self.room_timer=self.after(15000,self.show_rooms)
            return
        if self.friends_open and account.screen == "ready":
            self.friends_view(text, field, action, message)
            return
        self.friends_open = False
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
            if not account._staging:
                row=tk.Frame(self,bg="#1f1f1f")
                row.pack(fill="x")
                action("Link Wii",self.card_link,True,row)
                action("Unlink Wii",lambda:self.card_link(True),False,row)
                text("Signing out here leaves the Wii linked. Unlink before sharing your card.",10)
            action("Players online and rooms", self.show_rooms)
            action("Friends", self.show_friends)
            text("Recent Direct and Unranked matches", 11)
            if account.matches:
                wins, losses = account.record
                text(f"Games shown    {wins} W    {losses} L", 11, "#90d8c9")
                text("\n".join(account.matches), 10)
            else:
                text("No recent matches to show." if account.record is not None
                     else "Refresh to check for recent games.", 10)
        self.status = text(message, 10, "#ffd695")
        action("Refresh", self.refresh, True)
        action("Sign out", lambda: self.start(account.logout, closing=False))
        if self.logout_failed:
            action("Close locally only", self.destroy)

    def link_pc(self):
        if self.busy or self.session._staging:
            return
        try:
            path=pc_path()
            if not path.is_file():
                chosen=filedialog.askopenfilename(parent=self,
                    title="Choose Brawl Online / User / Online / user.json",
                    filetypes=[("Brawl Online profile","user.json")])
                if not chosen: return
                path=Path(chosen)
                if path.name.lower()!="user.json" or path.parent.name.lower()!="online" or path.drive.startswith(chr(92)*2):
                    raise ValueError
            account=PcAccount(path)
        except (ValueError,AccountError,OSError,KeyError):
            self.render("Sign in to Brawl Online on PC and launch the game once.")
            return
        self.card_link(source=account)

    def card_link(self,remove=False,source=None):
        if self.busy or self.session._staging:
            return
        source=source or self.session
        selected=filedialog.askdirectory(parent=self,title="Select the Wii SD card or USB drive root",mustexist=True)
        if not selected:
            return
        root=Path(selected)
        try:
            volume=verify_volume(root)
            if volume and root.resolve()!=volume.root:
                raise ValueError
        except (OSError,ValueError):
            self.render("Select the SD or USB drive itself, outside the apps folder.")
            return
        if remove:
            if messagebox.askyesno("Unlink Wii",f"Remove the Wii game login from {root}? Your PC account stays signed in.",parent=self,default="no"):
                self.start(wii_account.unlink,"Wii link removed. Restart the game.",root,volume)
            return
        if not messagebox.askyesno("Link Wii",
                f"Save {source.code} to {root}? Anyone with this drive can use its game key. "
                "Only link a private SD card or USB drive.",parent=self,default="no"):
            return
        backup=messagebox.askyesnocancel("Back up first?", "Save a backup of this card on the computer before linking? The game key is excluded.",parent=self,default="yes")
        if backup is not None:
            self.start(wii_account.link,"Wii profile saved. Safely eject your drive.",source,root,volume,backup)
            self.status.configure(text="Backing up and linking your Wii..." if backup else "Linking your Wii...")

    def show_rooms(self):
        if not self.busy:
            self.rooms_open=True
            self.start(self.session.rooms)

    def show_friends(self):
        self.friends_open = True
        self.start(self.session.friends)

    def friends_view(self, text, field, action, message):
        text("Friends", 18)
        field("Friend code")
        action("Send friend request", lambda: self.start(
            self.session.friends, "Request processed.", "send", self.fields["Friend code"].get()))
        box = tk.Frame(self, bg="#303030")
        box.pack(fill="both", expand=True, pady=6)
        scroll = ttk.Scrollbar(box)
        scroll.pack(side="right", fill="y")
        self.roster = tk.Listbox(box, height=6, relief="flat", bg="#303030", fg="white",
                                 font=("Segoe UI", 11), selectbackground="#475874",
                                 exportselection=False, yscrollcommand=scroll.set)
        self.roster.pack(fill="both", expand=True)
        scroll.configure(command=self.roster.yview)
        for group, _, name, code in self.session.contacts:
            self.roster.insert("end", f"  {group}     {name}     {code}")
        self.status = text(message or "Select a friend or an incoming request.", 10, "#ffd695")

        def selected(operation):
            indices = self.roster.curselection()
            if not indices:
                self.status.configure(text="Select a player first.")
                return
            group, uid, _, code = self.session.contacts[indices[0]]
            if operation == "copy":
                if group != "Friends" or not code:
                    self.status.configure(text="Select a friend with a Direct code.")
                    return
                self.clipboard_clear()
                self.clipboard_append(code)
                self.status.configure(text="Copied the code for Direct.")
            else:
                self.start(self.session.friends, "Friends updated.", operation, uid)

        action("Copy Direct code", lambda: selected("copy"), True)
        decisions = ttk.Frame(self)
        decisions.pack(fill="x")
        action("Accept request", lambda: selected("accept"), parent=decisions)
        action("Decline request", lambda: selected("decline"), parent=decisions)
        action("Refresh friends", self.show_friends)

        def back():
            self.friends_open = False
            self.render()
        action("Back to account", back)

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
