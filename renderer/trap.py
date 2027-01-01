"""Trap-question Short renderer (new clean format).
Usage: python3 trap.py cfg.py out.mp4 [preview]
Config defines: AUDIO, Q (question str), OPTS [(text, correct_bool)], LINES [(t_start, text, color)],
RING (t, substring of Q to circle), REVEAL_T (time correct option turns green), END_T, TAIL.
"""
import sys, math, subprocess, runpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = "/home/claude/trap/assets/fonts/"
W, H, FPS = 1080, 1920, 60
BG = (255, 255, 255)
INK = (28, 28, 34)
GREEN = (22, 163, 74)
RED = (220, 38, 38)
BLUE = (37, 99, 235)
GREY = (150, 150, 158)
YEL = (253, 224, 71)

cfg = runpy.run_path(sys.argv[1])
OUT = sys.argv[2]
PREVIEW = sys.argv[3] if len(sys.argv) > 3 else False

def F(size, f="kalam-700.ttf"):
    return ImageFont.truetype(FD + f, size)

FQ = F(cfg.get("QSIZE", 250))
while FQ.getlength(cfg["Q"]) > 960: FQ = F(FQ.size - 6)
FO = F(130)
FL = F(cfg.get("LSIZE", 118))
FS = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 34)

def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3

def pop(x):  # overshoot scale 0->1
    x = max(0.0, min(1.0, x))
    return 1 + 0.18 * math.sin(math.pi * x) if x < 1 else 1.0

# ---------- static layers ----------
paper = Image.open("/home/claude/trap/assets/board.png").convert("RGB") if cfg.get("HAND") == "old" else Image.new("RGB", (W, H), BG)
pd = ImageDraw.Draw(paper)
if cfg.get("HEADER"):
    NAVY, GOLD = (16, 24, 58), (253, 200, 78)
    FH1 = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 58)
    FH2 = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 36)
    h1, h2 = cfg["HEADER"]
    while FH1.getlength(h1) > 860: FH1 = ImageFont.truetype(FH1.path, FH1.size - 2)
    # header card near the top
    shd = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shd).rounded_rectangle([50, 72, W - 50, 252], 36, fill=(10, 20, 50, 70))
    paper.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), shd.filter(ImageFilter.GaussianBlur(14)).split()[3])
    pd.rounded_rectangle([50, 60, W - 50, 240], 36, fill=NAVY)
    pd.rounded_rectangle([50, 60, 70, 240], 10, fill=GOLD)
    pd.text((W // 2 + 10, 122), h1, font=FH1, fill=(255, 255, 255), anchor="mm")
    pd.text((W // 2 + 10, 190), h2, font=FH2, fill=GOLD, anchor="mm")
    # footer strip at the very bottom
    pd.rectangle([0, H - 62, W, H], fill=NAVY)
    FF = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 30)
    pd.text((W // 2, H - 31), cfg.get("FOOTER", "@GCSEVisualMaths  ·  a new maths trap every day"), font=FF, fill=(225, 230, 245), anchor="mm")
else:
    pd.text((W // 2, H - 70), "GCSEVisualMaths", font=FS, fill=(185, 180, 170), anchor="mm")

QY = cfg.get("QY", 470)
q = cfg["Q"]
qw = FQ.getlength(q)
qx = (W - qw) / 2

from fontTools.ttLib import TTFont as _T0
_K0 = set(_T0(FD + "kalam-700.ttf").getBestCmap())
_QFB = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(FQ.size * 0.82))
class _QL:  # measure the question with the same fallback glyphs it is drawn with
    def __init__(s, f): s.f = f
    def getlength(s, x): return sum((s.f if ord(c) in _K0 else _QFB).getlength(c) for c in x) if any(ord(c) not in _K0 for c in x) else s.f.getlength(x)
    def __getattr__(s, n): return getattr(s.f, n)
FQL = _QL(FQ); qw = FQL.getlength(q); qx = (W - qw) / 2

def sub_box(s):
    i = q.rindex(s)
    x0 = qx + FQL.getlength(q[:i])
    x1 = x0 + FQL.getlength(s)
    asc, desc = FQ.getmetrics()
    return x0, x1

from fontTools.ttLib import TTFont as _TT
_KCMAP = set(_TT(FD + "kalam-700.ttf").getBestCmap())
_FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def _fb(font):  # fallback font for glyphs the handwriting font lacks (e.g. π)
    return ImageFont.truetype(_FB, int(font.size * 0.82))

def mixed_len(txt, font):
    fb = _fb(font)
    return sum((font if ord(c) in _KCMAP else fb).getlength(c) for c in txt)

def text_layer(txt, font, color):
    while mixed_len(txt, font) > 960: font = F(font.size - 4)
    w = int(mixed_len(txt, font)) + 40
    asc, desc = font.getmetrics()
    h = asc + desc + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im); fb = _fb(font); x = 20
    for c in txt:
        f = font if ord(c) in _KCMAP else fb
        dd.text((x, 20 + asc), c, font=f, fill=color, anchor="ls")
        x += f.getlength(c)
    return im

line_layers = [(t, text_layer(s, FL, c), c) for (t, s, c) in cfg["LINES"]]
LY0, LSTEP = cfg.get("LY0", 1010), cfg.get("LSTEP", 175)
WRITE = 0.85  # seconds to "write" a line

def _mk(j):  # (time, char) keys -> fraction of the line's ink visible at time t
    txt = cfg["LINES"][j][1]; f = FL
    while mixed_len(txt, f) > 960: f = F(f.size - 4)
    w = line_layers[j][1].size[0]; ks = cfg["SYNC"][j]
    ts = [a for a, _ in ks]; xs = [1.0 if c >= len(txt) else ((26 / w) if c == 0 else (20 + mixed_len(txt[:c], f)) / w) for _, c in ks]
    al = np.asarray(line_layers[j][1].split()[3]); ink_cols = (al > 120).sum(0)
    for q in range(0, len(xs), 2):  # each token starts on its first real ink, not on blank letter spacing
        x = int(xs[q] * w) - 4; x = max(0, x)
        if q and x <= xs[q - 1] * w: x = int(xs[q - 1] * w) + 1
        while x < w - 1 and ink_cols[x] < 3: x += 1
        xs[q] = min((x + 5) / w, xs[q + 1])
    return ts, xs
SYN = [_mk(j) for j in range(len(line_layers))] if cfg.get("SYNC") else None
def ink(j, t): return 0.0 if t < SYN[j][0][0] else float(np.interp(t, *SYN[j]))

def frame(t):
    im = paper.copy()
    d = ImageDraw.Draw(im, "RGBA")
    tail = t > cfg["END_T"]
    fade_steps = 1.0 - ease((t - cfg["END_T"]) / 0.35) if tail else 1.0

    # ring around part of the question
    rt, rs = cfg["RING"]
    if rt is not None and t >= rt and fade_steps > 0:
        p = ease((t - rt) / (globals().get('RING_D') or 0.6))
        x0, x1 = sub_box(rs)
        cx, cy = (x0 + x1) / 2, QY - 28
        rx, ry = (x1 - x0) / 2 + 22, 120
        a = int(255 * fade_steps)
        d.arc([cx - rx, cy - ry, cx + rx, cy + ry], -100, -100 + 360 * p, fill=RED + (a,), width=10)

    # speaker labels (dialogue mode)
    if cfg.get("SPEAKERS") and not tail:
        who = None
        for s0, s1, w in cfg["SPEAKERS"]:
            if s0 - 0.1 <= t <= s1 + 0.15: who = w
        FB = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 40)
        for k, (name, col, cx) in enumerate([("STUDENT", BLUE, 300), ("TUTOR", (190, 40, 120), 780)]):
            on = who == name.title()
            bw, bh = 330, 86
            sc = 1 + (0.05 * math.sin(t * 9) if on else 0)
            x0, y0 = cx - bw * sc / 2, 330 - bh * sc / 2
            d.rounded_rectangle([x0, y0, x0 + bw * sc, y0 + bh * sc], 43, fill=(col + (255,)) if on else (255, 255, 255, 255),
                                outline=col if on else (205, 200, 190), width=4)
            d.text((cx - 22, 330), name, font=FB, fill=(255, 255, 255) if on else (175, 170, 160), anchor="mm")
            # little "speaking" bars
            bx = cx + bw * sc / 2 - 62
            for j in range(3):
                hh = 12 + (22 * abs(math.sin(t * 11 + j * 1.3)) if on else 0)
                d.rounded_rectangle([bx + j * 14, 330 - hh / 2, bx + j * 14 + 8, 330 + hh / 2], 4,
                                    fill=(255, 255, 255) if on else (215, 210, 200))

    AMB = (255, 196, 46)
    for c0, c1, a0, a1 in cfg.get("QKEYS", []):
        if a0 <= t < a1:
            x0, x1 = qx + FQL.getlength(q[:c0]), qx + FQL.getlength(q[:c1])
            d.rounded_rectangle([x0 - 8, QY - 118, x1 + 8, QY + 72], 26, fill=AMB + (120,))
    # question (always visible from frame 0)
    if all(ord(c) in _KCMAP for c in q): d.text((qx, QY), q, font=FQ, fill=INK, anchor="lm")
    else:
        _x = qx; _asc, _dsc = FQ.getmetrics(); _by = QY + (_asc - _dsc) / 2
        for c in q:
            k_ = ord(c) in _KCMAP; f_ = FQ if k_ else _QFB
            d.text((_x, _by), c, font=f_, fill=INK, anchor="ls"); _x += f_.getlength(c)

    # options
    opts = cfg["OPTS"]
    OY = cfg.get("OY", 760)
    n = len(opts)
    cw, gap = 330, 70
    tot = n * cw + (n - 1) * gap
    rv = cfg["REVEAL_T"]
    for i, (txt, ok) in enumerate(opts):
        x = (W - tot) / 2 + i * (cw + gap)
        state = 0
        if t >= rv and not tail:
            state = 1 if ok else 2
        if not ok and not tail and cfg.get('STRIKE_T') and t >= cfg['STRIKE_T']: state = 2
        fill = (255, 255, 255, 255)
        edge = INK
        tc = INK
        if state == 1:
            k = ease((t - rv) / 0.3)
            fill = tuple(int(255 + (g - 255) * k) for g in GREEN) + (255,)
            tc = (255, 255, 255) if k > 0.5 else INK
            edge = GREEN
        elif state == 2:
            edge, tc = GREY, GREY
        s = pop((t - rv) / 0.35) if state == 1 else 1.0
        if cfg.get("OPT_T") and state == 0:
            o0, o1 = cfg["OPT_T"][i]; sy = cfg.get("SAY_T")
            if o0 <= t < max(o1, o0 + .35) or (sy and not ok and sy <= t < sy + .8): edge = (245, 158, 11); fill = (255, 243, 205, 255)
        bw, bh = cw * s, 190 * s
        bx, by = x + (cw - bw) / 2, OY - bh / 2
        d.rounded_rectangle([bx + 6, by + 10, bx + bw + 6, by + bh + 10], 34, fill=(0, 0, 0, 30))
        d.rounded_rectangle([bx, by, bx + bw, by + bh], 34, fill=fill, outline=edge, width=7)
        fo = FO
        while fo.getlength(txt) > cw - 60: fo = F(fo.size - 6)
        d.text((x + cw / 2, OY), txt, font=fo, fill=tc, anchor="mm")
        if state == 2:
            k = ease((t - (cfg.get('STRIKE_T') or rv)) / 0.3)
            d.line([(bx + 40, by + 40), (bx + 40 + (bw - 80) * k, by + 40 + (bh - 80) * k)], fill=RED, width=12)

    # circle diagram (formula mode): (t_circle, t_diameter, t_radius, cx, cy, R)
    if cfg.get("CIRCLE") and fade_steps > 0:
        tc, td, tr, ccx, ccy, R = cfg["CIRCLE"]
        FLb = F(64)
        if t >= tc:
            p = ease((t - tc) / 0.8)
            d.arc([ccx - R, ccy - R, ccx + R, ccy + R], -90, -90 + 360 * p, fill=INK, width=9)
            d.ellipse([ccx - 9, ccy - 9, ccx + 9, ccy + 9], fill=INK)
        if t >= td:
            p = ease((t - td) / 0.6)
            d.line([(ccx - R, ccy), (ccx - R + 2 * R * p, ccy)], fill=BLUE, width=8)
            if p > 0.9: d.text((ccx - R * 0.5, ccy - 48), "d", font=FLb, fill=BLUE, anchor="mm")
        if t >= tr:
            p = ease((t - tr) / 0.5)
            a = math.radians(-50)
            d.line([(ccx, ccy), (ccx + R * math.cos(a) * p, ccy + R * math.sin(a) * p)], fill=GREEN, width=8)
            if p > 0.9: d.text((ccx + R * 0.62, ccy - R * 0.28), "r", font=FLb, fill=GREEN, anchor="mm")

    # Japanese line multiplication diagram
    if cfg.get("JAPAN") and fade_steps > 0:
        J = cfg["JAPAN"]
        A, B = J["A"], J["B"]; cx0, cy0, S = J["cx"], J["cy"], J["size"]
        RED_, BLU_ = (220, 38, 38), (37, 99, 235)
        def place(n_groups, i, gap=0.34):  # centre of digit-group i in [-1, 1]
            span = 2 * 0.62
            return -0.62 + span * (i / max(1, n_groups - 1)) if n_groups > 1 else 0.0
        sp = 0.075  # spacing between parallel lines within a group
        def to_xy(u, v):  # rotate (u, v) by 45 degrees into screen space
            x = (u + v) / math.sqrt(2); y = (v - u) / math.sqrt(2)
            return cx0 + x * S / 2, cy0 + y * S / 2
        Alines, Blines = [], []
        for i, dgt in enumerate(A):
            c = place(len(A), i)
            Alines += [(i, c + (k - (dgt - 1) / 2) * sp) for k in range(dgt)]
        for j, dgt in enumerate(B):
            c = place(len(B), j)
            Blines += [(j, c + (k - (dgt - 1) / 2) * sp) for k in range(dgt)]
        L = 0.95
        tA, tB = J["tA"], J["tB"]
        nA, nB = len(Alines), len(Blines)
        for idx, (i, v) in enumerate(Alines):  # A lines: constant v, run along u
            ts = tA + idx * J.get("stepA", 0.35)
            if t < ts: continue
            p = ease((t - ts) / 0.35)
            d.line([to_xy(-L, v), to_xy(-L + 2 * L * p, v)], fill=RED_, width=9)
        for idx, (j, u) in enumerate(Blines):  # B lines: constant u, run along v
            ts = tB + idx * J.get("stepB", 0.4)
            if t < ts: continue
            p = ease((t - ts) / 0.35)
            d.line([to_xy(u, -L), to_xy(u, -L + 2 * L * p)], fill=BLU_, width=9)
        # dots and column counts
        FC = F(96)
        cols = len(A) + len(B) - 1
        for k in range(cols):
            tk = J["tCounts"][k]
            if t < tk: continue
            pts = [to_xy(u, v) for (j, u) in Blines for (i, v) in Alines if i + j == k]
            pk = ease((t - tk) / 0.3)
            for (px, py) in pts:
                r = 13 * pk
                d.ellipse([px - r, py - r, px + r, py + r], fill=(22, 163, 74))
            if pts:
                mx = sum(p[0] for p in pts) / len(pts)
                d.text((mx, J["countY"]), str(len(pts)), font=FC, fill=(22, 163, 74), anchor="mm")

    # written lines
    for j, (lt, lay, col) in enumerate(line_layers):
        if t < lt or fade_steps <= 0:
            continue
        p = ink(j, t) if SYN else ease((t - lt) / WRITE)
        lw, lh = lay.size
        x = (W - lw) / 2
        y = LY0 + j * LSTEP - lh / 2
        crop = lay.crop((0, 0, max(1, int(lw * p)), lh))
        if fade_steps < 1:
            a = crop.split()[3].point(lambda v: int(v * fade_steps))
            crop.putalpha(a)
        im.paste(crop, (int(x), int(y)), crop)
    return im

# ---------- writing hand + subscribe card ----------
import sub
SP = "/home/claude/trap/assets"
if cfg.get("HAND") == "old":
    spr = np.asarray(Image.open(f"{SP}/ref/hand_old.png").convert("RGBA")).astype(np.float32); TIP = (70, 102)
elif cfg.get("HAND", "male") == "female":
    spr = np.asarray(Image.open(f"{SP}/ref/hand_sprite.png").convert("RGBA")).astype(np.float32); TIP = (100, 166)
else:
    spr = np.asarray(Image.open(f"{SP}/ref/hand_male.png").convert("RGBA")).astype(np.float32); TIP = (6, 38)
_base = spr
SPR = _base
SPR_RGB, SPR_A = SPR[..., :3], SPR[..., 3:4] / 255.0

_HAND_IM = Image.fromarray(SPR.astype(np.uint8), 'RGBA')
def draw_hand(cv, tip):
    cv.paste(_HAND_IM, (int(round(tip[0] - TIP[0])), int(round(tip[1] - TIP[1]))), _HAND_IM); return
    ox, oy = int(round(tip[0] - TIP[0])), int(round(tip[1] - TIP[1]))
    h, w = SPR_A.shape[:2]
    x0, y0, x1, y1 = max(0, ox), max(0, oy), min(W, ox + w), min(H, oy + h)
    if x1 <= x0 or y1 <= y0: return
    a = SPR_A[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    cv[y0:y1, x0:x1] = cv[y0:y1, x0:x1] * (1 - a) + SPR_RGB[y0 - oy:y1 - oy, x0 - ox:x1 - ox] * a

def sm(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def lerp(p, q, u): return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)

# writers: (t0, t1, path(u) -> (x, y))
WRITERS = []
rt, rs = cfg["RING"]
if rt is not None:
    _x0, _x1 = sub_box(rs)
    _cx_, _cy_ = (_x0 + _x1) / 2, QY - 28
    _rx, _ry = (_x1 - _x0) / 2 + 22, 120
    def ring_path(u, cx=_cx_, cy=_cy_, rx=_rx, ry=_ry):
        ang = math.radians(-100 + 360 * ease(u))
        return (cx + rx * math.cos(ang), cy + ry * math.sin(ang))
    pass  # ring draws itself; the hand only writes the lines
for j, (lt, lay, col) in enumerate(line_layers):
    lw, lh = lay.size
    x = (W - lw) / 2; yc = LY0 + j * LSTEP + 18
    WRITERS.append((lt, lt + WRITE, lambda u, x=x, lw=lw, yc=yc: (x + 24 + (lw - 40) * ease(u), yc + 10 * math.sin(u * 40))))
WRITERS.sort(key=lambda w: w[0])
REST = (980, 1560)
OFF = (1350, 2500)
T_SUB = cfg.get("T_SUB", cfg["END_T"] - 2.6)

def hand_tip(t):
    for t0, t1, f in WRITERS:
        if t0 <= t <= t1: return f((t - t0) / (t1 - t0))
    prev = [w for w in WRITERS if w[1] < t]
    nxt = [w for w in WRITERS if w[0] > t]
    if not prev:
        n0 = nxt[0]; return lerp(OFF, n0[2](0), sm((t - (n0[0] - 0.5)) / 0.5))
    pe = prev[-1][2](1)
    if not nxt:
        return lerp(pe, OFF, sm((t - prev[-1][1]) / 0.6))
    ns = nxt[0][2](0); gap = nxt[0][0] - prev[-1][1]
    if gap < 1.0:
        u = sm((t - prev[-1][1]) / gap); p = lerp(pe, ns, u); return (p[0], p[1] - 25 * math.sin(math.pi * u))
    if t < prev[-1][1] + 0.45: return lerp(pe, REST, sm((t - prev[-1][1]) / 0.45))
    if t > nxt[0][0] - 0.45: return lerp(REST, ns, sm((t - (nxt[0][0] - 0.45)) / 0.45))
    return (REST[0] + 4 * math.sin(t * 1.3), REST[1] + 6 * math.sin(t * 0.9))

if cfg.get("HAND") == "old":  # the hand always points at, or writes, what is being said
    def _pt(x, y): return lambda u: (x, y)
    def _bx(i): return (W - 730) / 2 + i * 400
    _opt = lambda i: _pt(_bx(i) + 130, cfg.get("OY", 760) + 118)
    _ok = [ok for _, ok in cfg["OPTS"]].index(True)
    EV = [(a0, max(a0 + .05, a1 - .16), _pt(qx + (FQL.getlength(q[:c0]) + FQL.getlength(q[:c1])) / 2 - 20, QY + 92), 0) for c0, c1, a0, a1 in cfg["QKEYS"]]
    EV += [(a0, a0 + .1, _opt(i), 0) for i, (a0, a1) in enumerate(cfg["OPT_T"])]
    _say, _st, _rv = cfg.get("SAY_T"), cfg.get("STRIKE_T"), cfg["REVEAL_T"]
    _rd = 0.6 if not _say else max(0.3, min(0.6, _say - rt - 0.3))
    if rt is not None and (not _say or _say - rt > 0.55): EV.append((rt, rt + _rd, ring_path, 0))
    if _say: EV.append((_say, _say + .1, _opt(1 - _ok), 0))
    _sl = lambda u: (_bx(1 - _ok) + 40 + 250 * ease(u), cfg.get("OY", 760) - 55 + 110 * ease(u))
    if _st: EV.append((_st, _st + .3, _sl, 0))
    EV.append((_rv, _rv + .7, _opt(_ok), 0))
    for _j, (_lt, _lay, _c) in enumerate(line_layers):
        _lw = _lay.size[0]; _X = (W - _lw) / 2; _Y = LY0 + _j * LSTEP + 18; _a, _b = SYN[_j][0][0], SYN[_j][0][-1]
        EV.append((_a, _b, lambda u, j=_j, lw=_lw, X=_X, Y=_Y, a=_a, b=_b: (X + lw * ink(j, a + (b - a) * u), Y + 9 * math.sin((a + (b - a) * u) * 22)), _j + 1))
    EV.sort(key=lambda e: e[0])
    EV = [(a, min(b, EV[i + 1][0] - .02) if i + 1 < len(EV) else b, f, j) if not j else (a, b, f, j) for i, (a, b, f, j) in enumerate(EV)]
    RING_D = _rd
    def hand_tip(t):
        pv = None
        for a, b, f, j in EV:
            if a <= t <= b: return f((t - a) / max(b - a, 1e-3))
            if t < a:
                if pv is None: return f(0)
                _, pb, pf, pj = pv; p0, p1 = pf(1), f(0); gap = a - pb; bob = lambda p: (p[0] + 4 * math.sin(t * 2.1), p[1] + 5 * math.sin(t * 2.9))
                if pj and gap > 1.0:                       # finished a line: wait just under it
                    pk = (600, LY0 + pj * LSTEP + 10)
                    if t < pb + .4: return lerp(p0, pk, sm((t - pb) / .4))
                    if t < a - .4: return pk
                    return lerp(pk, p1, sm((t - (a - .4)) / .4))
                mv = min(.34 if math.dist(p0, p1) > 420 else .2, gap)
                return p0 if t < a - mv else lerp(p0, p1, sm((t - (a - mv)) / max(mv, 1e-3)))
            pv = (a, b, f, j)
        pk = (640, LY0 + len(line_layers) * LSTEP - 30) if len(line_layers) < 4 else (700, LY0 + 3 * LSTEP + 160); E0 = cfg["END_T"]
        if t < E0: return lerp(pv[2](1), pk, sm((t - pv[1]) / .5))
        return lerp(pk, EV[0][2](0), sm((t - E0) / .5))

def hook_card():
    """Bold opening card / thumbnail. cfg HOOK = dict(top, expr, opts, bottom)."""
    hk = cfg["HOOK"]
    NAVY2, GOLD2, REDC = (14, 22, 60), (255, 204, 41), (225, 29, 42)
    im = Image.new("RGB", (W, H), NAVY2)
    dd = ImageDraw.Draw(im)
    # subtle diagonal rays
    for k in range(-10, 30):
        dd.polygon([(k * 120, 0), (k * 120 + 60, 0), (k * 120 - 900, H), (k * 120 - 960, H)], fill=(18, 28, 72))
    XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
    def fit(txt, size, maxw):
        f = ImageFont.truetype(XB, size)
        while f.getlength(txt) > maxw: f = ImageFont.truetype(XB, f.size - 4)
        return f
    # top yellow banner, tilted
    ban = Image.new("RGBA", (1000, 230), (0, 0, 0, 0)); bd = ImageDraw.Draw(ban)
    bd.rounded_rectangle([10, 10, 990, 220], 40, fill=GOLD2)
    ft = fit(hk["top"], 130, 900)
    bd.text((500, 115), hk["top"], font=ft, fill=NAVY2, anchor="mm")
    ban = ban.rotate(-4, expand=True, resample=Image.BICUBIC)
    im.paste(ban, ((W - ban.width) // 2, 230), ban)
    # big white board with the question
    dd.rounded_rectangle([70, 560, W - 70, 1040], 50, fill=(255, 255, 255))
    fe = F(260)
    while mixed_len(hk["expr"], fe) > 860: fe = F(fe.size - 8)
    lay = text_layer(hk["expr"], fe, (20, 20, 30))
    im.paste(lay, ((W - lay.width) // 2, 830 - lay.height // 2), lay)
    # answer chips
    fo = ImageFont.truetype(XB, 110)
    cw, gap = 330, 80; x0 = (W - (2 * cw + gap)) // 2
    for i, txt in enumerate(hk["opts"]):
        x = x0 + i * (cw + gap)
        dd.rounded_rectangle([x, 1110, x + cw, 1310], 40, fill=(255, 255, 255), outline=GOLD2, width=10)
        dd.text((x + cw / 2, 1210), txt, font=fo, fill=NAVY2, anchor="mm")
    dd.text((W // 2, 1210), "or", font=ImageFont.truetype(XB, 60), fill=GOLD2, anchor="mm")
    # bottom red pill
    fb_ = fit(hk["bottom"], 72, 840)
    bw = fb_.getlength(hk["bottom"]) + 110
    dd.rounded_rectangle([(W - bw) / 2, 1400, (W + bw) / 2, 1540], 70, fill=REDC)
    dd.text((W // 2, 1470), hk["bottom"], font=fb_, fill=(255, 255, 255), anchor="mm")
    dd.text((W // 2, 1700), "@GCSEVisualMaths", font=ImageFont.truetype(XB, 46), fill=(160, 170, 210), anchor="mm")
    return im

HOOK_IM = hook_card() if cfg.get("HOOK") else None
HOOK_T = cfg.get("HOOK", {}).get("dur", 1.4) if cfg.get("HOOK") else 0

def full_frame(t):
    if HOOK_IM is not None and t < HOOK_T:
        base = _full_frame(t)
        k = ease((t - (HOOK_T - 0.35)) / 0.35)  # slide up and away at the end
        if k <= 0:
            pulse = 1 + 0.02 * math.sin(t * 10)
            hi = HOOK_IM.resize((int(W * pulse), int(H * pulse)), Image.LANCZOS).crop(
                (int((W * pulse - W) / 2), int((H * pulse - H) / 2), int((W * pulse - W) / 2) + W, int((H * pulse - H) / 2) + H))
            return hi
        out = base.copy(); out.paste(HOOK_IM, (0, int(-H * k)))
        return out
    return _full_frame(t)

def _full_frame(t):
    cv = frame(t)
    if t <= cfg["END_T"] or cfg.get("HAND") == "old":
        draw_hand(cv, hand_tip(t))
    if t <= cfg["END_T"]:
        if cfg.get("HEADER"): sub.MINI_CY, sub.SUB_CY = 1770, 1735
        sub.draw_subscribe(cv, t, T_SUB)
    out = cv
    # "screenshot this" summary card: (t_start, [(text, colour), ...], label)
    if cfg.get("CARD") and cfg["CARD"][0] <= t <= cfg["END_T"]:
        t0, rows, label = cfg["CARD"]
        k = ease((t - t0) / 0.35)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, int(120 * k)))
        cw_, ch_ = 860, 200 + 190 * len(rows)
        sc = 0.85 + 0.15 * k
        card = Image.new("RGBA", (cw_, ch_), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle([0, 0, cw_ - 1, ch_ - 1], 44, fill=(255, 255, 255, 255), outline=(253, 200, 78), width=10)
        FCL = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 50)
        cd.rounded_rectangle([cw_ / 2 - 300, 40, cw_ / 2 + 300, 130], 45, fill=(16, 24, 58))
        cd.text((cw_ / 2, 85), label, font=FCL, fill=(253, 200, 78), anchor="mm")
        for i, (txt, col) in enumerate(rows):
            lay = text_layer(txt, F(150), col)
            card.alpha_composite(lay, (int((cw_ - lay.width) / 2), int(165 + i * 190)))
        card = card.resize((int(cw_ * sc), int(ch_ * sc)), Image.LANCZOS)
        a = card.split()[3].point(lambda v: int(v * k))
        card.putalpha(a)
        ov.alpha_composite(card, (int((W - card.width) / 2), int(880 - card.height / 2)))
        out = out.convert("RGBA"); out.alpha_composite(ov); out = out.convert("RGB")
        # camera flash on the screenshot moment
        fl = 1 - (t - t0) / 0.25
        if 0 < fl <= 1:
            out = Image.blend(out, Image.new("RGB", (W, H), (255, 255, 255)), 0.7 * fl)
    return out

DUR = cfg["END_T"] + cfg.get("TAIL", 0.7)
if PREVIEW == "thumb":
    HOOK_IM.save(OUT); sys.exit()
if PREVIEW == "frame":
    full_frame(float(sys.argv[4])).save(OUT); sys.exit()
if PREVIEW:
    ts = cfg.get("PREVIEW_TS", [0, 2, 5, 7.5, 10, 12, 14, 16, DUR - 0.05])
    thumbs = [full_frame(t).resize((270, 480)) for t in ts]
    sheet = Image.new("RGB", (270 * len(thumbs), 480), "white")
    for i, th in enumerate(thumbs):
        sheet.paste(th, (i * 270, 0))
    sheet.save(OUT)
    sys.exit()

n = int(round(DUR * FPS))
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-i", cfg["AUDIO"], "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "192k", "-af", "apad", "-t", f"{DUR:.2f}", "-movflags", "+faststart", OUT],
                      stdin=subprocess.PIPE)
for i in range(n):
    ff.stdin.write(full_frame(i / FPS).tobytes())
ff.stdin.close()
ff.wait()
print("done", OUT, DUR)
