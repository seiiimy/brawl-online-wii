"""Dump the base WAD's opening.bnr: U8 archives (banner.bin, icon.bin, sound.bin), their files,
brlyt panes and brlan animation tags. Read-only."""
import struct, sys, hashlib
from pathlib import Path
from Crypto.Cipher import AES

COMMON = bytes.fromhex("ebe42a225e8593e448d9c5457381aaf7")
al = lambda n: (n + 63) & ~63

def contents(wad):
    hs, kind, cert, _, tik, tmd, data, foot = struct.unpack_from(">8I", wad)
    p = al(hs); p += al(cert); tp = p; p += al(tik); mp = p; p += al(tmd); dp = p
    ticket = wad[tp:tp + tik]; tm = wad[mp:mp + tmd]
    tid = ticket[0x1DC:0x1E4]
    tkey = AES.new(COMMON, AES.MODE_CBC, tid + bytes(8)).decrypt(ticket[0x1BF:0x1CF])
    n = struct.unpack_from(">H", tm, 0x1DE)[0]
    out = []
    for i in range(n):
        rec = tm[0x1E4 + 36 * i:0x1E4 + 36 * (i + 1)]
        cid, idx, typ, size = struct.unpack_from(">IHHQ", rec)
        enc = wad[dp:dp + al(size)]; dp += al(size)
        iv = struct.pack(">H", idx) + bytes(14)
        out.append(AES.new(tkey, AES.MODE_CBC, iv).decrypt(enc)[:size])
    return out

def lz77(d):
    if d[:4] == b"LZ77": d = d[4:]
    assert d[0] == 0x10
    size = d[1] | d[2] << 8 | d[3] << 16
    out = bytearray(); i = 4
    while len(out) < size:
        flags = d[i]; i += 1
        for b in range(8):
            if len(out) >= size: break
            if flags & (0x80 >> b):
                v = d[i] << 8 | d[i + 1]; i += 2
                n = (v >> 12) + 3; disp = (v & 0xFFF) + 1
                for _ in range(n): out.append(out[-disp])
            else:
                out.append(d[i]); i += 1
    return bytes(out)

def u8(d):
    assert d[:4] == b"U\xaa8-", d[:4]
    root, hdr, data_off = struct.unpack_from(">III", d, 4)
    total = struct.unpack_from(">I", d, root + 8)[0]
    names = root + total * 12
    files = {}; stack = []
    path = []
    ends = []
    for i in range(1, total):
        while ends and i >= ends[-1]: ends.pop(); path.pop()
        t = d[root + 12 * i]; noff = int.from_bytes(d[root + 12 * i + 1:root + 12 * i + 4], "big")
        a, b = struct.unpack_from(">II", d, root + 12 * i + 4)
        nm = d[names + noff:d.index(b"\0", names + noff)].decode()
        if t == 1: path.append(nm); ends.append(b)
        else: files["/".join(path + [nm])] = d[a:a + b]
    return files

def sections(d, head):
    off = struct.unpack_from(">H", d, 0xC)[0]; n = struct.unpack_from(">H", d, 0xE)[0]
    out = []
    for _ in range(n):
        tag = d[off:off + 4]; size = struct.unpack_from(">I", d, off + 4)[0]
        out.append((tag.decode(errors="replace"), d[off:off + size])); off += size
    return out

if __name__ == "__main__":
    wad = Path(sys.argv[1]).read_bytes()
    meta = contents(wad)[0]
    imet = meta.find(b"IMET")
    arc = u8(meta[imet + 0x5C - 0x40 + 0x40 - 0x40:]) if False else None
    start = meta.find(b"U\xaa8-")
    top = u8(meta[start:])
    for name, data in top.items():
        print("TOP", name, len(data))
        inner = data[0x20:] if data[:4] == b"IMD5" else data
        inner = lz77(inner) if inner[:4] == b"LZ77" else inner
        if inner[:4] != b"U\xaa8-": continue
        for fn, fd in u8(inner).items():
            line = f"   {name}:{fn} {len(fd)}"
            if fn.endswith((".brlyt", ".brlan")):
                secs = sections(fd, 0)
                line += "  " + " ".join(f"{t}" for t, _ in secs)
                if fn.endswith(".brlyt"):
                    panes = [s[1][0xC:0x1C].split(b"\0")[0].decode(errors="replace") for s in secs if s[0] in ("pan1", "pic1", "txt1", "wnd1", "bnd1")]
                    line += "\n      panes: " + ", ".join(panes)
                else:
                    pai = [s for s in secs if s[0] == "pai1"]
                    if pai:
                        p = pai[0][1]; frames, loop, _, ntex, nent = struct.unpack_from(">HBBHH", p, 8)
                        line += f"\n      frames={frames} loop={loop} textures={ntex} entries={nent}"
                        eoff = struct.unpack_from(">I", p, 0x10)[0]
                        for k in range(nent):
                            o = struct.unpack_from(">I", p, eoff + 4 * k)[0]
                            nm = p[o:o + 20].split(b"\0")[0].decode(errors="replace")
                            ntag = p[o + 20]
                            tags = []
                            for t in range(ntag):
                                to = o + struct.unpack_from(">I", p, o + 24 + 4 * t)[0]
                                tags.append(p[to:to + 4].decode())
                            line += f"\n        {nm}: {tags}"
            print(line)
