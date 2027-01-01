import json, sys, os, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
from data import D, HDR
import sync
BLUE, INK, GREEN, PINK = (37, 99, 235), (28, 28, 34), (22, 163, 74), (190, 40, 120)
def build(slug, times, audio):
    d = [x for x in D if x[0] == slug][0]
    _, cat, Q, opts, ring, sq, sw, steps, sa, tl, ts, title = d
    k = len(steps); right_ = [o for o, ok in opts if ok][0]
    a, sr = sf.read(audio, dtype="float32")
    TW = [([tuple(w) for w in r[4]], 1.0) for r in times]; W = [w for w, _ in TW]
    lines = []; keys = []; rate = []
    for i, (_, txt) in enumerate(steps):
        col = GREEN if i == k - 1 else (BLUE if i == 0 else INK)
        K, r = sync.line_keys(txt, W[2 + i], times[2 + i][1]); keys.append(K); rate.append(r); lines.append((K[0][0], txt, col))
    WT = [w for w in W[-1]]; cut = [q for q, w in enumerate(WT) if w[0] == "comment"]; WT = WT[:cut[-1]] if cut else WT
    K, r = sync.line_keys(tl, WT, times[-1][1]); keys.append(K); rate.append(r); lines.append((K[0][0], tl, PINK))
    ws0 = W[0]
    oc = [sync.occ(o, ws0) for o, _ in opts]
    pairs = [(p[0] + q[0], p, q) for p in oc[0] for q in oc[1] if p[0] >= q[1] or q[0] >= p[1]]
    guess = not pairs
    if pairs: _, p, q = max(pairs); ot = [(ws0[x[0]][1], ws0[x[1] - 1][2]) for x in (p, q)]
    else: ot = [(times[0][1] * .55, times[0][1] * .72), (times[0][1] * .78, times[0][1])]
    QT = sync.toks(Q); qw = [w for w in ws0 if w[2] <= min(ot[0][0], ot[1][0]) + .02]
    qk = [(QT[i][0], QT[i][1], round(t0, 3), round(t1, 3)) for i, (t0, t1) in sorted(sync.match(QT, qw).items()) if QT[i][2] not in "=→"] if qw else []
    wr = [i for i, (_, ok) in enumerate(opts) if not ok][0]
    wo = sync.occ(opts[wr][0], W[1]); say = strike = None
    if wo:
        say = W[1][wo[0][0]][1]; sk = [w[1] for w in W[1][wo[0][1]:] if w[0] in ("wrong", "trap", "wrong.")]
        strike = sk[0] if sk else None
    ro = sync.occ(right_, W[2 + k]); rv = W[2 + k][ro[0][0]][1] if ro else times[2 + k][0] + 0.4
    end = round(times[-1][1] + 0.35, 2)
    wrong = [o for o, ok in opts if not ok][0]; right = [o for o, ok in opts if ok][0]
    cfg = dict(AUDIO=audio, HAND="old", HEADER=HDR[cat], Q=Q, OPTS=opts, RING=(round(times[1][0], 2), ring),
               LINES=lines, REVEAL_T=round(rv, 2), SYNC=keys, OPT_T=[(round(x, 3), round(y, 3)) for x, y in ot], QKEYS=qk, SAY_T=say, STRIKE_T=strike, GUESS=guess, RIGHT_SAID=bool(ro), MATCH=[round(r, 2) for r in rate], HEARD=round(min(h for _, h in TW), 2), END_T=end, TAIL=0.6,
               HOOK=dict(dur=0, top=HDR[cat][0] if len(HDR[cat][0]) < 16 else "MATHS TRAP", expr=Q, opts=[o for o, _ in opts],
                         bottom="Most people get this wrong" if HDR[cat][1] != "No calculator" else "No calculator!"))
    return cfg
if __name__ == "__main__":
    slug, tj, audio, out = sys.argv[1:5]
    cfg = build(slug, json.load(open(tj)), audio)
    with open(out, "w") as f:
        for kk, v in cfg.items(): f.write(f"{kk} = {v!r}\n")
    print(cfg["REVEAL_T"], cfg["END_T"])
