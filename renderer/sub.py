"""Subscribe card: a small pill at the bottom, then at T_SUB it grows and a pointer
clicks like -> subscribe -> bell. draw_subscribe(cv, t, T_SUB) paints into a float RGB array."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

MINI_CY, SUB_CY = 1770, 1735
W = 1080
XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
GREY, RED, BLUE, DARK = (150, 150, 158), (220, 20, 40), (30, 64, 200), (28, 28, 34)
_fonts = {}


def _f(s):
    if s not in _fonts:
        _fonts[s] = ImageFont.truetype(XB, s)
    return _fonts[s]


def _ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def _thumb(d, cx, cy, s, col):
    # cuff + palm + raised thumb
    d.rounded_rectangle([cx - 0.62 * s, cy - 0.15 * s, cx - 0.36 * s, cy + 0.62 * s], int(0.06 * s), fill=col)
    d.rounded_rectangle([cx - 0.30 * s, cy - 0.15 * s, cx + 0.52 * s, cy + 0.62 * s], int(0.14 * s), fill=col)
    d.rounded_rectangle([cx - 0.22 * s, cy - 0.78 * s, cx + 0.06 * s, cy + 0.0 * s], int(0.13 * s), fill=col)
    for k in range(3):  # finger grooves
        y = cy + (0.10 + 0.17 * k) * s
        d.line([cx + 0.18 * s, y, cx + 0.52 * s, y], fill=(255, 255, 255), width=max(2, int(0.05 * s)))


def _bell(d, cx, cy, s, col, swing=0.0):
    ang = swing
    pts = []
    for i in range(0, 181, 10):
        a = math.radians(180 + i)
        pts.append((cx + 0.42 * s * math.cos(a), cy - 0.05 * s + 0.55 * s * math.sin(a)))
    pts += [(cx + 0.58 * s, cy + 0.45 * s), (cx - 0.58 * s, cy + 0.45 * s)]
    if abs(ang) > 1e-3:
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]
    d.polygon(pts, fill=col)
    d.ellipse([cx - 0.13 * s, cy + 0.42 * s, cx + 0.13 * s, cy + 0.68 * s], fill=col)
    d.ellipse([cx - 0.08 * s, cy - 0.72 * s, cx + 0.08 * s, cy - 0.56 * s], fill=col)


def _pointer(d, x, y, s):
    # white pointing hand, fingertip at (x, y)
    o = (0, 0, 0)
    d.rounded_rectangle([x - 0.13 * s, y, x + 0.13 * s, y + 0.75 * s], int(0.13 * s), fill="white", outline=o, width=4)
    for k, h in enumerate((0.55, 0.62, 0.68)):
        fx = x + 0.13 * s + k * 0.22 * s
        d.rounded_rectangle([fx, y + h * s - 0.1 * s, fx + 0.22 * s, y + 1.05 * s], int(0.11 * s), fill="white", outline=o, width=4)
    d.rounded_rectangle([x - 0.30 * s, y + 0.70 * s, x + 0.80 * s, y + 1.45 * s], int(0.25 * s), fill="white", outline=o, width=4)
    d.rounded_rectangle([x - 0.13 * s, y + 0.62 * s, x + 0.12 * s, y + 0.95 * s], 6, fill="white")


def draw_subscribe(cv, t, T_SUB):
    big = _ease((t - T_SUB) / 0.35) if t >= T_SUB else 0.0
    cy = MINI_CY + (SUB_CY - MINI_CY) * big
    pw = 660 + 220 * big
    ph = 150 + 30 * big
    sc = ph / 150.0
    x0, y0, x1, y1 = W / 2 - pw / 2, cy - ph / 2, W / 2 + pw / 2, cy + ph / 2
    pad = 40
    ov = Image.new("RGBA", (int(pw + 2 * pad), int(ph + 2 * pad)), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    ox, oy = x0 - pad, y0 - pad
    L = lambda x, y: (x - ox, y - oy)
    d.rounded_rectangle([L(x0 + 4, y0 + 10), L(x1 + 4, y1 + 10)], int(ph / 2), fill=(0, 0, 0, 40))
    d.rounded_rectangle([L(x0, y0), L(x1, y1)], int(ph / 2), fill=(255, 255, 255, 255), outline=(240, 200, 205, 255), width=5)

    rel = t - T_SUB
    liked = t >= T_SUB and rel >= 0.95
    subbed = t >= T_SUB and rel >= 1.75
    belled = t >= T_SUB and rel >= 2.6
    tx, bx = x0 + 0.17 * pw, x1 - 0.15 * pw
    _thumb(d, *L(tx, cy), 52 * sc, BLUE if liked else GREY)
    sw = 0.25 * math.sin((rel - 2.6) * 18) * max(0, 1 - (rel - 2.6) / 0.8) if belled else 0.0
    _bell(d, *L(bx, cy), 50 * sc, DARK if belled else GREY, sw)
    bw, bh = 270 * sc * (1.0 if not subbed else 1.0), 66 * sc
    bcx = W / 2 + 15 * sc
    d.rounded_rectangle([L(bcx - bw / 2, cy - bh / 2), L(bcx + bw / 2, cy + bh / 2)], int(bh / 2),
                        fill=(225, 226, 232) if subbed else RED)
    d.text(L(bcx, cy), "SUBSCRIBED" if subbed else "SUBSCRIBE", font=_f(int(30 * sc)),
           fill=(110, 110, 120) if subbed else (255, 255, 255), anchor="mm")

    if t >= T_SUB:
        # click ripples
        for tc, px in ((0.95, tx), (1.75, bcx), (2.6, bx)):
            r = rel - tc
            if 0 <= r <= 0.45:
                rr = 30 + 120 * r
                d.ellipse([L(px - rr, cy - rr), L(px + rr, cy + rr)], outline=(140, 150, 220, int(255 * (1 - r / 0.45))), width=5)
        # confetti on subscribe
        r = rel - 1.75
        if 0 <= r <= 0.9:
            rng = np.random.default_rng(3)
            cols = [(239, 68, 68), (34, 197, 94), (59, 130, 246), (245, 158, 11), (168, 85, 247)]
            for i in range(26):
                ang = rng.uniform(math.pi * 1.1, math.pi * 1.9)
                v = rng.uniform(120, 260)
                px = bcx + math.cos(ang) * v * r
                py = cy - 20 + math.sin(ang) * v * r + 260 * r * r
                c = cols[i % 5]
                d.rectangle([L(px - 7, py - 5), L(px + 7, py + 5)], fill=c + (int(255 * (1 - r / 0.9)),))

    im = cv
    im.paste(ov, (int(round(ox)), int(round(oy))), ov)
    if t >= T_SUB:
        # pointer path: off-screen -> thumb -> subscribe -> bell
        keys = [(0.35, (W + 120, cy + 260)), (0.9, (tx, cy + 5)), (1.7, (bcx, cy + 5)), (2.55, (bx, cy + 5)), (99, (bx, cy + 5))]
        p = keys[0][1]
        for (ta, pa), (tb, pb) in zip(keys, keys[1:]):
            if ta <= rel <= tb:
                u = _ease((rel - ta) / max(0.4, (tb - ta) * 0.7))
                p = (pa[0] + (pb[0] - pa[0]) * u, pa[1] + (pb[1] - pa[1]) * u)
                break
            if rel > tb:
                p = pb
        if rel >= 0.35:
            pd_ = ImageDraw.Draw(im, "RGBA")
            press = any(0 <= rel - tc <= 0.12 for tc in (0.95, 1.75, 2.6))
            _pointer(pd_, p[0], p[1] + (6 if press else 0), 62)

