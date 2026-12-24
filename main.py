#!/usr/bin/env python3
"""Draw 'The Wobbly Teapot', No. 7 -- a tea shop that is itself a teapot.

Writes a 600x800 portrait PNG.  Drawn at 3x and downscaled for smooth edges.
No network, no external assets; fonts are searched in common system places
with a Pillow fallback.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

S = 3                      # supersampling factor
W, H = 600, 800

# palette
INK = (58, 38, 52)
SKY_TOP = (126, 211, 222)
SKY_BOT = (255, 232, 196)
CORAL = (238, 96, 84)
CORAL_D = (203, 66, 62)
CREAM = (255, 244, 214)
NAVY = (38, 52, 92)
MINT = (64, 170, 146)
MINT_D = (38, 128, 110)
GOLD = (250, 184, 64)
PINK = (248, 150, 178)
PAVE = (196, 172, 158)
PAVE_D = (168, 143, 130)
LEAF = (74, 160, 92)
LEAF_D = (48, 122, 70)
GLASS = (255, 226, 150)


def font(size, bold=True):
    names = (["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf",
              "NotoSans-Bold.ttf"] if bold else
             ["DejaVuSans.ttf", "LiberationSans-Regular.ttf",
              "NotoSans-Regular.ttf"])
    roots = ["/usr/share/fonts/truetype/dejavu",
             "/usr/share/fonts/truetype/liberation",
             "/usr/share/fonts/truetype/noto",
             "/usr/share/fonts", "/usr/local/share/fonts"]
    for root in roots:
        for name in names:
            path = os.path.join(root, name)
            if os.path.exists(path):
                return ImageFont.truetype(path, size * S)
    try:
        return ImageFont.load_default(size=size * S)
    except TypeError:
        return ImageFont.load_default()


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), SKY_BOT)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def box(self, b):
        return [v * S for v in b]

    def ellipse(self, b, **kw):
        if "width" in kw:
            kw["width"] *= S
        self.d.ellipse(self.box(b), **kw)

    def rect(self, b, **kw):
        if "width" in kw:
            kw["width"] *= S
        self.d.rectangle(self.box(b), **kw)

    def rrect(self, b, r, **kw):
        if "width" in kw:
            kw["width"] *= S
        self.d.rounded_rectangle(self.box(b), radius=r * S, **kw)

    def line(self, pts, fill, width):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill,
                    width=width * S, joint="curve")

    def poly(self, pts, **kw):
        self.d.polygon([(x * S, y * S) for x, y in pts], **kw)

    def arc(self, b, a0, a1, fill, width):
        self.d.arc(self.box(b), a0, a1, fill=fill, width=width * S)

    def pieslice(self, b, a0, a1, **kw):
        self.d.pieslice(self.box(b), a0, a1, **kw)

    def text(self, cx, cy, s, size, fill, bold=True, spacing=0):
        f = font(size, bold)
        if spacing:
            widths = [self.d.textlength(ch, font=f) for ch in s]
            total = sum(widths) + spacing * S * (len(s) - 1)
            x = cx * S - total / 2
            for ch, w in zip(s, widths):
                self.d.text((x, cy * S), ch, font=f, fill=fill, anchor="lm")
                x += w + spacing * S
        else:
            self.d.text((cx * S, cy * S), s, font=f, fill=fill, anchor="mm")

    def fit_text(self, cx, cy, s, max_w, size, fill, bold=True):
        while size > 8:
            f = font(size, bold)
            if self.d.textlength(s, font=f) <= max_w * S:
                break
            size -= 1
        self.text(cx, cy, s, size, fill, bold)
        return size


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def sky(c):
    for y in range(H):
        t = y / 660
        col = lerp(SKY_TOP, SKY_BOT, min(1.0, t ** 1.2))
        c.rect([0, y, W, y + 1], fill=col)
    # sun with soft halo, top left
    for r, a in [(66, 34), (52, 52)]:
        c.ellipse([52 - r, 88 - r, 52 + r, 88 + r], fill=(255, 220, 130, a))
    c.ellipse([22, 58, 82, 118], fill=(255, 205, 84), outline=INK, width=3)
    # clouds
    for cx, cy, k in [(470, 74, 1.0), (150, 150, 0.7), (520, 168, 0.62)]:
        for dx, dy, r in [(-38, 6, 24), (0, -8, 32), (38, 6, 25), (0, 10, 30)]:
            c.ellipse([cx + (dx - r) * k, cy + (dy - r * 0.62) * k,
                       cx + (dx + r) * k, cy + (dy + r * 0.62) * k],
                      fill=(255, 252, 246, 235))
    # little birds
    for cx, cy in [(408, 128), (446, 106), (96, 196)]:
        c.arc([cx - 13, cy - 8, cx, cy + 8], 200, 340, INK, 3)
        c.arc([cx, cy - 8, cx + 13, cy + 8], 200, 340, INK, 3)


def pavement(c):
    c.rect([0, 648, W, H], fill=PAVE)
    c.rect([0, 648, W, 660], fill=PAVE_D)
    # cobble rows, widening toward the viewer
    rows = [(676, 46), (706, 58), (742, 74), (786, 96)]
    for i, (y, step) in enumerate(rows):
        c.line([(0, y), (W, y)], PAVE_D, 3)
        off = (step // 2) if i % 2 else 0
        for x in range(-step + off, W + step, step):
            c.line([(x, y), (x - 8, y + 30)], PAVE_D, 3)
    # warm pool of light in front of the shop, feathered in steps
    for i in range(6, 0, -1):
        c.ellipse([300 - 32 * i, 713 - 9 * i, 300 + 32 * i, 713 + 9 * i],
                   fill=(255, 226, 160, 26))
    # stepping stones up to the door
    for cy, rx in [(692, 52), (726, 64), (766, 78)]:
        c.ellipse([300 - rx, cy - 13, 300 + rx, cy + 13],
                  fill=(214, 194, 178), outline=PAVE_D, width=3)


def steam(c):
    for cx, top, ph in [(268, 66, 0.0), (306, 44, 1.6), (342, 72, 3.1)]:
        pts = []
        for i in range(41):
            t = i / 40
            pts.append((cx + 17 * math.sin(ph + t * 5.2) * (0.4 + t),
                        150 - t * (150 - top)))
        for r, col in [(8, (255, 255, 255, 105)), (5, (255, 255, 255, 225))]:
            for x, y in pts:
                c.ellipse([x - r, y - r, x + r, y + r], fill=col)


def teapot_body(c):
    # handle first (body covers its inner edge), ink underlay = outline
    c.arc([430, 314, 576, 566], -86, 94, INK, 46)
    c.arc([430, 314, 576, 566], -86, 94, CORAL, 34)
    c.arc([430, 314, 576, 566], -60, 30, (255, 150, 132), 10)
    # spout: tapered chain of circles sweeping up to the left
    pts = []
    for i in range(31):
        t = i / 30
        x = 132 - 88 * t + 14 * math.sin(t * math.pi)
        y = 452 - 128 * (t ** 1.25)
        pts.append((x, y, 46 - 27 * t))
    for x, y, r in pts:                    # ink underlay gives the outline
        c.ellipse([x - r - 3, y - r - 3, x + r + 3, y + r + 3], fill=INK)
    for x, y, r in pts:
        c.ellipse([x - r, y - r, x + r, y + r], fill=CORAL)
    for x, y, r in pts[2:20:7]:
        c.ellipse([x - 8, y - 8, x + 8, y + 8], fill=CREAM + (150,))
    # spout mouth
    c.ellipse([24, 300, 74, 336], fill=NAVY, outline=INK, width=4)
    c.ellipse([33, 307, 65, 329], fill=(24, 32, 60))
    # body
    c.ellipse([92, 248, 508, 652], fill=CORAL, outline=INK, width=5)
    # polka dots clipped to the body
    mask = Image.new("L", (W * S, H * S), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([92 * S, 248 * S, 508 * S, 652 * S], fill=255)
    dots = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    for row, y in enumerate(range(286, 640, 56)):
        for x in range(118 + (28 if row % 2 else 0), 500, 56):
            r = 11 * S
            dd.ellipse([x * S - r, y * S - r, x * S + r, y * S + r],
                       fill=CREAM + (150,))
    c.img.paste(Image.composite(dots, Image.new("RGBA", dots.size), mask),
                (0, 0), Image.composite(dots, Image.new("RGBA", dots.size),
                                         mask))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    c.ellipse([92, 248, 508, 652], outline=INK, width=5)
    # glossy highlight
    c.arc([126, 282, 330, 560], 118, 196, (255, 255, 255, 130), 16)
    # base plinth the pot stands on
    c.ellipse([150, 622, 450, 672], fill=NAVY, outline=INK, width=4)
    c.ellipse([176, 630, 424, 660], fill=(58, 74, 122))


def lid(c):
    c.pieslice([196, 196, 404, 320], 180, 360, fill=MINT, outline=INK, width=5)
    c.rect([196, 252, 404, 266], fill=MINT_D)
    c.line([(196, 258), (404, 258)], INK, 4)
    for x in (238, 270, 330, 362):         # lid ribs following the dome
        c.line([(x, 262), (300 + (x - 300) * 0.72, 216)], MINT_D, 5)
    c.ellipse([272, 158, 328, 214], fill=GOLD, outline=INK, width=5)
    c.ellipse([288, 168, 308, 188], fill=(255, 226, 150))


def sign(c):
    c.rrect([112, 292, 488, 392], 26, fill=NAVY, outline=CREAM, width=5)
    c.rrect([124, 304, 476, 380], 18, outline=GOLD, width=3)
    c.fit_text(300, 330, "THE WOBBLY TEAPOT", 336, 40, CREAM)
    c.text(300, 364, "TEA  ·  CAKE  ·  COCOA", 19, GOLD, spacing=1)
    for x in (140, 460):                   # hanging bolts
        c.ellipse([x - 6, 306, x + 6, 318], fill=GOLD, outline=INK, width=2)


def window(c, cx, cy):
    c.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], fill=CREAM,
              outline=INK, width=5)
    c.ellipse([cx - 42, cy - 42, cx + 42, cy + 42], fill=GLASS,
              outline=NAVY, width=3)
    # slim curtain swags tucked into the top corners
    c.pieslice([cx - 44, cy - 44, cx + 6, cy + 6], 180, 270, fill=PINK)
    c.pieslice([cx - 6, cy - 44, cx + 44, cy + 6], 270, 360, fill=PINK)
    c.line([(cx - 42, cy - 18), (cx + 42, cy - 18)], NAVY, 3)
    # a generous cake on a stand inside, big enough to read
    c.line([(cx - 28, cy + 32), (cx + 28, cy + 32)], NAVY, 5)
    c.line([(cx, cy + 32), (cx, cy + 41)], NAVY, 5)
    c.rrect([cx - 26, cy + 6, cx + 26, cy + 32], 5, fill=(255, 250, 240),
            outline=INK, width=3)
    c.rect([cx - 26, cy + 17, cx + 26, cy + 23], fill=(244, 180, 120))
    for dx in (-17, 0, 17):
        c.ellipse([cx + dx - 10, cy - 6, cx + dx + 10, cy + 12], fill=PINK,
                  outline=INK, width=2)
    c.ellipse([cx - 7, cy - 17, cx + 7, cy - 3], fill=CORAL_D,
              outline=INK, width=2)
    c.line([(cx, cy - 16), (cx + 5, cy - 23)], LEAF_D, 3)
    # flower box
    c.rrect([cx - 46, cy + 48, cx + 46, cy + 70], 7, fill=MINT_D,
            outline=INK, width=3)
    for i, dx in enumerate(range(-34, 40, 17)):
        col = [PINK, GOLD, (255, 250, 240), CORAL][i % 4]
        c.ellipse([cx + dx - 9, cy + 36, cx + dx + 9, cy + 54], fill=LEAF)
        c.ellipse([cx + dx - 6, cy + 33, cx + dx + 6, cy + 45], fill=col,
                  outline=INK, width=2)


def door(c):
    # two warm lanterns flanking the door
    for cx in (228, 372):
        c.line([(cx, 452), (cx, 466)], INK, 4)
        c.poly([(cx - 13, 466), (cx + 13, 466), (cx + 8, 456), (cx - 8, 456)],
               fill=NAVY, outline=INK)
        c.rrect([cx - 11, 466, cx + 11, 496], 5, fill=(255, 214, 110),
                outline=INK, width=3)
        c.ellipse([cx - 5, 474, cx + 5, 490], fill=(255, 240, 190))
    # arched door
    c.pieslice([248, 462, 352, 566], 180, 360, fill=MINT, outline=INK, width=5)
    c.rect([248, 514, 352, 648], fill=MINT)
    c.line([(248, 514), (248, 648)], INK, 5)
    c.line([(352, 514), (352, 648)], INK, 5)
    c.line([(248, 648), (352, 648)], INK, 5)
    for x in (274, 300, 326):              # door planks
        c.line([(x, 492), (x, 644)], MINT_D, 3)
    # number plaque, big and clear at the door
    c.ellipse([268, 478, 332, 542], fill=CREAM, outline=NAVY, width=6)
    c.text(300, 512, "7", 46, NAVY)
    # handle + letterbox
    c.ellipse([330, 572, 346, 588], fill=GOLD, outline=INK, width=3)
    c.rrect([272, 606, 328, 624], 5, fill=GOLD, outline=INK, width=3)
    # step
    c.rrect([232, 646, 368, 668], 8, fill=(150, 128, 116), outline=INK, width=4)


def planters(c):
    for cx in (128, 472):
        c.poly([(cx - 34, 618), (cx + 34, 618), (cx + 25, 664),
                (cx - 25, 664)], fill=(196, 102, 66), outline=INK)
        c.rect([cx - 38, 606, cx + 38, 622], fill=(214, 122, 80),
               outline=INK, width=3)
        for dx, dy, r in [(-24, -6, 20), (0, -20, 25), (24, -6, 20),
                          (-12, -26, 18), (14, -28, 18)]:
            c.ellipse([cx + dx - r, 606 + dy - r, cx + dx + r, 606 + dy + r],
                      fill=LEAF if (dx + dy) % 2 else LEAF_D)
        for i, (dx, dy) in enumerate([(-26, -18), (-4, -38), (20, -24),
                                       (6, -12), (-16, -34)]):
            col = [PINK, GOLD, CORAL, (255, 250, 240), PINK][i]
            for a in range(5):
                px = cx + dx + 7 * math.cos(a * 1.257)
                py = 606 + dy + 7 * math.sin(a * 1.257)
                c.ellipse([px - 6, py - 6, px + 6, py + 6], fill=col)
            c.ellipse([cx + dx - 4, 602 + dy, cx + dx + 4, 610 + dy],
                      fill=GOLD, outline=INK, width=1)


def bunting(c):
    pts = []
    for i in range(41):
        t = i / 40
        pts.append((70 + 460 * t, 402 + 34 * math.sin(t * math.pi)))
    c.line(pts, INK, 3)
    cols = [CORAL, GOLD, MINT, PINK, NAVY]
    for i in range(11):
        t = (i + 0.5) / 11
        x = 70 + 460 * t
        y = 402 + 34 * math.sin(t * math.pi)
        c.poly([(x - 15, y), (x + 15, y), (x, y + 30)], fill=cols[i % 5],
               outline=INK)


def draw():
    c = Canvas()
    sky(c)
    steam(c)
    pavement(c)
    teapot_body(c)
    lid(c)
    sign(c)
    window(c, 176, 508)
    window(c, 424, 508)
    door(c)
    planters(c)
    bunting(c)
    return c.img.resize((W, H), Image.LANCZOS)


def main(argv):
    out = argv[1] if len(argv) > 1 else "/output/entry.png"
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    img = draw()
    img.save(out, "PNG", optimize=True)
    try:
        os.chmod(out, 0o644)
    except OSError:
        pass
    print(f"wrote {out} {img.width}x{img.height} "
          f"{os.path.getsize(out)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
