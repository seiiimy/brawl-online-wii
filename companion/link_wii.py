"""Standalone link tool for an existing signed Brawl Online for Wii install."""
import argparse
import tkinter as tk
from account_window import AccountWindow


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="Check the login form offline")
    args = parser.parse_args()
    root = tk.Tk()
    root.withdraw()
    try:
        account = AccountWindow(root)
        if args.smoke:
            account.withdraw()
            root.update_idletasks()
            assert account.session.screen == "login"
            assert account.fields and account.actions
            account.close()
            return
        account.wm_transient("")
        account.deiconify()
        root.wait_window(account)
    finally:
        root.destroy()


if __name__ == "__main__":
    main()
