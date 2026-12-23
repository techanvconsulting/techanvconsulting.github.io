"""Fix first: a wall of identical findings, the five that sit on the data's route, the one to fix today."""
from kit import *

SLUG = "fix-first"
B = 60 / 123.0  # one beat
SECONDS = round(38 * B + 2.8, 3)
MUSIC = dict(file="horizons.mp3", start=32 * B, db=0, fade_out=1.4, duck=[(28 * B, 5, .35), (34 * B, 3, .3)])

CELL, TILE = 60, 52
TB = "#b9b9b7"
NAMES = ["Outdated library", "Missing header", "Weak cipher", "Open port", "Old TLS version", "Verbose errors", "Default page", "Unused account"]
HOSTS = ["web-03", "mail-01", "cache-02", "build-04", "wiki-01", "vpn-02", "print-01", "test-07"]
# Findings in the order the data meets them: title, host, final rank.
FOUND = [("Upload type not checked", "sign-up-form", 4), ("Reset links never expire", "web-app", 3),
         ("Admin API open to the internet", "orders-api", 0), ("Shared database password", "customer-db", 1),
         ("Export folder open to all staff", "nightly-export", 2)]


def geo(g):
    if g.wide:
        return dict(cols=32, rows=18, band=236, head=150, size=84,
                    path=[(-1, 13), (6, 13), (6, 7), (14, 7), (14, 14), (22, 14), (22, 8), (33, 8)],
                    chips=[("Sign-up form", 3, 13), ("Web app", 6, 7), ("Orders API", 14, 11), ("Customer database", 22.5, 14), ("Nightly export", 28, 8)],
                    tiles=[(6, 10), (11, 7), (14, 14), (18, 14), (22, 10)],
                    entry=[(14, 18.5), (14, 14)], lx=300, lw=1320, ly=300, rh=108, gap=24)
    return dict(cols=18, rows=32, band=480, head=360, size=80,
                path=[(-1, 10), (13, 10), (13, 15), (4, 15), (4, 21), (13, 21), (13, 25), (19, 25)],
                chips=[("Sign-up form", 4, 10), ("Web app", 13, 12), ("Orders API", 9, 15), ("Customer database", 5, 21), ("Nightly export", 14, 25)],
                tiles=[(9, 10), (13, 14), (4, 18), (10, 21), (13, 23)],
                entry=[(-1, 18), (4, 18)], lx=70, lw=940, ly=560, rh=164, gap=26)


def at(c, r):
    return (c + .5) * CELL, (r + .5) * CELL


def lengths(pts):
    tot, acc = 0, [0]
    for a, b in zip(pts, pts[1:]):
        tot += math.dist(a, b)
        acc.append(tot)
    return acc


def along(pts, p):
    """Fraction of the polyline at which point p (on it) sits."""
    acc = lengths(pts)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        if abs(math.dist(a, p) + math.dist(p, b) - math.dist(a, b)) < 1e-6:
            return (acc[i] + math.dist(a, p)) / acc[-1]
    raise ValueError(p)


def from_dist(pts, c, r):
    """Distance in cells from the route. Drives the order in which the wall clears."""
    best = 99
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        x, y = clamp(c, min(x1, x2), max(x1, x2)), clamp(r, min(y1, y2), max(y1, y2))
        best = min(best, math.hypot(c - x, r - y))
    return best


def tile(g, x, y, k, i, alpha=1., hot=0.):
    """One finding, centered at x,y. Copy appears once it is large enough to read."""
    s = TILE * k
    if x + s < 0 or y + s < 0 or x - s > g.W or y - s > g.H:
        return
    l, u = x - s / 2, y - s / 2
    g.rect(l, u, s, s, blend(TB, INK, hot), alpha)
    fg = blend(INK, PAPER, hot)
    g.rect(l + 6 * k, u + 7 * k, 10 * k, 10 * k, RED, alpha)
    read = ph(k, 2.2, 3.6)
    if read < 1:
        g.rect(l + 6 * k, u + 27 * k, 40 * k, 4 * k, fg, alpha * .8 * (1 - read))
        g.rect(l + 6 * k, u + 37 * k, 26 * k, 4 * k, fg, alpha * .45 * (1 - read))
    if read > 0:
        g.text("High", l + 20 * k, u + 15.6 * k, 9.5 * k, RED, 650, alpha=read)
        g.text(NAMES[i % 8], l + 6 * k, u + 34 * k, 5.4 * k, fg, 600, alpha=read)
        g.text(HOSTS[(i // 3 + i) % 8], l + 6 * k, u + 43 * k, 4.6 * k, '#4c4c4c', 400, mono=True, alpha=read)


def chip(g, s, c, r, p):
    x, y = at(c, r)
    size = 30 if g.wide else 34
    w, h = g.width(s, size) + 44, 62
    g.rect(x - w / 2 * p, y - h / 2, w * p, h, INK)
    if p > .7:
        with g.clip(x - w / 2 * p, y - h / 2, w * p, h):
            g.text(s, x, y + size * .35, size, PAPER, 600, .5)


def route(g, pts, color, upto, start=0., width=12):
    P = [at(*p) for p in pts]
    path = skia.Path()
    path.moveTo(*P[0])
    for p in P[1:]:
        path.lineTo(*p)
    m, piece = skia.PathMeasure(path, False), skia.Path()
    L = m.getLength()
    if upto > start:
        m.getSegment(L * start, L * upto, piece, True)
        g.path(piece, color, width)
        return m.getPosTan(L * upto)[0] if hasattr(m, "getPosTan") else None


def scene(g, t):
    q = geo(g)
    b = t / B
    g.fill(GRAY)
    order = [f[2] for f in FOUND]
    hero = order.index(0)
    fa = along(q["path"], q["tiles"][hero])

    # ---- 1. Inside one finding, then the whole wall ----------------------
    if b < 16.6:
        z = math.exp(mix(math.log(7.0), 0, io(b, 1.7, 4.0, 3)))
        # Fly over neighbours, brake, then pull out.
        slide = (1 - out(b, -1.2, 1.9, 3)) * 9
        fx_, fy_ = q["cols"] / 2 - slide, q["rows"] / 2 - .5
        cx, cy = mix(at(fx_, fy_), (g.cx, g.cy), io(b, 1.7, 4.0, 3))
        seam = out(b, 4.0, 4.7) * (1 - io(b, 8.3, 9.0)) * 118
        band = out(b, 8.6, 9.3)  # headline moves to the top
        lit = io(b, 9.6, 14.4, 1.35)
        clear = ph(b, 14.8, 16.2)
        for r in range(q["rows"]):
            for c in range(q["cols"]):
                i = r * q["cols"] + c
                if (c, r) in q["tiles"]:
                    continue
                wx, wy = at(c, r)
                x, y = g.cx + (wx - cx) * z, g.cy + (wy - cy) * z
                if seam:
                    y += seam * (1 if y > g.cy else -1)
                k, a = z, 1.
                d = from_dist(q["path"], c, r)
                if clear:
                    p = inn(clear, .55 * (1 - min(d, 9) / 9), .45 + .55 * (1 - min(d, 9) / 9), 2)
                    if p >= 1:
                        continue
                    k = z * (1 - p)
                if wy < q["band"] + 30 and band:
                    k *= 1 - band
                    if k < .02:
                        continue
                if d < .5 and lit and k > 0:  # under the route: step back
                    a = 1 - .75 * ph(lit, along(q["path"], (c, r)) - .02, along(q["path"], (c, r)) + .02)
                tile(g, x, y, k, i * 7 + r, a)
        for j, (c, r) in enumerate(q["tiles"]):
            wx, wy = at(c, r)
            x, y = g.cx + (wx - cx) * z, g.cy + (wy - cy) * z + (seam * (1 if wy > g.cy else -1))
            if b < 9.6:
                tile(g, x, y, z, j * 5 + 2)
    g.words("Every finding says high.", g.cx, g.cy + 28, g.fit("Every finding says high.", 96, g.core), INK, t, 4.3 * B, end=8.1 * B, accent={3: RED})

    # ---- 2. The route of the data, and what sits on it ------------------
    map_a = 9.6 <= b < 21.0
    map_b = b >= 31.0
    if map_a or map_b:
        lit = io(b, 9.6, 14.4, 1.35) if map_a else out(b, 31.6, 32.8, 3)
        fold = io(b, 20.2, 21.0, 2) if map_a else 0  # route retracts as the list forms
        route(g, q["path"], INK, lit * (1 - fold), 0)
        if map_a and .01 < lit < .99:
            P = q["path"]
            acc = lengths(P)
            d = lit * acc[-1]
            k = next(i for i in range(1, len(acc)) if acc[i] >= d)
            hx, hy = at(*mix(P[k - 1], P[k], (d - acc[k - 1]) / (acc[k] - acc[k - 1])))
            g.circle(hx, hy, 40, LIME, .35)
            g.circle(hx, hy, 20, LIME)
        # The way in: from outside, through the exposed API, on to the database.
        if map_a and b > 17:
            route(g, q["entry"], RED, out(b, 17.0, 17.6, 2) * (1 - fold), width=16)
            if b > 17.6:
                route(g, q["path"], RED, mix(fa, 1, io(b, 17.6, 19.6, 1.6)) * (1 - fold), fa, width=16)
        if map_b:
            # Two attempts on the beat. Both stop at the fixed tile.
            reach = .78 * inn(b, 32.6, 33.6, 2) - .42 * out(b, 33.6, 34.4) + .42 * inn(b, 34.6, 35.6, 2) - .78 * io(b, 35.6, 37.2)
            route(g, q["entry"], RED, reach, width=16)
            for bump in (33.6, 35.6):
                if b >= bump:
                    p = out(b, bump, bump + 1.1, 3)
                    x, y = at(*q["tiles"][hero])
                    h = TILE * .775 + 70 * p
                    g.rect(x - h, y - h, 2 * h, 2 * h, INK, .8 * (1 - p), stroke=8 * (1 - p) + 1)
            # Data keeps moving along its normal route.
            P = [at(*p) for p in q["path"]]
            acc = lengths(P)
            for n in range(7):
                d = ((b - 32.4) * .11 + n / 7) % 1 * acc[-1]
                if d / acc[-1] > lit:
                    continue
                k = next(i for i in range(1, len(acc)) if acc[i] >= d)
                g.circle(*mix(P[k - 1], P[k], (d - acc[k - 1]) / (acc[k] - acc[k - 1])), 13, LIME)
        for s, c, r in q["chips"]:
            f = along_near(q["path"], c, r)
            p = out(lit, f - .01, f + .07, 3) if map_a else out(b, 31.7 + f, 32.3 + f)
            p *= 1 - out(b, 20.0, 20.5, 2) if map_a else 1
            if p > .12:
                chip(g, s, c, r, p)

    # ---- 3. Five tiles become an ordered list ---------------------------
    if b >= 9.6:
        lit = io(b, 9.6, 14.4, 1.35)
        for j, (title, host, rank) in enumerate(FOUND):
            c, r = q["tiles"][j]
            x, y = at(c, r)
            f = along(q["path"], (c, r))
            pop = spring(lit, f - .01, .16, .3) if b < 16 else 1
            k = 1 + .55 * pop
            grow = io(b, 20.0 + j * .16, 21.2 + j * .16, 3) * (1 - io(b, 30.7 + rank * .1, 31.7 + rank * .1, 3))
            sort = io(b, 23.0, 24.4, 3)
            slot = mix(j, rank, sort)
            s = TILE * k
            X, Y = mix((x - s / 2, y - s / 2), (q["lx"], q["ly"] + slot * (q["rh"] + q["gap"])), grow)
            # Rows pass one another on separate tracks.
            X += math.sin(sort * math.pi) * (rank - j) * -26 * (1 if g.wide else .6)
            w, h = mix((s, s), (q["lw"], q["rh"]), grow)
            fixed = out(b, 27.6, 28.5, 3) if rank == 0 else 0
            calm = out(b, 28.9 + rank * .22, 29.5 + rank * .22) if rank else 0
            seen = clamp(pop) if b < 16 else 1  # ordinary until the data reaches it
            base = blend(TB, INK, seen)
            if grow:  # a paper-thin edge keeps passing rows apart
                e = 5 * grow
                g.rect(X - e, Y - e, w + 2 * e, h + 2 * e, GRAY)
            g.rect(X, Y, w, h, base)
            if fixed:
                g.rect(X, Y, w * fixed, h, LIME)
            sq = mix(10 * k, q["rh"] * .46, grow)
            px, py = mix(6 * k, 32, grow), mix(7 * k, q["rh"] * .27, grow)
            tag = blend(RED, "#77776f", calm) if rank else blend(RED, INK, fixed)
            g.rect(X + px, Y + py, sq, sq, tag)
            fg = INK if fixed > .5 else blend(INK, PAPER, seen)
            if grow < .5:
                g.rect(X + 6 * k, Y + 27 * k, 40 * k, 4 * k, fg, 1 - 2 * grow)
                g.rect(X + 6 * k, Y + 37 * k, 26 * k, 4 * k, fg, .6 * (1 - 2 * grow))
            num = out(b, 24.4 + rank * .22, 24.9 + rank * .22)
            if grow > .6:
                a = ph(grow, .6, 1)
                with g.clip(X, Y, w, h):
                    if fixed > .15:
                        g.icon("check", X + px + sq / 2, Y + py + sq / 2, sq * .66, LIME, p=ph(b, 28.0, 28.6))
                    elif num:
                        g.text(str(rank + 1), X + px + sq / 2, Y + py + sq * .77, sq * .76 * num, INK if rank and calm < .5 or not rank else PAPER, 700, .5)
                    tx = X + px + sq + 32
                    if g.wide:
                        g.text(title, tx, Y + h * .5 + 15, 42, fg, 600, alpha=a)
                        g.text(host, X + w - 34, Y + h * .5 + 11, 30, fg, 400, 1, mono=True, alpha=a * .7)
                    else:
                        g.text(title, tx, Y + h * .5 - 4, 46, fg, 600, alpha=a)
                        g.text(host, tx, Y + h * .5 + 48, 34, fg, 400, mono=True, alpha=a * .7)
        # Links between rows: each gap depends on the one above it.
        if 24.6 < b < 30.7:
            lx = q["lx"] + 32 + q["rh"] * .23
            for n in range(4):
                y0 = q["ly"] + n * (q["rh"] + q["gap"]) + q["rh"]
                gp = q["gap"]
                p = out(b, 25.2 + n * .25, 25.7 + n * .25)
                cut = out(b, 28.6 + n * .22, 29.1 + n * .22)
                hh = (gp + 2) * p
                g.rect(lx - 9 - 60 * cut * (1 if n % 2 else -1), y0 - 1 + 40 * inn(cut, 0, 1), 18, hh, RED, 1 - cut)

    size = q["size"]

    def head(s, a, z, accent=None):
        g.words(s, g.cx, q["head"], g.fit(s, size, g.core), INK, t, a * B, end=z * B, gap=.055, accent=accent)
    head("Follow the customer data.", 9.3, 15.0)
    head("Five sit on its route.", 15.6, 20.0)
    head("Put those in order.", 21.4, 26.6)
    head("Fix the first one.", 27.2, 30.8)
    head("The way in is closed.", 32.6, 40)
    g.endcard(t, SECONDS - 2.8, "techanv.com/fix-first", "Fix what matters first.")


def along_near(pts, c, r):
    """Route fraction for a chip that may sit a little off the line."""
    best = (9e9, 0)
    acc = lengths(pts)
    for i, (a, b_) in enumerate(zip(pts, pts[1:])):
        p = clamp(c, min(a[0], b_[0]), max(a[0], b_[0])), clamp(r, min(a[1], b_[1]), max(a[1], b_[1]))
        d = math.dist(p, (c, r))
        if d < best[0]:
            best = (d, (acc[i] + math.dist(a, p)) / acc[-1])
    return best[1]


BLUR = [(0, .85, 4), (2.4 * B, 3.6 * B, 4)]
CUES = [(1.0 * B, "whoosh", -14, -.2), (4.0 * B, "thud", -9, 0), (9.6 * B, "sweep", -15, -.4),
        (15.2 * B, "shuffle", -13, 0), (17.5 * B, "error", -12, 0), (20.6 * B, "whoosh", -13, 0),
        (21.3 * B, "thud", -12, 0), (23.7 * B, "shuffle", -13, 0),
        *[((24.4 + n * .22) * B, "tick", -17, -.2 + .1 * n) for n in range(5)],
        (27.6 * B, "click", -10, 0), (28.1 * B, "ok", -13, 0), (28.7 * B, "slam", -10, 0),
        (31.2 * B, "whoosh", -14, 0), (33.6 * B, "slam", -9, 0), (35.6 * B, "thud", -10, 0), (38.3 * B, "thud", -10, 0)]
PAGE = dict(
    order=8, name="Fix first", title="Hundreds of findings. Start with one.",
    description="A 21-second film on how a TechAnv security review maps sensitive data and turns a wall of findings into a prioritized list.",
    poster=26.2 * B, poster_tall=26.2 * B,
    intro="A scanner lists everything it can see and marks most of it urgent. This film shows how we decide what your engineers should fix first.",
    beats=[(7 * B, "A wall of findings", "Scan results arrive as one long list. When every item carries the same label, the label stops helping."),
           (19.8 * B, "The route of the data", "We map where sensitive data travels, then look for the findings that sit along that route."),
           (30.2 * B, "A short, ordered list", "Your engineers get prioritized next steps. In this example, closing the first gap cuts the path to the other systems.")],
    sections=[("What a review covers", "We review your network and web applications, map where sensitive data travels and help your team fix the most important gaps first."),
              ("Start small", "A review can focus on a single application, integration or architecture decision. That is often enough to show where the next hour of engineering time should go."),
              ("What to bring to the first call", "Tell us what your team is trying to do and where you’re getting stuck. Please keep credentials and private data out of your message.")],
    links=[("TechAnv services", "https://techanv.com/#services"), ("Questions before we start", "https://techanv.com/#faq")],
    cta="Security review",
    transcript=["Every finding says high.", "Follow the customer data.", "Sign-up form, Web app, Orders API, Customer database, Nightly export", "Five sit on its route.",
                "Put those in order.", "1. Admin API open to the internet", "2. Shared database password", "3. Export folder open to all staff",
                "4. Reset links never expire", "5. Upload type not checked", "Fix the first one.", "The way in is closed.", "Fix what matters first."],
    note="The systems, findings and ranking are invented for this film. They illustrate how a review is prioritized and do not describe a client.")
