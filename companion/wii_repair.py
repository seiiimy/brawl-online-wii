"""Brawl Online for Wii repair: sends the signed public boot.dol to Homebrew Channel over
Wi-Fi (Wiiload protocol 0.5, TCP 4299). The app then reinstalls the current signed release
into its own folder on the Wii (see folderCurrent in console/main.cpp). Nothing is copied
by hand and the SD card or USB drive stays in the Wii.

  wii_repair.py [--ip 192.168.1.20] [--dol boot.dol]   (no --ip: small window asks for it)
"""
import argparse, hashlib, os, socket, struct, sys, zlib

DOL_SHA = "6c9e6f1e"   # signed Brawl Online for Wii v34 (prefix of its SHA-256)

def bundled(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)

def load_dol(path):
    data = open(path, "rb").read()
    if not hashlib.sha256(data).hexdigest().startswith(DOL_SHA):
        raise SystemExit("boot.dol is not the signed Brawl Online for Wii build")
    return data

def send(ip, data, name="brawl-online-repair.dol", timeout=10):
    packed = zlib.compress(data, 6)
    args = name.encode() + b"\0"
    with socket.create_connection((ip, 4299), timeout=timeout) as s:
        s.sendall(b"HAXX" + bytes((0, 5)) + struct.pack(">H", len(args)))
        s.sendall(struct.pack(">II", len(packed), len(data)))
        for i in range(0, len(packed), 4096):
            s.sendall(packed[i:i + 4096])
        s.sendall(args)

def gui(data):
    import tkinter as tk
    root = tk.Tk(); root.title("Brawl Online for Wii: reparar / repair")
    tk.Label(root, justify="left", text=(
        "1. Wii: abre Homebrew Channel con internet (la IP sale arriba a la derecha).\n"
        "   Open Homebrew Channel online (its IP is shown top right).\n"
        "2. Escribe esa IP y pulsa Enviar. / Type that IP and press Send.")).pack(padx=12, pady=8)
    ip = tk.Entry(root, width=22); ip.pack(pady=4); ip.focus()
    msg = tk.Label(root, text=""); msg.pack(pady=4)
    def go():
        try:
            send(ip.get().strip(), data)
            msg.config(text="Enviado. Mira la Wii: se actualiza y reinicia sola.\nSent. Watch the Wii.")
        except Exception as e:
            msg.config(text=f"No se pudo enviar / Could not send: {e}")
    tk.Button(root, text="Enviar / Send", command=go).pack(pady=8)
    root.mainloop()

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--ip"); a.add_argument("--dol")
    o = a.parse_args()
    data = load_dol(o.dol or bundled("boot.dol"))
    if o.ip: send(o.ip, data); print("sent", len(data), "bytes")
    else: gui(data)
