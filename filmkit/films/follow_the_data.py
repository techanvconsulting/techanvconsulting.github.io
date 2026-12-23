"""Follow the data. One script becomes five dependent tools; we ride a record through them."""
from kit import *

SLUG = "follow-the-data"
SECONDS = 22.5
BT = 60 / 134.1                      # one beat of the track
START = .11 + 42 * BT


def b(n):
    return n * BT


CUTS = [b(16), b(20), b(24), b(28)]
END = SECONDS - 2.8                  # beat 44
MUSIC = dict(file="garage-baker.mp3", start=START, fade_out=1.5, duck=[(b(29), 7, .5), (END, 4, .4)])
CUES = [(.12 + i * .075, "key", -17, -.1) for i in range(8)] + [
    (b(2), "click", -10, 0), (b(4.1), "whoosh", -11, 0),
    (b(4.5), "tick", -13, -.5), (b(5.5), "tick", -13, -.4), (b(6.5), "tick", -13, .4), (b(7.5), "tick", -13, .5), (b(8.5), "thud", -13, 0),
    (b(12), "sweep", -15, .3), (b(16), "thud", -9, 0), (b(18), "tick", -11, 0), (b(20), "thud", -13, 0),
    (b(21), "shuffle", -13, 0), (b(24), "whoosh", -12, 0), (b(26.5), "error", -12, .2),
    (b(29), "slam", -7, .3), (b(30), "thud", -13, .5), (b(31), "thud", -13, 0), (b(32), "thud", -13, 0), (b(33), "thud", -13, -.4),
    (b(36), "whoosh", -11, 0), (b(37), "thud", -11, 0), (b(38.5), "thud", -11, 0), (b(40), "thud", -11, 0), (b(41.5), "ok", -15, 0),
    (END, "whoosh", -10, 0), (END + .5, "thud", -10, 0)]
BLUR = [(b(3.4), b(4.8), 4), (b(16), b(18), 4), (b(35.2), b(37), 4)]

DAY = dict(bg=GRAY, fg=INK, on=GRAY, rule="#a9a9a9", mute="#5c5c5c")
NIGHT = dict(bg=BLACK, fg="#cecece", on=INK, rule="#3a3a3a", mute="#9a9a9a")
BW, BH = 272, 122                    # node box in map units

WIDE = dict(S=(0, 20), Orders=(-600, -170), CRM=(-420, 230), Billing=(420, -170), Email=(640, 230), Reports=(110, 230))
TALL = dict(S=(0, -40), Orders=(-300, -330), CRM=(-300, 220), Billing=(300, -330), Email=(300, 220), Reports=(0, 480))
E_WIDE = {("Orders", "S"): [(-600, -170), (0, -170), (0, 20)], ("S", "CRM"): [(0, 20), (-420, 20), (-420, 230)],
          ("S", "Billing"): [(0, 20), (420, 20), (420, -170)], ("Billing", "Email"): [(420, -170), (640, -170), (640, 230)],
          ("CRM", "Reports"): [(-420, 230), (110, 230)], ("Email", "Reports"): [(640, 230), (110, 230)]}
E_TALL = {("Orders", "S"): [(-300, -330), (0, -330), (0, -40)], ("S", "CRM"): [(0, -40), (-300, -40), (-300, 220)],
          ("S", "Billing"): [(0, -40), (300, -40), (300, -330)], ("Billing", "Email"): [(300, -330), (470, -330), (470, 220), (300, 220)],
          ("CRM", "Reports"): [(-300, 220), (-300, 480), (0, 480)], ("Email", "Reports"): [(300, 220), (300, 480), (0, 480)]}
BORN = dict(S=0, Orders=4.5, CRM=5.5, Billing=6.5, Email=7.5, Reports=8.5)
LINK = {("Orders", "S"): 4.6, ("S", "CRM"): 5, ("S", "Billing"): 6, ("Billing", "Email"): 7, ("CRM", "Reports"): 8, ("Email", "Reports"): 8.2}
DOWN = dict(Billing=29, Email=30, Reports=31, S=32, CRM=33, Orders=99)
CUT_LINK = {("Billing", "Email"): 29.3, ("Email", "Reports"): 30.3, ("S", "Billing"): 31.2, ("CRM", "Reports"): 32.4, ("S", "CRM"): 32.3, ("Orders", "S"): 33.2}
TOUR = [("Orders", "S"), ("S", "CRM"), ("CRM", "Reports")]


def along(pts, d):
    """Point at distance d on a polyline."""
    for p, q in zip(pts, pts[1:]):
        n = math.dist(p, q)
        if d <= n:
            return mix(p, q, d / n)
        d -= n
    return pts[-1]


def length(pts):
    return sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))


def part(pts, a, z):
    """Sub-polyline between distances a and z, corners kept."""
    a, z = max(0, a), min(length(pts), z)
    keep, d = [along(pts, a)], 0
    for p, q in zip(pts, pts[1:]):
        d += math.dist(p, q)
        if a < d < z:
            keep.append(q)
    return keep + [along(pts, z)]


def tour(g):
    E = E_WIDE if g.wide else E_TALL
    pts = []
    for e in TOUR:
        pts += E[e] if not pts else E[e][1:]
    return pts


def packet(g, x, y, s, edge=INK):
    g.rect(x - s / 2 - s * .16, y - s / 2 - s * .16, s * 1.32, s * 1.32, edge)
    g.rect(x - s / 2, y - s / 2, s, s, LIME)


def headline(g, s, t, a, z, c):
    size = g.fit(s, 92, g.core) if g.wide else g.fit(s, 86, 960)
    g.words(s, g.cx, 160 if g.wide else 400, size, c["fg"], t, a, gap=.055, dur=.24, end=z)


# ---- the map ---------------------------------------------------------------
def camera(g, t):
    """World point at the stage center, and zoom."""
    P = WIDE if g.wide else TALL
    home = ((0, 0), 1.14 if g.wide else 1.)
    if t < b(16):
        p = io(t, b(3.3), b(4.9), 4)
        z0 = 3.0 if g.wide else 2.25
        q = ph(t, 0, b(3.4))
        return mix(P["S"], home[0], p), math.exp(mix(math.log(z0 * (1 + .05 * q)), math.log(home[1] * (1 - .0 * q)), p))
    if t < b(20):
        pts = tour(g)
        x, y = along(pts, ride(g, t))
        z = mix(2.5, 2.0, ph(t, b(16), b(20))) * (1 if g.wide else .92)
        return (x + 0, y), z
    return home[0], home[1] * (1 + .03 * math.exp(-max(0, t - b(29)) * 9) * (t >= b(29)))


def ride(g, t):
    """Distance travelled. Fast between boxes, a short dwell inside sync.sh."""
    E = E_WIDE if g.wide else E_TALL
    n1, n2 = length(E[TOUR[0]]), length(E[TOUR[1]])
    return n1 * mix(.12, 1, io(t, b(15.6), b(17.9), 2)) + n2 * io(t, b(18.1), b(20.2), 2)


def world(g, t, c):
    P, E = (WIDE, E_WIDE) if g.wide else (TALL, E_TALL)
    (wx, wy), z = camera(g, t)
    my = 606 if g.wide else 930
    top = 236 if g.wide else 480
    # registration axes pass through the script and follow the camera
    sx, sy = g.cx + (P["S"][0] - wx) * z, my + (P["S"][1] - wy) * z
    g.line(sx, 0 if t < b(16) else top, sx, g.H, c["rule"], 2)
    g.line(0, sy, g.W, sy, c["rule"], 2)
    grid = 300 * z
    for k in range(-4, 5):
        for j in range(-4, 5):
            x, y = sx + k * grid, sy + j * grid
            if top < y < g.H and 0 < x < g.W and (k or j):
                g.line(x - 9, y, x + 9, y, c["rule"], 2)
                g.line(x, y - 9, x, y + 9, c["rule"], 2)
    with g.clip(0, top, g.W, g.H - top):
        with g.group(g.cx, my, z):
            g.c.translate(-wx, -wy)
            for e, pts in E.items():
                at, L = b(LINK[e]), length(pts)
                p = io(t, at, at + .42, 3) if t < b(16) else 1
                if p <= 0:
                    continue
                broke = ph(t, b(CUT_LINK[e]), b(CUT_LINK[e]) + .4) if t > b(20) else 0
                if broke:
                    g.path(dashed(pts), c["fg"], 5, .55)
                if broke < 1:
                    g.poly(part(pts, L * out(broke, 0, 1, 2), L * p), c["fg"], 18)
            # the one record: lime light inside the pipe
            if b(8.8) < t < b(28.9) and (t < b(16) or t < b(20)):
                pts = tour(g)
                L = length(pts)
                if t < b(16):
                    loop = ((t - b(8.8)) / b(1.8)) % 1
                    d, tail = L * loop, 210
                else:
                    d, tail = ride(g, t), 260
                g.poly(part(pts, d - tail, d), LIME, 8)
                x, y = along(pts, d)
                if t < b(16):
                    packet(g, x, y, 26, INK)
            if b(16) <= t < b(20):
                packet(g, *along(tour(g), ride(g, t)), 34, INK)
            for name, (x, y) in P.items():
                node(g, t, c, name, x, y)


@lru_cache(maxsize=32)
def _dash(pts):
    path = skia.Path()
    L, d = length(pts), 0
    while d < L:
        p, q = along(pts, d), along(pts, min(L, d + 16))
        path.moveTo(*p)
        path.lineTo(*q)
        d += 34
    return path


def dashed(pts):
    return _dash(tuple(pts))


CODE = [("#!/bin/sh", 0), ("# saves me an hour on Mondays", 0), ("cp orders.csv crm/", 1)]


def node(g, t, c, name, x, y):
    if t < b(16):
        at = b(BORN[name])
        if t < at:
            return
        s = 1 if name == "S" else spring(t, at, .5, .12)
    else:
        s = 1
    fall = ph(t, b(DOWN[name]), b(DOWN[name]) + .32) if t > b(20) else 0
    e = 1 - (1 - fall) ** 3
    way = 1 if rnd(ord(name[0])) > .5 else -1
    first = name == "Billing"
    with g.group(x, y + 26 * e, s, rot=way * 5 * e):
        if name == "S":
            m = io(t, b(3.3), b(4.7), 4)
            w, h = mix(400, BW, m), mix(178, BH, m)
            if m < 1:
                g.rect(-w / 2, -h / 2, w, h, INK, r=0)
                fade = 1 - ph(m, .1, .5)
                g.text("sync.sh", -w / 2 + 18, -h / 2 + 27, 15.5, "#9a9a9a", 500, mono=True, alpha=fade)
                for i, (s_, typed) in enumerate(CODE):
                    n = len(s_) if not typed else int(clamp((t + .10) / .72) * len(s_))
                    cy = -h / 2 + 68 + i * 36
                    if typed and t > b(2):   # the filename is the record we will follow
                        q = out(t, b(2), b(2) + .2)
                        ww = g.width("cp ", 19.5, 500, True)
                        g.rect(-w / 2 + 18 + ww - 4, cy - 20, (g.width("orders.csv", 19.5, 500, True) + 8) * q, 28, LIME, fade)
                    g.text(s_[:n] or " .", -w / 2 + 18, cy, 19.5, GRAY if n else INK, 500, mono=True, alpha=fade * (.62 if i == 1 else 1))
                    if typed and t > b(2.2):
                        g.text("orders.csv", -w / 2 + 18 + g.width("cp ", 19.5, 500, True), cy, 19.5, INK, 500, mono=True, alpha=fade)
                    if typed and t < b(2):
                        g.rect(-w / 2 + 20 + g.width("x", 19.5, 500, True) * n, cy - 17, 11, 23, LIME)
                g.text("sync.sh", 0, 14.5, 41, GRAY, 600, .5, alpha=ph(m, .42, .7))
                return
        if fall:
            g.rect(-BW / 2, -BH / 2, BW, BH, RED if first else c["bg"])
            if not first:
                g.rect(-BW / 2 + 2, -BH / 2 + 2, BW - 4, BH - 4, c["fg"], stroke=4)
                if e < 1:
                    g.rect(-BW / 2, -BH / 2 + BH * e, BW, BH * (1 - e), c["fg"])
            col = INK if first else blend(c["on"], c["fg"], e)
        else:
            # the box lights while it holds the record
            lit = name == "S" and b(16) <= t < b(20) and max(0, 1 - abs(t - b(18)) / .3) ** .5
            g.rect(-BW / 2, -BH / 2, BW, BH, blend(c["fg"], LIME, lit) if lit else c["fg"])
            col = c["on"]
        g.text("sync.sh" if name == "S" else name, 0, 14.5, 41, col, 620, .5)


# ---- nights ----------------------------------------------------------------
NIGHTS = [(4.2, 8), (8, 10.6), (10.6, 12.4), (12.4, 13.8), (13.8, 14.8)]


def night_span(g, t):
    """Screen interval covered by night, moving left to right like the terminator."""
    if b(16) <= t < b(28):
        return 0, g.W
    if b(14.9) <= t < b(16):
        return 0, g.W * io(t, b(14.9), b(15.7), 2)
    for a, z in NIGHTS:
        if b(a) <= t < b(z):
            m = (a + z) / 2
            q = (z - a) * .30
            return g.W * io(t, b(m), b(m + q + (z - m) * .3), 2), g.W * io(t, b(a), b(a + q + (m - a) * .3), 2)
    return 0, 0


def counter(g, t, c):
    if b(4.2) <= t < b(16) or b(28) <= t < b(35):
        n = 1 + int(411 * ph(t, b(5), b(15.5)) ** 2.6) if t < b(16) else 413
        x, y = g.x0, (1036 if g.wide else 1586)
        size = 60 if g.wide else 72
        w = g.text("Night ", x, y, size, c["mute"], 560)
        g.text(str(n), x + w + size * .24, y, size, c["fg"], 620)
        if t >= b(29.2):
            s = "Sync stopped"
            g.text(s, g.x1, y, size, c["fg"], 620, 1, alpha=out(t, b(29.2), b(29.6)))


# ---- where it goes ---------------------------------------------------------
def copies(g, t, c):
    ends = [("Reports", -1), ("Shared drive", 0), ("Old backup", 1), ("A laptop", 2)]
    if g.wide:
        hub, stop, w, h = (470, 640), [(1400, 330 + 206 * i) for i in range(4)], 520, 132
    else:
        hub, stop, w, h = (540, 640), [(300 + 480 * (i % 2), 1120 + 320 * (i // 2)) for i in range(4)], 440, 150
    zoom = io(t, b(23.3), b(24), 3)
    tx, ty = stop[1]
    g.c.save()
    if zoom:   # push into the shared drive. The next shot starts on that box.
        k = 1 + .9 * zoom
        g.c.translate(mix(0, g.cx, zoom), mix(0, (330 if g.wide else 640), zoom))
        g.c.scale(k, k)
        g.c.translate(-tx * zoom, -ty * zoom)
    g.line(hub[0], 236 if g.wide else 480, hub[0], g.H, c["rule"], 2)
    g.line(0, hub[1], g.W, hub[1], c["rule"], 2)
    for i, (name, _) in enumerate(ends):
        x, y = stop[i]
        a = b(20.7 + i * .5)
        p = io(t, a, a + .34, 3)
        if g.wide:
            mid = 930
            pts = [hub, (mid, hub[1]), (mid, y), (x, y)]
        else:
            mid = 880 if i < 2 else 1280
            pts = [hub, (hub[0], mid), (x, mid), (x, y)]
        L = length(pts)
        if p > 0:
            g.poly(part(pts, 0, L * p), c["fg"], 24)
        for k in range(3):    # copies keep leaving
            u = (t - a) / .62 - k * .55
            if 0 < u < 1:
                g.poly(part(pts, L * u - 130, L * u), LIME, 10)
                packet(g, *along(pts, L * u), 34, INK)
    for i, (name, _) in enumerate(ends):
        x, y = stop[i]
        s = spring(t, b(20.7 + i * .5) + .2, .45, .12)
        if t > b(20.7 + i * .5) + .2:
            with g.group(x, y, s):
                g.rect(-w / 2, -h / 2, w, h, c["fg"])
                g.text(name, 0 if not g.wide else -w / 2 + 40, 19, 54 if g.wide else 52, INK, 620, 0 if g.wide else .5)
                if g.wide:
                    packet(g, w / 2 - 62, 0, 32, INK)
    hit = math.exp(-max(0, t - b(20)) * 9)
    with g.group(*hub, 1 + .05 * hit):
        g.rect(-250, -105, 500, 210, c["fg"])
        g.text("CRM", 0, 32, 92, INK, 640, .5)
    g.c.restore()


# ---- who has access --------------------------------------------------------
PEOPLE = [("Finance", "Edit"), ("Support", "Edit"), ("Contractor, left in March", "Edit"), ("Anyone with the link", "View")]


def access(g, t, c):
    w = 988 if g.wide else 836
    y0 = 330 if g.wide else 640
    h = 251 if g.wide else 285
    p = out(t, b(24), b(24.9), 4)
    w1, h1 = (1300, 140) if g.wide else (940, 170)
    ww, hh = mix(w, w1, p), mix(h, h1, p)
    yy = mix(y0, (340 if g.wide else 620), p)
    x = g.cx - w1 / 2
    g.line(g.cx, 236 if g.wide else 480, g.cx, g.H, c["rule"], 2)
    g.rect(g.cx - ww / 2, yy - hh / 2, ww, hh, c["fg"])
    size = mix(103 if g.wide else 99, 64, p)
    g.text("Shared drive", mix(g.cx - w / 2 + 40 * 1.9, x + 44, p) if g.wide else mix(g.cx - g.width("Shared drive", 99, 620) / 2, x + 44, p), yy + size * .35, size, INK, 620)
    packet(g, g.cx + ww / 2 - 78, yy, 40, INK)
    rh = 134 if g.wide else 178
    for i, (who, can) in enumerate(PEOPLE):
        a = b(24.6 + i * .62)
        q = out(t, a, a + .3, 4)
        if t < a:
            continue
        top = yy + hh / 2 + i * rh
        y = top - rh * .5 * (1 - q)
        bad = i == 2 and t >= b(26.5) or i == 3 and t >= b(27)
        with g.clip(0, yy + hh / 2, g.W, g.H):
            g.rect(x, y + 6, w1, rh - 6, blend(BLACK, "#262626", q))
            if bad:
                g.rect(x, y + 6, w1 * out(t, b(26.5 if i == 2 else 27), b(27 if i == 2 else 27.5), 4), rh - 6, RED)
            col = INK if bad and t > b(26.6 if i == 2 else 27.1) else "#e6e6e6"
            g.text(who, x + 44, y + rh / 2 + 20, 52 if g.wide else 54, col, 580)
            g.text(can, x + w1 - 44, y + rh / 2 + 20, 44, INK if bad and t > b(26.7 if i == 2 else 27.2) else "#e6e6e6", 500, 1)


# ---- redraw ----------------------------------------------------------------
ROWS = [("Keep", "what already works", ("Orders", "CRM"), 37), ("Protect", "the customer data", ("Billing", "S"), 38.5), ("Use AI", "where it saves people time", ("Email", "Reports"), 40)]


def redraw(g, t, c):
    P = WIDE if g.wide else TALL
    z = 1.14 if g.wide else 1.
    my = 606 if g.wide else 930
    h, gap, y0 = (214, 34, 268) if g.wide else (300, 40, 520)
    exp = io(t, b(43.2), END, 3)
    E = E_WIDE if g.wide else E_TALL
    gone = io(t, b(35), b(36), 2)
    if gone < 1:
        with g.group(g.cx, my, z):
            for pts in E.values():
                L = length(pts)
                g.path(dashed(part(pts, L * gone, L)) if L * gone < L - 20 else skia.Path(), c["fg"], 5, .55 * (1 - gone))
    for i, (word, rest, pair, at) in enumerate(ROWS):
        y = y0 + i * (h + gap)
        p = io(t, b(35.2 + i * .3), b(36.5 + i * .3), 4)
        fill = out(t, b(at), b(at) + .34, 4)
        for k, name in enumerate(pair):
            a = (g.cx + P[name][0] * z, my + (P[name][1] + (26 if name != "Orders" else 0)) * z)
            half = g.core / 2
            # each pair of boxes travels to a row, stretches and closes into one bar
            goal = (g.x0 + half * (k + .5), y + h / 2)
            x, yy = mix(a, goal, p)
            w, hh = mix((BW * z, BH * z), (half - 12 * (1 - fill) + 1, h), p)
            r = (1 if rnd(ord(name[0])) > .5 else -1) * 5 * (1 - p) * (name != "Orders")
            with g.group(x, yy, rot=r):
                solid = {"Orders": INK, "Billing": blend(RED, INK, ph(p, .1, .6))}.get(name)
                g.rect(-w / 2, -hh / 2, w, hh, solid or (c["bg"] if p < .5 else INK))
                if not solid:
                    g.rect(-w / 2 + 2, -hh / 2 + 2, w - 4, hh - 4, c["fg"], stroke=4)
                if not solid:
                    g.rect(-w / 2, -hh / 2, w, hh * ph(p, .1, .6), INK)
                g.text("sync.sh" if name == "S" else name, 0, 14 + 5 * p, mix(41 * z, 58, p), GRAY if p > .3 or name == "Orders" else INK, 620, .5, alpha=1 - ph(t, b(at) - .08, b(at) + .06))
        if t >= b(at):
            fade = 1 - ph(exp, 0, .35)
            sx = g.x0 + (56 if g.wide else 48)
            sz = 104 if g.wide else 108
            up = 26 * (1 - fill)
            if g.wide:
                g.text(word, sx, y + h / 2 + 37 + up, sz, PAPER, 640, alpha=fill * fade)
                g.text(rest, g.x0 + 560, y + h / 2 + 30 + up, 58, "#c4c4c4", 480, alpha=ph(t, b(at) + .12, b(at) + .3) * fade)
            else:
                g.text(word, sx, y + 148 + up, sz, PAPER, 640, alpha=fill * fade)
                g.text(rest, sx, y + 226 + up, 54, "#c4c4c4", 480, alpha=ph(t, b(at) + .12, b(at) + .3) * fade)
    # the record now has one short, straight route
    q = io(t, b(41.2), b(42.4), 2)
    if q > 0 and exp < .4:
        x = g.x1 - (84 if g.wide else 90)
        ya, yb = y0 + h / 2, y0 + 2 * (h + gap) + h / 2
        g.line(x, ya, x, mix(ya, yb, q), LIME, 8, 1 - ph(exp, 0, .3))
        for i in range(3):
            yy = y0 + i * (h + gap) + h / 2
            if mix(ya, yb, q) >= yy - 1:
                packet(g, x, yy, 34 * (1 - ph(exp, 0, .4)), INK)
    if exp > 0:        # rows become the three full-frame bars of the signature
        for i in range(3):
            y = y0 + i * (h + gap)
            w = mix(g.core, g.W, exp)
            g.rect(g.cx - w / 2, mix(y, g.H / 3 * i - 1, exp), w, mix(h, g.H / 3 + 2, exp), INK, ph(exp, 0, .35))


# ---- film ------------------------------------------------------------------
def shot(g, t, c):
    g.rect(0, 0, g.W, g.H, c["bg"])
    if t < b(20) or b(28) <= t < b(35):
        world(g, t, c)
    elif t < b(24):
        copies(g, t, c)
    elif t < b(28):
        access(g, t, c)
    else:
        redraw(g, t, c)
    if t >= b(16) and (b(16) <= t < b(24)):
        g.rect(0, 0, g.W, 236 if g.wide else 480, c["bg"])
        g.line(0, 236 if g.wide else 480, g.W, 236 if g.wide else 480, c["rule"], 2)
    headline(g, "One script saved an hour.", t, -.12, b(4.3), c)
    headline(g, "Now it runs every night.", t, b(4.9), b(9.9), c)
    headline(g, "Five tools depend on it.", t, b(10.3), b(15.6), c)
    headline(g, "So we follow the data.", t, b(16), b(19.62), c)
    headline(g, "Where does it go?", t, b(20), b(23.62), c)
    headline(g, "Who has access?", t, b(24), b(27.62), c)
    headline(g, "What breaks if one goes down?", t, b(28), b(35.2), c)
    headline(g, "Then we redraw it together.", t, b(36), b(43.3), c)
    counter(g, t, c)


def scene(g, t):
    if t >= END + .4:
        return g.endcard(t, END, "techanv.com/follow-the-data", "Let’s follow your data.")
    lo, hi = night_span(g, t)
    if not (lo <= 0 and hi >= g.W):
        shot(g, t, DAY)
    if hi - lo > .5:
        with g.clip(lo, 0, hi - lo, g.H):
            shot(g, t, NIGHT)
    g.endcard(t, END, "techanv.com/follow-the-data", "Let’s follow your data.")


PAGE = dict(
    order=4, name="Follow the data", title="Follow the data.",
    description="A script that saved an hour now moves customer data between five tools. See how TechAnv traces it, finds the weak points and redraws the map.",
    poster=b(15), poster_tall=b(15),
    intro="The script one person wrote to save an hour is now running every night, moving customer data between five different tools. The first thing we do is follow that data.",
    beats=[(b(15), "It grew quietly", "Orders, CRM, billing, email and reports all end up relying on a file nobody has reviewed since it was written."),
           (b(23), "Follow one record", "Tracing a single customer record shows every place it is copied to and who can open each copy."),
           (b(42.7), "Redraw the map", "We work with your engineers to decide what to keep, what to protect and where AI can save people time.")],
    sections=[("Where does it go?", "Start with one record and follow it from the system that creates it. Every export, backup and shared folder on the way belongs on the map."),
              ("Who has access?", "Each copy has its own list of people and links. We compare that list with who needs the data today, including people who have left."),
              ("What breaks if a service goes down?", "Turn off one box on the map and see what waits for it. That shows which connection to fix first.")],
    links=[("How we work", "https://techanv.com/#services"), ("Engineering blog", "https://blog.techanv.com")],
    cta="Follow our data",
    transcript=["One script saved an hour.", "Now it runs every night.", "Five tools depend on it.", "So we follow the data.", "Where does it go?", "Who has access?",
                "What breaks if one goes down?", "Then we redraw it together.", "Keep what already works. Protect the customer data. Use AI where it saves people time.", "Let’s follow your data. techanv.com/follow-the-data"],
    note="The script, tools, night count and access list are an illustrative example, not a client system.")
