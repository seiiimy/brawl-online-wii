"""Receive numeric game progress only on the paired PC. Never send to the Wii."""
import datetime
import hmac
import json
import os
from pathlib import Path
import socket
import struct
import threading
import time
import console_check
import snapshots
from volumes import verify_volume

PORT = 43282
EVENT = struct.Struct(">4s16s11I")
SCREENS = ("Loading", "Menus", "Character select", "Room", "Online", "Match", "Offline", "Other")
LIMIT = 1024 * 1024

def tag(key):
    return hmac.digest(key, b"Brawl Wii live log v1", "sha256")[:16]

def configure(root, expected, ip, key, enabled):
    root = Path(root).resolve(strict=True)
    verify_volume(root, expected)
    if not console_check.local(ip) or len(key) != 32:
        raise ValueError("Use the paired PC on a private network.")
    folder = root
    for name in ("Project+", "pf", "plugins"):
        folder /= name
        if not folder.exists() and not enabled:
            return
        snapshots.check_path(folder)
        if not folder.is_dir():
            raise ValueError("Install Project+ before enabling live logs.")
    path = folder / "bo-live.bin"
    marker = tag(key)
    if path.exists():
        snapshots.check_path(path)
        with path.open("rb") as f:
            old = f.read(25)
        if len(old)!=24 or old[:4]!=b"BLC1" or old[8:]!=marker:
            raise ValueError("Different live log pairing found. Existing file kept.")
    elif not enabled:
        return
    verify_volume(root, expected)
    if enabled:
        console_check.atomic(path, b"BLC1"+socket.inet_aton(ip)+marker)
    else:
        path.unlink()

class Receiver:
    def __init__(self, ip, key, base, *, test=False):
        if not (console_check.local(ip) or test and ip=="127.0.0.1"):
            raise ValueError("Use a private network.")
        self.base = Path(base)
        self.base.mkdir(parents=True,exist_ok=True)
        self.path = self.base/"live.jsonl"
        self.marker = tag(key)
        self.latest = None
        self.error = False
        self.sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        try:
            self.sock.bind((ip,PORT))
            self.sock.settimeout(.5)
        except OSError:
            self.sock.close()
            raise
        self.stop = threading.Event()
        self.test = test
        self.thread = threading.Thread(target=self.receive,daemon=True)
        self.thread.start()

    def close(self):
        self.stop.set()
        self.sock.close()
        self.thread.join(timeout=1)

    def receive(self):
        last = 0
        while not self.stop.is_set():
            try:
                raw,(ip,_) = self.sock.recvfrom(256)
            except socket.timeout:
                continue
            except OSError:
                if self.stop.is_set(): return
                continue
            if len(raw)!=EVENT.size or not (console_check.local(ip) or self.test and ip=="127.0.0.1"):
                continue
            magic,marker,session,seq,ms,frames,screen,ticket,room,flags,fixes,failures,auth = EVENT.unpack(raw)
            now = time.monotonic()
            if (magic!=b"BLG1" or not hmac.compare_digest(marker,self.marker) or not seq
                    or screen>=len(SCREENS) or ticket>17 or room>4 or flags>7 or auth>17):
                continue
            if self.latest and self.latest[1]["session"]==session and seq<=self.latest[1]["sequence"]:
                continue
            if now-last<.025: continue
            last = now
            data = dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),session=session,
                        sequence=seq,ms=ms,frames=frames,screen=SCREENS[screen],ticket=ticket,
                        room=room,connected=bool(flags&1),in_room=bool(flags&2),closing=bool(flags&4),
                        corrections=fixes,failures=failures,auth=auth)
            try:
                if self.path.exists() and self.path.stat().st_size>=LIMIT:
                    os.replace(self.path,self.base/"live-previous.jsonl")
                with self.path.open("a",encoding="utf8") as f:
                    f.write(json.dumps(data,separators=(",",":"))+"\n")
                self.latest = (now,data)
                self.error = False
            except OSError:
                self.error = True
