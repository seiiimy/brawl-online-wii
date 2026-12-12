"""Exercise the companion's actual Tk buttons against disposable staging."""
import re
import secrets
import time
import tkinter as tk

from account_window import AccountWindow
from accounts import Account


def exercise(mail):
    root = tk.Tk()
    root.withdraw()
    window = AccountWindow(root, staging=True)
    window.withdraw()

    def click(title):
        window.actions[title].invoke()
        limit = time.monotonic() + 30
        while window.busy:
            root.update()
            if time.monotonic() > limit:
                raise TimeoutError("Companion account test timed out")
            time.sleep(0.01)

    email = "card-ui-" + secrets.token_hex(6) + "@example.com"
    password = secrets.token_urlsafe(20) + "3Aa!"

    def credentials(secret):
        window.fields["Email"].insert(0, email)
        window.fields["Password"].insert(0, secret)
        assert window.fields["Password"]["show"]

    try:
        offset = mail.stat().st_size if mail.exists() else 0
        click("Create an account")
        credentials(password)
        window.fields["Display name"].insert(0, "LinkTest")
        click("Create account")
        session = window.session
        assert session.screen == "verify", window.status["text"]
        assert "Password" not in window.fields
        click("Refresh")
        assert session.screen == "verify"
        mail_text = mail.read_bytes()[offset:].decode()
        proof = re.search(r"verify-email[^ \n<>]*?token=([a-zA-Z0-9_-]+)", mail_text)
        assert proof
        assert Account(staging=True)._request("auth/verify-email", {"token": proof[1]})["verified"]
        click("Refresh")
        assert session.screen == "code", window.status["text"]
        entry = window.fields["Connect code"]
        assert entry.get() == "LINK"
        entry.delete(0, "end")
        entry.insert(0, "1")
        click("Activate online play")
        assert session.screen == "code"
        click("Activate online play")
        assert session.screen == "ready" and session.code.startswith("LINK#"), window.status["text"]
        code = session.code
        pc = Account(staging=True)
        pc.sign_in(email, password)
        assert pc.code == code and pc._token != session._token
        click("Refresh")
        assert window.status["text"] == "Up to date."
        click("Sign out")
        assert session.screen == "login" and session._token is None
        credentials("incorrect")
        click("Sign in")
        assert session.screen == "login" and not window.fields["Password"].get()
        credentials(password)
        click("Sign in")
        assert session.screen == "ready" and session.code == code
        click("Sign out")
        pc.refresh()
        assert pc.code == code and not pc.matches
        pc.logout()
        print("PASS companion Tk signup, email gate, activation, two sessions, failed and successful login, history, independent logout")
    finally:
        root.destroy()


def check_history(credentials, mode, native_name):
    """New UI session after Game Set. Do not borrow the in-game session."""
    root = tk.Tk()
    root.withdraw()
    try:
        for auth in credentials:
            window = AccountWindow(root, staging=True)
            window.withdraw()

            def click(title):
                window.actions[title].invoke()
                limit = time.monotonic() + 25
                while window.busy:
                    if time.monotonic() > limit:
                        raise TimeoutError("History UI timed out")
                    root.update()
                    time.sleep(.01)

            window.fields["Email"].insert(0, auth["email"])
            window.fields["Password"].insert(0, auth["password"])
            click("Sign in")
            click("Refresh")
            row, = window.session.matches
            assert row.startswith(mode.title()) and row.count("[Wii]") == 1
            assert native_name + " [Wii]" in row
            assert any(row in child.cget("text") for child in window.winfo_children()
                       if isinstance(child, tk.Label))
            click("Sign out")
            assert window.session.screen == "login"
            window.destroy()
        print("PASS both companion history views show the completed game and only the correct Wii badge")
    finally:
        root.destroy()
