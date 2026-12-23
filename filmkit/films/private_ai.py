"""Private AI: a handbook page becomes searchable passages, then an answer, inside one machine."""
import math

from kit import *

SLUG = "private-ai"
B = 60 / 90  # one beat
END = 29 * B
SECONDS = END + 2.8
MUSIC = dict(file="between-moments.mp3", start=.66 + 15 * B, db=0, fade_out=1.4, duck=[(23 * B, 5, .35)])
CUTS = []
BLUR = [(6 * B, 6 * B + .5, 4), (13 * B - .05, 13 * B + .2, 4), (16 * B, 16 * B + .35, 4), (23 * B, 23 * B + .35, 4)]

T_CUT, T_FLY, T_ASK, T_LAND, T_STACK = 4 * B, 6 * B, 9 * B, 13 * B, 16 * B
T_MARK, T_MODEL, T_BACK, T_KEYS = 17.5 * B, 19 * B, 23 * B, 26 * B
CARD = "#ffffff"
EDGE = "#d9d8d2"

PASS = [("Every full-time employee earns annual leave", "from the first day of the contract."),
        ("Ask your manager for approval at least", "two weeks before the leave begins."),
        ("Up to 8 unused leave days carry over", "and must be taken before 31 March."),
        ("Travel is booked through the office team.", "Keep each receipt for your claim."),
        ("Lock your laptop when you step away", "and report a lost badge the same day."),
        ("Leave that is not used by 31 March", "expires and is not paid out."),
        ("Salaries are paid on the last working day", "of each month by bank transfer."),
        ("Sick days are recorded separately and", "never reduce your annual leave.")]
NEAR = [0, 1, 2, 5, 7]
Q = "How many leave days carry over?"
QUV = (.60, .47)
# Unit-square homes of the eight passages. The five about leave share a neighborhood.
HOME = {0: (.545, .40), 1: (.655, .39), 2: (.625, .565), 5: (.68, .49), 7: (.53, .54),
        3: (.235, .375), 4: (.265, .885), 6: (.90, .885)}
GROUPS = [("travel", .19, .30), ("security", .30, .80), ("payroll", .86, .80), ("leave", .60, .47), ("expenses", .10, .62), ("hiring", .84, .16)]


def _cloud():
    pts = []
    for k, (_, u, v) in enumerate(GROUPS):
        for i in range(24):
            a, r = rnd(k, i, 1) * math.tau, .03 + .115 * rnd(k, i, 2) ** .7
            if k == 3:
                r = .14 + .06 * rnd(k, i, 2)
            du, dv = u + r * math.cos(a) * .8 - QUV[0], v + r * math.sin(a) * 1.15 - QUV[1]
            q = math.hypot(du / .235, dv / .245)
            if q < 1:  # keep the search ring honest: only the five nearest sit inside it
                pts.append((clamp(QUV[0] + du / q * (1.02 + .2 * rnd(k, i, 4)), .01, .99), clamp(QUV[1] + dv / q * (1.02 + .2 * rnd(k, i, 4)), .01, .99), k, i))
                continue
            pts.append((clamp(u + r * math.cos(a) * .8, .01, .99), clamp(v + r * math.sin(a) * 1.15, .01, .99), k, i))
    return pts


CLOUD = _cloud()


def geo(g):
    """Sizes for each format: field box, strip size, page top, headline."""
    if g.wide:
        return dict(f=(230, 235, 1460, 770), w=800, h=94, fs=31, top=238, head=(150, 78), qs=60)
    return dict(f=(70, 470, 940, 1080), w=940, h=124, fs=38, top=440, head=(330, 72), qs=54)


def cam(g, G, u, v, t):
    x, y, w, h = G["f"]
    z = io(t, T_LAND - .1, T_LAND + 1.1, 3)
    s = mix(1, 1.75 if g.wide else 1.7, z)
    px, py = x + u * w, y + v * h
    qx, qy = x + QUV[0] * w, y + QUV[1] * h
    ax, ay = mix(qx, g.cx, z), mix(qy, y + h * .5, z)
    return ax + (px - qx) * s, ay + (py - qy) * s, mix(1, 1.45, z)


def head(g, G, s, t, a, end, color=INK, accent=None):
    y, size = G["head"]
    g.words(s, g.cx, y, g.fit(s, size, g.core), color, t, a, end=end, accent=accent)


def strip(g, G, i, x, y, k, turn=0., rot=0., text=1., mark=0., lit=0.):
    """A passage centered at x,y. k scales the whole piece of paper. turn morphs paper into a dot."""
    w, h, fs = G["w"], G["h"], G["fs"]
    if turn >= 1:
        return
    ww, hh = mix(w * k, 18, turn), mix(h * k, 18, turn)
    with g.group(x, y, rot=rot):
        col = blend(blend(CARD, INK, turn), BLUE, lit * turn)
        g.rect(-ww / 2, -hh / 2, ww, hh, col, r=min(hh / 2, 9 * turn + 2))
        if turn < .35:
            g.rect(-ww / 2, -hh / 2, ww, hh, EDGE, 1 - turn * 3, stroke=2)
        q = ww / w
        if text > 0 and turn < .55:
            with g.group(0, 0, q, alpha=text * (1 - turn / .55)):
                for j, s in enumerate(PASS[i]):
                    base = -h * .5 + h * (.41 if j == 0 else .79)
                    lx = -w / 2 + fs * 1.1
                    for key in ("8", "31 March"):
                        if mark > 0 and key in s and i in (2, 5):
                            a = g.width(s[:s.index(key)] + ".", fs, 500) - g.width(".", fs, 500)
                            b = g.width(key, fs, 500)
                            g.rect(lx + a - 7, base - fs * .86, (b + 14) * mark, fs * 1.14, "#c9d3ff", r=3)
                    g.text(s, lx, base, fs, INK, 500)


def page_y(G, i):
    return G["top"] + G["h"] * (i + .5)


def stack_y(g, G, j):
    x, y, w, h = G["f"]
    return y + h * .5 + (j - 2) * (G["h"] + (22 if g.wide else 34))


def field(g, G, t, alpha=1.):
    x0, y0, w, h = G["f"]
    for u, v, k, i in CLOUD:
        a = T_FLY + .1 + rnd(k, i, 5) * 1.25
        p = out(t, a, a + .75, 3)
        if t < a:
            continue
        x, y, s = cam(g, G, u, v, t)
        side = -1 if rnd(k, i, 6) < .5 else 1
        sx, sy = (g.cx + side * g.W * .62, g.H * rnd(k, i, 7)) if g.wide else (g.cx + side * g.W * .7, 420 + 1200 * rnd(k, i, 7))
        X, Y = mix(sx, x, p), mix(sy, y, p) - math.sin(p * math.pi) * 40
        ww = mix(150, 11 * s, out(t, a, a + .6, 2))
        hh = mix(26, 11 * s, out(t, a, a + .6, 2))
        dim = 1 - .55 * ph(t, T_LAND, T_LAND + .3)
        # Keep the headline's airspace clear while the camera pushes in.
        hy, hs = G["head"]
        dim *= 1 - ph(t, T_LAND, T_LAND + .2) * (hy - hs * 1.6 < Y < hy + hs)
        g.rect(X - ww / 2, Y - hh / 2, ww, hh, "#8d8c88", alpha * dim, r=min(ww, hh) / 2 * p)
    for k, (name, u, v) in enumerate(GROUPS):
        a = T_FLY + 1.25 + k * .08
        if name == "leave":
            continue
        lx, ly, s = cam(g, G, u, v, t)
        al = alpha * ph(t, a, a + .2) * (1 - ph(t, T_LAND, T_LAND + .25))
        if al > 0:
            size = 30 if g.wide else 36
            tw = g.width(name, size, 600)
            g.rect(lx - tw / 2 - 14, ly - size * .95, tw + 28, size * 1.4, PAPER, al * .92)
            g.text(name, lx, ly, size, INK, 600, .5, alpha=al)


def question(g, G, t):
    """The typed question folds into a point and lands among the passages about leave."""
    x0, y0, w, h = G["f"]
    n = int(ph(t, T_ASK + .1, T_ASK + 1.45) * len(Q) + .001)
    size = G["qs"]
    bw = g.width(Q, size, 600) + 90
    bh = size * 2.1
    bx, by = g.cx, y0 + h * (.5 if g.wide else .52)
    fold = io(t, T_LAND - .55, T_LAND, 3)
    if t < T_LAND + .001:
        tx, ty, _ = cam(g, G, *QUV, T_LAND - .2)
        X, Y = mix(bx, tx, inn(t, T_LAND - .4, T_LAND, 2)), mix(by, ty, inn(t, T_LAND - .4, T_LAND, 2)) - math.sin(math.pi * ph(t, T_LAND - .4, T_LAND)) * 70
        op = out(t, T_ASK, T_ASK + .3)
        W_, H_ = mix(bw * mix(.7, 1, op), 30, fold), mix(bh * op, 30, fold)
        g.rect(X - W_ / 2, Y - H_ / 2, W_, H_, BLUE, r=mix(6, 15, fold))
        if n and fold < .3:
            g.text(Q[:n], X - bw / 2 + 45, Y + size * .36, size, PAPER, 600, alpha=1 - fold / .3)
        return
    X, Y, s = cam(g, G, *QUV, t)
    gone = ph(t, T_STACK, T_STACK + .2)
    r = out(t, T_LAND, T_LAND + .9, 3)
    reach = 165 if g.wide else 195
    g.circle(X, Y, reach * 1.75 * r, BLUE, .10 * (1 - gone))
    g.circle(X, Y, reach * 1.75 * r, BLUE, .9 * (1 - gone), stroke=4)
    for j, i in enumerate(NEAR):
        x, y, _ = cam(g, G, *HOME[i], t)
        p = out(t, T_LAND + .5 + j * .13, T_LAND + .75 + j * .13)
        if t < T_STACK + .2:
            g.line(X, Y, mix(X, x, p), mix(Y, y, p), BLUE, 5, 1 - gone)
    g.circle(X, Y, 17 * (1 + .5 * (1 - out(t, T_LAND, T_LAND + .3))), BLUE, 1 - gone)


def strips(g, G, t):
    for i in range(8):
        px, py = g.cx, page_y(G, i)
        hx, hy, s = cam(g, G, *HOME[i], t)
        # 1. The page opens along its passages.
        op = spring(t, T_CUT + i * .035, .55) if t > T_CUT + i * .035 else 0
        gap = (i - 3.5) * (12 if g.wide else 20) * op
        lean = (1 if i % 2 else -1) * op * (46 if g.wide else 28)
        a = T_FLY + i * .055
        fly = io(t, a, a + .85, 3)
        turn = io(t, a + .1, a + .75, 2)
        if t < T_STACK or i not in NEAR:
            k = 1
            x = mix(px + lean, hx, fly)
            y = mix(py + gap, hy, fly) - math.sin(fly * math.pi) * 60
            lit = 0
            if i in NEAR:
                j = NEAR.index(i)
                lit = ph(t, T_LAND + .6 + j * .13, T_LAND + .7 + j * .13)
            if turn < 1:
                strip(g, G, i, x, y, k, turn, rot=(1 if i % 2 else -1) * 10 * math.sin(fly * math.pi))
            else:
                pop = 1 + 1.1 * lit * (1 - .45 * out(t, T_LAND + .75, T_LAND + 1.3))
                dim = 1 if i in NEAR else 1 - .55 * ph(t, T_LAND, T_LAND + .3)
                g.circle(x, y, 9 * (1 + .45 * (s - 1)) * pop, blend("#8d8c88" if i not in NEAR else INK, BLUE, lit), dim * (1 if i in NEAR else 1 - ph(t, T_STACK, T_STACK + .2)))
            continue
        # 2. The five nearest points open back into the paper they came from.
        j = NEAR.index(i)
        a = T_STACK + j * .05
        p = out(t, a, a + .55, 4)
        x, y = mix(hx, g.cx, p), mix(hy, stack_y(g, G, j), p)
        # 3. The stack closes into the model.
        c = inn(t, T_MODEL, T_MODEL + .3, 3)
        mid = G["f"][1] + G["f"][3] * .5
        y = mix(y, mid, c)
        if t < T_MODEL + .3:
            strip(g, G, i, x, y, 1, 1 - p if p < 1 else 0, lit=1, mark=out(t, T_MARK + (.35 if i == 5 else 0), T_MARK + .3 + (.35 if i == 5 else 0)))


ANS = [("Up to", "8", "days carry over."), ("Take them by", "31 March", ".")]


def answer(g, G, t, x, y, k):
    """Answer card. The two facts travel from their highlighted passages into the sentence."""
    size = 82 if g.wide else 73
    W_, H_ = (980, 330) if g.wide else (900, 400)
    grow = out(t, T_MODEL + .3, T_MODEL + .65)
    with g.group(x, y, k):
        g.rect(-W_ / 2, -H_ / 2 * mix(.3, 1, grow), W_, H_ * mix(.3, 1, grow), INK, r=6)
        if t < T_MODEL + .3:
            return
        tag = 30 if g.wide else 36
        g.text("Llama 3", -W_ / 2 + 50, -H_ / 2 + 66, tag, "#9aa9f5", 600, alpha=ph(t, T_MODEL + .5, T_MODEL + .7) * ((1 - ph(t, T_BACK, T_BACK + .3)) if g.wide else 1))
        for r, parts in enumerate(ANS):
            base = (-2 if g.wide else 8) + r * size * 1.22 + 14
            pos = -W_ / 2 + 50
            sp = size * .24
            for n, s in enumerate(parts):
                fact = n == 1
                a = T_MODEL + .42 + r * .28 + n * .09
                p = out(t, a, a + .3)
                if fact:
                    p = out(t, T_MODEL + .3 + r * .25, T_MODEL + .75 + r * .25, 4)
                    g.text(s, pos, mix(base + (40 if r else -70), base, p), size, blend(PAPER, "#9fb0ff", 1), 600, alpha=ph(t, T_MODEL + .3, T_MODEL + .42))
                elif t > a:
                    g.text(s, pos, base + size * .15 * (1 - p), size, PAPER, 600, alpha=p)
                pos += g.width(s, size) + (sp if not (r == 1 and n == 1) else 0)


def machine(g, G, t):
    """Pull back. The paper we have been standing on is the inside of one computer."""
    p = io(t, T_BACK, T_BACK + .75, 4)
    g.fill(BLUE)
    if g.wide:
        bx, by, bw, bh = 250, 250, 1420, 650
        cols = [(bx + bw * f, by + bh * .53) for f in (.17, .48, .81)]
    else:
        bx, by, bw, bh = 90, 440, 900, 1080
        cols = [(bx + bw * .5, by + bh * f) for f in (.20, .51, .82)]
    x, y, w, h = mix(0, bx, p), mix(0, by, p), mix(g.W, bw, p), mix(g.H, bh, p)
    g.rect(x, y, w, h, PAPER, r=26 * p)
    if p > .5:
        q = out(t, T_BACK + .55, T_BACK + .95)
        g.rect(g.cx - (bw / 2 + 60) * q, by + bh + 14, (bw + 120) * q, 26, PAPER, r=13)
    a = ph(t, T_BACK + .45, T_BACK + .7)
    mono = 30 if g.wide else 34
    g.text("127.0.0.1", bx + 44, by + 62, mono, SOFT, mono=True, alpha=a)
    lab = 34 if g.wide else 40
    d = 150 if g.wide else 140
    # PDFs
    (x1, y1), (x2, y2), (x3, y3) = cols
    e = out(t, T_BACK + .4, T_BACK + .8)
    if g.wide:
        for (xa, ya), (xb, yb), ra, rb in ((cols[0], cols[1], 95, 170), (cols[1], cols[2], 170, 205)):
            g.line(xa + ra, ya, mix(xa + ra, xb - rb, e), ya, EDGE, 6, a)
    else:
        for (xa, ya), (xb, yb), ra, rb in ((cols[0], cols[1], 125, 125), (cols[1], cols[2], 125, 125)):
            g.line(xa - 120, ya + ra - 40, xa - 120, mix(ya + ra - 40, yb - rb, e), EDGE, 6, a)
    off = 0 if g.wide else -120
    for n in (2, 1, 0):
        k = out(t, T_BACK + .22 + n * .06, T_BACK + .55 + n * .06)
        with g.group(x1 + off + n * 16 - 16, y1 - 14 - n * 14, k, alpha=k):
            g.rect(-62, -82, 124, 164, CARD, r=3)
            g.rect(-62, -82, 124, 164, INK, stroke=4, r=3)
            for r in range(5):
                g.rect(-42, -56 + r * 26, 84 - (r == 4) * 34, 7, INK if n == 0 else EDGE)
    # index
    for i, (u, v, k_, n) in enumerate(CLOUD):
        s = out(t, T_BACK + .25 + .3 * rnd(i, 3), T_BACK + .55 + .3 * rnd(i, 3))
        W_, H_ = (270, 210) if g.wide else (330, 190)
        g.circle(x2 + off + (u - .5) * W_, y2 - 14 + (v - .5) * H_, 5 * s, INK, .45)
    for i, (u, v) in enumerate([*HOME.values(), QUV]):
        W_, H_ = (270, 210) if g.wide else (330, 190)
        near = i == 8 or list(HOME)[i] in NEAR
        g.circle(x2 + off + (u - .5) * W_, y2 - 14 + (v - .5) * H_, (7 if near else 5) * e, BLUE if near else INK, 1 if near else .45)
    if g.wide:
        for cx, s in ((x1, "Your PDFs"), (x2, "Your index"), (x3, "Your model")):
            g.text(s, cx, y2 + 178, lab, INK, 600, .5, alpha=a)
    else:
        for cy, s in ((y1, "Your PDFs"), (y2, "Your index")):
            g.text(s, x1 + 110, cy, lab, INK, 600, alpha=a)
        g.text("Your model", x3, y3 + 142, lab, INK, 600, .5, alpha=a)
    # The answer card keeps its place in the picture and becomes the third stop.
    mid = G["f"][1] + G["f"][3] * .5
    answer(g, G, t, mix(g.cx, x3, p), mix(mid, y3 - (14 if g.wide else 10), p), mix(1, .385 if g.wide else .52, p))
    # One token makes the round trip and never leaves the paper.
    u = (t - (T_BACK + 1.0)) / (2 * B)
    if u > 0 and t < END + .4:
        f = u % 1
        seg = f * 2
        k = io(seg % 1, .15, .85, 3)
        A, C = (cols[0], cols[1]) if seg < 1 else (cols[1], cols[2])
        if g.wide:
            ra, rb = (95, 170) if seg < 1 else (170, 205)
            g.circle(mix(A[0] + ra, C[0] - rb, k), A[1], 15, BLUE)
        else:
            g.circle(A[0] - 120, mix(A[1] + 85, C[1] - 125, k), 15, BLUE)
    y, size = G["head"]
    g.words("All of it on your machine.", g.cx, y, size, PAPER, t, T_BACK + .42, gap=.06, end=T_KEYS - .12)
    g.words("No cloud API keys.", g.cx, y, size, PAPER, t, T_KEYS, gap=.07)


def scene(g, t):
    G = geo(g)
    if t >= T_BACK:
        machine(g, G, t)
        g.endcard(t, END, "techanv.com/private-ai", "Ask your own documents.")
        return
    g.fill(PAPER)
    if T_FLY <= t < T_STACK + .3:
        field(g, G, t, 1 - ph(t, T_STACK, T_STACK + .25))
    if T_LAND <= t < T_STACK + .3:
        question(g, G, t)
    if t < T_CUT + .1:
        # A pile of other documents fans out behind the page while the headline reads.
        H8 = G["h"] * 8
        for n in (3, 2, 1):
            p = out(t, .05 + n * .1, .8 + n * .1) * (1 - inn(t, T_CUT - .35, T_CUT + .05, 2))
            with g.group(g.cx, G["top"] + H8 / 2 + 20, rot=(-1) ** n * (2 + n * 1.7) * (.35 + p)):
                g.rect(-G["w"] / 2, -H8 / 2, G["w"], H8, CARD)
                g.rect(-G["w"] / 2, -H8 / 2, G["w"], H8, EDGE, stroke=2)
        g.rect(g.cx - G["w"] / 2, G["top"], G["w"], H8, CARD)
    strips(g, G, t)
    if T_ASK <= t < T_LAND:  # the question passes over the map until it lands
        question(g, G, t)
    if t < T_CUT + .25:
        # A reader's eye: one blue bar runs down the page, then the cuts follow its path.
        s = ph(t, .55, T_CUT - .15) * 8
        i = int(min(s, 7.99))
        if s > 0 and s < 8:
            k = out(s - i, 0, .5, 3)
            g.rect(g.cx - G["w"] / 2 - 16, G["top"] + G["h"] * (i - 1 + k if i else 0), 12, G["h"], BLUE)
        for i in range(1, 8):
            p = out(t, .55 + i * (T_CUT - .7) / 8, .85 + i * (T_CUT - .7) / 8)
            y = G["top"] + G["h"] * i
            fade = 1 - ph(t, T_CUT, T_CUT + .12)
            g.line(g.cx - G["w"] / 2, y, g.cx - G["w"] / 2 + G["w"] * p, y, BLUE, 3, fade)
    if t >= T_MODEL:
        mid = G["f"][1] + G["f"][3] * .5
        answer_in = ph(t, T_MODEL + .16, T_MODEL + .3)
        if answer_in >= 1:
            answer(g, G, t, g.cx, mid, 1)
        elif answer_in > 0:
            W_ = (980 if g.wide else 900) * answer_in
            H_ = (330 if g.wide else 400) * .3
            g.rect(g.cx - W_ / 2, mid - H_ / 2, W_, H_, INK, r=6)
    head(g, G, "Ask your own documents.", t, 0 - .15, T_CUT - .1)
    head(g, G, "Each page splits into passages.", t, T_CUT + .05, T_FLY + .55)
    head(g, G, "Similar passages sit together.", t, T_FLY + .72, T_ASK + .35)
    head(g, G, "Now ask in plain words.", t, T_ASK + .52, T_LAND - .2)
    head(g, G, "Your question finds five.", t, T_LAND + .05, T_STACK - .05, accent={3: BLUE})
    head(g, G, "Those five go to the model.", t, T_STACK + .1, T_MODEL + .1)
    head(g, G, "It answers from your pages.", t, T_MODEL + .5, T_BACK - .16)


CUES = [(.12, "shuffle", -15, 0), (T_CUT, "shuffle", -10, 0), (T_CUT + .02, "tick", -13, 0),
        (T_FLY + .35, "sweep", -12, 0)] \
    + [(T_FLY + .95 + i * .09, "tick", -19, (i % 3 - 1) * .4) for i in range(6)] \
    + [(T_ASK + .1 + i * .11, "key", -18 - i % 3, 0) for i in range(12)] \
    + [(T_LAND, "thud", -9, .1)] \
    + [(T_LAND + .6 + j * .13, "tick", -13 + j * .4, .2) for j in range(5)] \
    + [(T_STACK + .12, "whoosh", -12, 0), (T_MARK, "tick", -14, 0), (T_MARK + .35, "tick", -14, 0),
       (T_MODEL + .28, "thud", -9, 0), (T_MODEL + .7, "ok", -17, 0), (T_BACK + .32, "whoosh", -10, 0),
       (T_BACK + .75, "thud", -10, 0), (END + .12, "whoosh", -14, 0), (END + .8, "chime", -18, 0)]

PAGE = dict(
    order=3, name="Private AI", title="Ask your PDFs without sending them away",
    description="A 22-second film about TechAnv's local RAG app: question your PDFs with a language model that runs on your own computer, with no cloud API keys.",
    poster=T_BACK + 1.7, poster_tall=T_BACK + 1.7,
    intro="Our local RAG app answers questions about your PDF files with a language model that runs on your own computer. The film follows one handbook page from paper to answer.",
    beats=[(T_CUT + .75, "Pages become passages", "The app splits each PDF into short overlapping passages, about 1,000 characters each by default."),
           (T_LAND + 1.45, "A question finds its neighbors", "Your question is embedded the same way as the text. A FAISS similarity search returns the five closest passages."),
           (T_BACK + 1.7, "The answer stays home", "Llama 3 writes a short answer from those passages. It runs through Ollama at a local address, 127.0.0.1.")],
    sections=[("What runs where", "Embeddings come from a MiniLM sentence-transformers model, the index is a FAISS store on disk, and Ollama serves the language model. All three run on the machine where you start the app. Setup needs a connection to download the models."),
              ("Try it on a few files", "Clone the repository, pull Llama 3 with Ollama and start the Streamlit page. Drop in PDFs, ask a question and keep the conversation between sessions. You can swap in another Ollama model by changing one line."),
              ("Bring it to your team", "We can help you decide which documents belong in the index, who should be able to ask about them and what hardware the model needs.")],
    links=[("View rag-ollama on GitHub", "https://github.com/techanvconsulting/rag-ollama"), ("Ollama", "https://ollama.com/")],
    cta="Private AI for our documents",
    transcript=["Ask your own documents.", "Each page splits into passages.", "Similar passages sit together.",
                "Now ask in plain words.", "How many leave days carry over?", "Your question finds five.", "Those five go to the model.",
                "It answers from your pages.", "Up to 8 days carry over. Take them by 31 March.",
                "All of it on your machine.", "Your PDFs. Your index. Your model.", "No cloud API keys.",
                "Ask your own documents. techanv.com/private-ai"],
    note="The handbook, question and answer are invented examples, and the dot map is a simplified picture of a much higher-dimensional search. The steps, the default of five passages and the local address come from the public code. The app does not show source citations yet.")
