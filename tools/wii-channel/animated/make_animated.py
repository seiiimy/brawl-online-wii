"""Animated Brawl Online channel banner + icon (U8 archives for build.cjs) and an MP4 preview.
Background: starburst rays in the launcher's palette, rotating 360 degrees every 240 frames (seamless loop).
Logo: Brawl's own title/menu fonts (extracted by the Brawl Online launcher) and the Brawl Online orb, pulsing.
  py -3.12 make_animated.py BASE_WAD OUT_DIR"""
import math, random, struct, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

HERE = Path(__file__).parent
A = HERE / "assets"
sys.path.insert(0, str(HERE))
exec(open(HERE / "dump_banner.py", encoding="utf-8").read().split("if __name__")[0])

FRAMES = 240
TEAL, DEEP, BLUE = (32, 150, 120), (8, 22, 30), (28, 92, 140)

# ---------- art ----------
def rays(size, seed=3):
    rnd = random.Random(seed)
    W = size * 2
    im = Image.new("RGB", (W, W), DEEP)
    d = ImageDraw.Draw(im)
    c = W / 2
    for r in range(int(W * 0.72), 0, -6):
        t = r / (W * 0.72)
        col = tuple(int(DEEP[i] + (BLUE[i] - DEEP[i]) * (1 - t) ** 1.4) for i in range(3))
        d.ellipse((c - r, c - r, c + r, c + r), fill=col)
    n = 28
    beams = Image.new("L", (W, W), 0)
    bd = ImageDraw.Draw(beams)
    for i in range(n):
        a0 = 2 * math.pi * i / n
        a1 = a0 + 2 * math.pi / n * 0.42
        R = W
        bd.polygon([(c, c), (c + R * math.cos(a0), c + R * math.sin(a0)), (c + R * math.cos(a1), c + R * math.sin(a1))],
                   fill=70 if i % 2 else 120)
    beams = beams.filter(ImageFilter.GaussianBlur(W / 160))
    fade = Image.radial_gradient("L").resize((W, W)).point(lambda p: max(0, 255 - p))
    beams = ImageChops.multiply(beams, fade)
    im = Image.composite(Image.new("RGB", (W, W), TEAL), im, beams)
    d = ImageDraw.Draw(im)
    for _ in range(W * W // 2600):
        x, y = rnd.uniform(0, W), rnd.uniform(0, W)
        s = rnd.choice((1, 1, 2, 2, 3))
        v = rnd.randint(150, 255)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(v, v, 255))
    return im.resize((size, size), Image.LANCZOS)

def orb(px):
    src = Image.open(A / "bo-icon.png").convert("RGBA")
    m = Image.new("L", src.size, 0)
    ImageDraw.Draw(m).ellipse((150, 150, 874, 874), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(26))
    src.putalpha(ImageChops.multiply(src.getchannel("A"), m))
    return src.resize((px, px), Image.LANCZOS)

def title_text(img, xy, text, font, fill_top, fill_bot, outline=(30, 8, 20), stroke=10):
    w, h = img.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text(xy, text, font=font, fill=255, anchor="mm")
    edge = m.filter(ImageFilter.MaxFilter(stroke | 1))
    glow = edge.filter(ImageFilter.GaussianBlur(stroke))
    g = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    g.putalpha(glow.point(lambda p: int(p * 0.45)))
    img.alpha_composite(g)
    o = Image.new("RGBA", (w, h), outline + (0,)); o.putalpha(edge); img.alpha_composite(o)
    box = m.getbbox() or (0, 0, w, h)
    grad = Image.new("RGB", (w, h))
    gd = ImageDraw.Draw(grad)
    for y in range(h):
        t = 0 if box[3] == box[1] else min(1, max(0, (y - box[1]) / (box[3] - box[1])))
        k = 1 - abs(t - 0.35) * 1.3 if t < 0.5 else 0.6 + 0.4 * (t - 0.5) / 0.5
        col = tuple(int(fill_bot[i] + (fill_top[i] - fill_bot[i]) * max(0, min(1, k))) for i in range(3))
        gd.line((0, y, w, y), fill=col)
    f = Image.new("RGBA", (w, h)); f.paste(grad); f.putalpha(m)
    img.alpha_composite(f)

def logo(w, h, scale):
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    size = int(64 * scale * S)
    tf = ImageFont.truetype(str(A / "titleFont.ttf"), size)
    while tf.getlength("BRAWL ONLINE") > w * S * 0.86 and size > 8:
        size -= 2; tf = ImageFont.truetype(str(A / "titleFont.ttf"), size)
    mf = ImageFont.truetype(str(A / "menuFont.ttf"), int(26 * scale * S))
    ob = orb(int(h * 0.62 * S))
    cx = w * S // 2
    im.alpha_composite(ob, (int(cx - ob.size[0] / 2), int(h * S * 0.02)))
    title_text(im, (cx, int(h * S * 0.64)), "BRAWL ONLINE", tf, (255, 255, 255), (150, 160, 190), stroke=int(9 * scale * S))
    title_text(im, (cx, int(h * S * 0.88)), "Project+ for Wii", mf, (255, 255, 255), (190, 230, 255),
               outline=(8, 30, 40), stroke=int(5 * scale * S))
    return im.resize((w, h), Image.LANCZOS)

# ---------- GX textures ----------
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

def build(base_u8, which, out):
    fs = u8(base_u8)
    lyt_name = [k for k in fs if k.endswith(".brlyt")][0]
    lan_name = [k for k in fs if k.endswith(".brlan")][0]
    tex = sorted(k for k in fs if k.endswith(".tpl"))
    back = [k for k in tex if "Back" in k][0]
    main = [k for k in tex if "Wadder" in k][0]
    if which == "banner":
        bg_px, bg_pane, lw, lh, lscale, lt = 480, 960.0, 600, 276, 1.0, (0.0, 10.0, 0.0)
    else:
        bg_px, bg_pane, lw, lh, lscale, lt = 128, 200.0, 160, 88, 0.29, (0.0, 0.0, 0.0)
    rays_img = rays(bg_px)
    logo_img = logo(lw, lh, lscale)
    fs = dict(fs)
    fs[back] = tpl(rays_img, 4)
    fs[main] = tpl(logo_img, 5)
    ly = set_pic(fs[lyt_name], "Picture_00", (bg_pane, bg_pane))
    ly = set_pic(ly, "Picture_01", (float(lw), float(lh)), lt)
    fs[lyt_name] = ly
    pulse = 1.05 if which == "banner" else 1.06
    fs[lan_name] = brlan([
        ("Picture_00", [(5, [(0.0, 0.0, 1.5), (240.0, 360.0, 1.5)])]),
        ("Picture_01", [(6, [(0.0, 1.0, 0.0), (120.0, pulse, 0.0), (240.0, 1.0, 0.0)]),
                        (7, [(0.0, 1.0, 0.0), (120.0, pulse, 0.0), (240.0, 1.0, 0.0)])]),
    ])
    data = u8pack(fs)
    check = u8(data)
    assert set(check) == set(fs) and all(check[k] == fs[k] for k in fs)
    (out / f"{which}.u8").write_bytes(data)
    return rays_img, logo_img, (832, 456) if which == "banner" else (170, 96), bg_pane

def preview(rays_img, logo_img, view, bg_pane, path, pulse, scale_out):
    W, H = view
    frames_dir = path.parent / (path.stem + "_frames"); frames_dir.mkdir(exist_ok=True)
    big = rays_img.resize((int(bg_pane), int(bg_pane)), Image.LANCZOS)
    for f in range(0, FRAMES, 2):
        bg = big.rotate(-360.0 * f / FRAMES, resample=Image.BICUBIC)
        canvas = Image.new("RGBA", (W, H))
        canvas.paste(bg.crop(((bg.size[0] - W) // 2, (bg.size[1] - H) // 2, (bg.size[0] + W) // 2, (bg.size[1] + H) // 2)))
        k = 1 + (pulse - 1) * math.sin(math.pi * f / FRAMES * 2) ** 2 if False else 1 + (pulse - 1) * (0.5 - 0.5 * math.cos(2 * math.pi * f / FRAMES))
        lg = logo_img.resize((int(logo_img.size[0] * k), int(logo_img.size[1] * k)), Image.LANCZOS)
        canvas.alpha_composite(lg, ((W - lg.size[0]) // 2, (H - lg.size[1]) // 2 - (10 if W > 400 else 0)))
        canvas.convert("RGB").resize((int(W * scale_out), int(H * scale_out)), Image.LANCZOS).save(frames_dir / f"{f//2:04d}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "2", "-framerate", "30", "-i", str(frames_dir / "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)], check=True)

if __name__ == "__main__":
    base, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    wad = base.read_bytes()
    meta = contents(wad)[0]
    top = u8(meta[meta.find(b"U\xaa8-"):])
    for which in ("banner", "icon"):
        d = top[f"meta/{which}.bin"]
        inner = d[0x20:] if d[:4] == b"IMD5" else d
        inner = lz77(inner) if inner[:4] == b"LZ77" else inner
        r, l, view, pane = build(inner, which, out)
        preview(r, l, view, pane, out / f"{which}_preview.mp4", 1.05 if which == "banner" else 1.06, 1.0 if which == "banner" else 3.0)
        print(which, "ok")
