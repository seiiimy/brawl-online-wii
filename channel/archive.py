# Existing Wii U8 layout and animation writers from the local banner project.
import struct
FRAMES=720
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

def tpl(img, fmt):
    w, h = img.size
    assert w % 4 == 0 and h % 4 == 0
    px = img.convert("RGBA").load()
    out = bytearray()
    for by in range(0, h, 4):
        for bx in range(0, w, 4):
            for y in range(by, by + 4):
                for x in range(bx, bx + 4):
                    r, g, b, a = px[x, y]
                    if fmt == 4:      # RGB565
                        v = (r >> 3) << 11 | (g >> 2) << 5 | (b >> 3)
                    else:             # RGB5A3
                        v = (0x8000 | (r >> 3) << 10 | (g >> 3) << 5 | (b >> 3)) if a >= 224 else \
                            ((a >> 5) << 12 | (r >> 4) << 8 | (g >> 4) << 4 | (b >> 4))
                    out += struct.pack(">H", v)
    head = struct.pack(">III", 0x0020AF30, 1, 0x0C) + struct.pack(">II", 0x14, 0)
    ih = struct.pack(">HHII IIII f BBBB", h, w, fmt, 0x40, 0, 0, 1, 1, 0.0, 0, 0, 0, 0)
    blob = head + ih
    blob += bytes(0x40 - len(blob))
    return blob + out

# ---------- layout / animation ----------
def set_pic(brlyt, name, size, trans=None):
    b = bytearray(brlyt)
    off = struct.unpack_from(">H", b, 0xC)[0]
    n = struct.unpack_from(">H", b, 0xE)[0]
    for _ in range(n):
        tag = b[off:off + 4]; sz = struct.unpack_from(">I", b, off + 4)[0]
        if tag == b"pic1" and b[off + 0xC:off + 0x1C].split(b"\0")[0] == name.encode():
            if trans is not None: struct.pack_into(">fff", b, off + 0x24, *trans)
            struct.pack_into(">ff", b, off + 0x44, *size)
        off += sz
    return bytes(b)

def brlan(entries):
    """entries: [(pane, [(target, [(frame, value, slope)...])...])] -> RLAN with RLPA tags."""
    def anim(target, keys):
        return struct.pack(">BBBBHHI", 0, target, 2, 0, len(keys), 0, 0x0C) + b"".join(struct.pack(">fff", *k) for k in keys)
    blobs = []
    for pane, anims in entries:
        parts = [anim(t, k) for t, k in anims]
        hdr = 8 + 4 * len(parts)
        offs, pos = [], hdr
        for p in parts: offs.append(pos); pos += len(p)
        tag = b"RLPA" + struct.pack(">B3x", len(parts)) + b"".join(struct.pack(">I", o) for o in offs) + b"".join(parts)
        ent = pane.encode().ljust(20, b"\0") + struct.pack(">BBH", 1, 0, 0) + struct.pack(">I", 0x1C) + tag
        blobs.append(ent)
    table = 0x14
    first = table + 4 * len(blobs)
    offs, pos = [], first
    for e in blobs: offs.append(pos); pos += len(e)
    body = struct.pack(">HBBHHI", FRAMES, 1, 0, 0, len(blobs), table) + b"".join(struct.pack(">I", o) for o in offs) + b"".join(blobs)
    pai = b"pai1" + struct.pack(">I", 8 + len(body)) + body
    pai += bytes(-len(pai) % 4)
    total = 0x10 + len(pai)
    return b"RLAN" + struct.pack(">HHIHH", 0xFEFF, 0x0008, total, 0x10, 1) + pai

def u8pack(files):
    """files: {'arc/anim/x.brlan': bytes, ...} -> U8 archive with directories."""
    tree = {}
    for path, data in files.items():
        node = tree
        parts = path.split("/")
        for p in parts[:-1]: node = node.setdefault(p, {})
        node[parts[-1]] = data
    nodes, names = [], bytearray(b"\0")
    def walk(node, parent):
        for name in sorted(node, key=str.lower):
            v = node[name]
            noff = len(names); names.extend(name.encode() + b"\0")
            if isinstance(v, dict):
                idx = len(nodes); nodes.append([1, noff, parent, 0])
                walk(v, idx); nodes[idx][3] = len(nodes)
            else:
                nodes.append([0, noff, 0, v])
    nodes.append([1, 0, 0, 0])
    walk(tree, 0)
    nodes[0][3] = len(nodes)
    count = len(nodes)
    table = 12 * count + len(names)
    data_off = (0x20 + table + 31) & ~31
    blob, pos, entries = bytearray(), data_off, []
    for t, noff, a, v in nodes:
        if t == 1: entries.append(struct.pack(">I", 1 << 24 | noff) + struct.pack(">II", a, v))
        else:
            entries.append(struct.pack(">I", noff) + struct.pack(">II", pos, len(v)))
            blob += v + bytes(-len(v) % 32); pos += len(v) + (-len(v) % 32)
    header = b"U\xaa8-" + struct.pack(">III", 0x20, table, data_off) + bytes(16)
    out = header + b"".join(entries) + names
    return bytes(out + bytes(data_off - len(out)) + blob)
