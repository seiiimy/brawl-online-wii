"""Brawl Online P+ for Wii channel art: 242x142 banner and 98x58 icon (drawn at 4x, then reduced)."""
import math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

HERE = Path(__file__).parent
FONTS = Path(r"C:\Windows\Fonts")
SERIF = str(FONTS / "timesbd.ttf")
SANS = str(FONTS / "ariblk.ttf")


def ball(size):
    src = Image.open(HERE / "bo-icon.png").convert("RGBA")
    # Keep the orb and its glow, drop the yellow square around it.
    mask = Image.new("L", src.size, 0)
    ImageDraw.Draw(mask).ellipse((150, 150, 874, 874), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(26))
    src.putalpha(ImageChops.multiply(src.getchannel("A"), mask))
    return src.resize((size, size), Image.LANCZOS)


def background(w, h, seed):
    rnd = random.Random(seed)
    im = Image.new("RGB", (w, h), (6, 6, 14))
    d = ImageDraw.Draw(im)
    cx, cy = w * 0.5, h * 0.45
    for r in range(int(max(w, h) * 0.75), 0, -4):
        t = r / (max(w, h) * 0.75)
        c = int(48 * (1 - t) ** 1.6)
        d.ellipse((cx - r, cy - r * 0.7, cx + r, cy + r * 0.7), fill=(c // 2 + 6, c // 2 + 6, c + 14))
    rays = Image.new("L", (w, h), 0)
    rd = ImageDraw.Draw(rays)
    for _ in range(46):
        a = rnd.uniform(0, 2 * math.pi)
        L = max(w, h)
        rd.line((cx, cy, cx + math.cos(a) * L, cy + math.sin(a) * L), fill=rnd.randint(10, 30), width=rnd.randint(2, 6))
    rays = rays.filter(ImageFilter.GaussianBlur(3))
    im = Image.composite(Image.new("RGB", (w, h), (120, 130, 190)), im, rays)
    d = ImageDraw.Draw(im)
    for _ in range(int(w * h / 900)):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        s = rnd.choice((1, 1, 1, 2, 2, 3))
        v = rnd.randint(110, 255)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(v, v, min(255, v + 20)))
    return im.convert("RGBA")


def silver_text(img, xy, text, font, anchor="mm"):
    w, h = img.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text(xy, text, font=font, fill=255, anchor=anchor)
    grad = Image.new("RGB", (w, h))
    gd = ImageDraw.Draw(grad)
    bbox = m.getbbox() or (0, 0, w, h)
    top, bot = bbox[1], bbox[3]
    for y in range(h):
        t = 0 if bot == top else min(1, max(0, (y - top) / (bot - top)))
        v = int(250 - 120 * abs(t - 0.45) * 2) if t < 0.55 else int(150 + 90 * (t - 0.55) / 0.45)
        gd.line((0, y, w, y), fill=(v, v, min(255, v + 12)))
    edge = m.filter(ImageFilter.MaxFilter(9))
    shadow = edge.filter(ImageFilter.GaussianBlur(6))
    img.alpha_composite(Image.new("RGBA", (w, h), (0, 0, 0, 255)), (0, 0)) if False else None
    dark = Image.new("RGBA", (w, h), (20, 10, 30, 0))
    dark.putalpha(shadow.point(lambda p: int(p * 0.9)))
    img.alpha_composite(dark)
    outline = Image.new("RGBA", (w, h), (90, 30, 60, 0))
    outline.putalpha(edge)
    img.alpha_composite(outline)
    face = Image.new("RGBA", (w, h))
    face.paste(grad, (0, 0))
    face.putalpha(m)
    img.alpha_composite(face)


def white_text(img, xy, text, font, glow=10, anchor="mm"):
    w, h = img.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text(xy, text, font=font, fill=255, anchor=anchor)
    g = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(glow))
    gl = Image.new("RGBA", (w, h), (150, 200, 255, 0))
    gl.putalpha(g.point(lambda p: int(p * 0.8)))
    img.alpha_composite(gl)
    face = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    face.putalpha(m)
    img.alpha_composite(face)


def banner():
    W, H = 242 * 4, 142 * 4
    im = background(W, H, 7)
    b = ball(300)
    im.alpha_composite(b, (18, (H - 300) // 2 - 14))
    tx = 300 + (W - 300) // 2 - 4
    silver_text(im, (tx, 175), "BRAWL", ImageFont.truetype(SERIF, 132))
    silver_text(im, (tx, 300), "ONLINE", ImageFont.truetype(SERIF, 124))
    white_text(im, (tx, 432), "Project+ for Wii", ImageFont.truetype(SANS, 62))
    return im.resize((242, 142), Image.LANCZOS)


def icon():
    W, H = 98 * 8, 58 * 8
    im = background(W, H, 11)
    b = ball(330)
    im.alpha_composite(b, (-6, (H - 330) // 2))
    tx = 330 + (W - 330) // 2 - 10
    silver_text(im, (tx, 120), "BRAWL", ImageFont.truetype(SERIF, 112))
    silver_text(im, (tx, 228), "ONLINE", ImageFont.truetype(SERIF, 100))
    white_text(im, (tx, 352), "P+ Wii", ImageFont.truetype(SANS, 84), glow=12)
    return im.resize((98, 58), Image.LANCZOS)


if __name__ == "__main__":
    out = Path(__import__("sys").argv[1])
    banner().convert("RGBA").save(out / "242.png")
    icon().convert("RGBA").save(out / "98.png")
    big = Image.new("RGBA", (242 * 3 + 20 + 98 * 3, 142 * 3), (0, 0, 0, 255))
    big.paste(Image.open(out / "242.png").resize((726, 426), Image.NEAREST), (0, 0))
    big.paste(Image.open(out / "98.png").resize((294, 174), Image.NEAREST), (746, 0))
    big.save(out / "preview.png")
