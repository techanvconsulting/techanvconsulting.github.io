"""TechAnv AI. A visitor's message travels far away, then the machine that answers it comes home."""
from kit import *

SLUG = "run-it-yourself"
B = 60 / 93.0  # one beat of the score
T1, T2, T3, T4, T5, T6, T7 = (B * k for k in (4, 8, 12, 16, 20, 24, 28))
SECONDS = round(T7 + 2.8, 2)
CUTS = [T2, T3]
BLUR = [(T1, T1 + .5, 4), (T3 + .25, T3 + 1.5, 4), (T5, T5 + .8, 4)]
DARK, PANEL, LINE = "#262626", "#e9e8e3", "#dad9d3"

MUSIC = dict(file="wallpaper.mp3", start=B * 32 + .01, db=0, fade_out=1.6, duck=[(T3, 5, .4), (T5 + .42, 5, .4)])
CUES = [(.10, "key", -17, .2), (.22, "key", -18, .2), (.34, "key", -17, .2), (B, "click", -11, .3),
        (T1 + .25, "whoosh", -10, .4), (T1 + 1.3, "thud", -11, .5),
        (T2 + .45, "tick", -14, .2), (T2 + .95, "tick", -14, .2), (T2 + 1.45, "tick", -14, .2),
        (T3 + .75, "sweep", -9, 0), (T3 + 1.5, "slam", -10, .3),
        (T4 + B, "tick", -12, 0), (T4 + 2 * B, "tick", -12, 0), (T4 + 1.1, "ok", -14, -.2),
        (T5 + .3, "whoosh", -12, 0), (T5 + .42, "thud", -10, 0), (T5 + 1.5, "tick", -12, .2),
        (T6, "shuffle", -13, 0), (T6 + .42, "thud", -11, 0), (T7 + .2, "whoosh", -11, 0), (T7 + .42, "slam", -13, 0)]


# ---- the world: a page at the origin, a machine a long way off --------------
class World:
    def __init__(self, g):
        w = self.wide = g.wide
        self.pw, self.ph = (1360, 740) if w else (900, 980)
        self.far = (5000, -700) if w else (260, -2700)
        self.near = (1230, 0) if w else (0, -920)
        self.box = 620 if w else 560
        self.r0 = (-1150, -900, 1150, 800) if w else (-680, -1200, 680, 1200)
        self.rs = (-800, -470, 800, 470) if w else (-530, -570, 530, 570)
        self.r1 = (-800, -470, 1660, 470) if w else (-530, -1290, 530, 570)
        self.cam_a = (0, -70, 1.) if w else (0, 60, 1.)
        self.cam_b = (2500, -200, .245) if w else (110, -1347, .245)
        self.cam_c = (430, 10, .68) if w else (0, -325, .58)
        # chat panel, inside the page
        self.cw, self.ch = (540, 610) if w else (740, 680)
        self.chx, self.chy = (self.pw / 2 - self.cw - 36, self.ph / 2 - self.ch - 36) if w else (-self.cw / 2 + 48, self.ph / 2 - self.ch - 36)
        self.bub = 430 if w else 540
        self.bh = 86 if w else 106
        self.fs = 40 if w else 50
        self.msg = (self.chx + self.cw - 28 - self.bub / 2, self.chy + 150)


def zoom(a, b, p):
    """Move between two cameras with a constant-looking change of scale."""
    z = a[2] * (b[2] / a[2]) ** p
    q = p if abs(a[2] - b[2]) < 1e-6 else (1 / a[2] - 1 / z) / (1 / a[2] - 1 / b[2])
    return mix(a[0], b[0], q), mix(a[1], b[1], q), z


def camera(w, t):
    if t < T1:
        x, y, z = w.cam_a
        return x, y, z * (1 + .03 * io(t, B, T1, 2))
    if t < T2:
        a = (w.cam_a[0], w.cam_a[1], 1.03)
        return zoom(a, w.cam_b, io(t, T1, T1 + 1.15))
    if t < T4:
        return zoom(w.cam_b, w.cam_c, io(t, T3 + .55, T3 + 1.6))
    end = (*w.near, 3.9 if w.wide else 4.1)
    return zoom(w.cam_c, end, io(t, T5, T5 + .42, 2.4))


def bez(a, c, b, p):
    return tuple((1 - p) ** 2 * i + 2 * p * (1 - p) * j + p * p * k for i, j, k in zip(a, c, b))


def bubble(g, x, y, w, h, s, size, fill, color, alpha=1.):
    g.rect(x - w / 2, y - h / 2, w, h, fill, alpha, r=h * .34)
    if s:
        g.text(s, x, y + size * .35, size, color, 560, .5, alpha=alpha)


def page(g, w, t):
    x, y, pw, ph_ = -w.pw / 2, -w.ph / 2, w.pw, w.ph
    g.rect(x, y, pw, ph_, "#ffffff", r=20)
    g.rect(x, y, pw, ph_, LINE, r=20, stroke=3)
    g.circle(x + 66, y + 47, 18, INK)
    g.rect(x + 100, y + 38, 120, 18, INK, r=9)
    for i in range(3 if g.wide else 2):
        g.rect(x + pw - 150 - 150 * i, y + 38, 110, 18, LINE, r=9)
    g.line(x, y + 92, x + pw, y + 92, LINE, 3)
    # page content behind the chat
    g.rect(x + 50, y + 140, 540, 52, INK, r=6)
    g.rect(x + 50, y + 210, 390, 52, INK, r=6)
    rows = ((520, 306), (560, 340), (430, 374)) if g.wide else ((520, 292),)
    for a, b in rows:
        g.rect(x + 50, y + b, a, 16, LINE, r=8)
    if g.wide:
        for i in range(2):
            g.rect(x + 50 + 330 * i, y + 440, 300, 240, PANEL, r=12)
            g.rect(x + 74 + 330 * i, y + 610, 170, 16, LINE, r=8)
            g.rect(x + 74 + 330 * i, y + 640, 110, 16, LINE, r=8)
    # chat
    cx, cy, cw, ch = w.chx, w.chy, w.cw, w.ch
    g.rect(cx + 4, cy + 14, cw, ch, INK, .16, r=26, blur=20)
    g.rect(cx, cy, cw, ch, PAPER, r=26)
    g.rect(cx, cy, cw, ch, LINE, r=26, stroke=3)
    with g.clip(cx, cy, cw, 80, 0):
        g.rect(cx, cy, cw, 120, INK, r=26)
    g.text("Ask us anything", cx + 30, cy + 53, w.fs * .9, PAPER, 560)
    q = "Where is my order?"
    typed = q[:min(len(q), 9 + int(ph(t, 0, .4) * 9.99))] if t < B else ""
    iy = cy + ch - 96
    g.rect(cx + 24, iy, cw - 48, 72, "#ffffff", r=36)
    g.rect(cx + 24, iy, cw - 48, 72, LINE, r=36, stroke=3)
    if typed:
        g.text(typed, cx + 52, iy + 47, w.fs, INK, 500)
    else:
        g.rect(cx + 52, iy + 28, 120, 16, LINE, r=8)
    press = 1 - .16 * math.sin(math.pi * ph(t, B - .06, B + .12))
    with g.group(cx + cw - 60, iy + 36, press):
        g.circle(0, 0, 28, LIME)
        g.icon("arrow", 0, 0, 28, INK)
    # the question, until it lifts away
    mx, my = w.msg
    if B <= t < T1:
        p, lift = out(t, B, B + .3), io(t, T1 - B, T1, 2)
        sy = mix(iy + 36, my, p) - 26 * lift
        with g.group(mx - 14 * lift, sy, 1 + .1 * lift, rot=-3 * lift):
            if lift:
                g.rect(-w.bub / 2 + 16 * lift, -w.bh / 2 + 34 * lift, w.bub, w.bh, INK, .25 * lift, r=26, blur=14)
            bubble(g, 0, 0, w.bub, w.bh, q, w.fs, LIME, INK)
        for i in range(3):  # the reply that has not come
            a = ph(t, B + .35, B + .5)
            g.circle(cx + 62 + 30 * i, my + 105, 8 + 3 * max(0, math.sin((t - B) * 9 - i)), SOFT, a)
    if t >= T1:
        # where it used to be
        home = ph(t, T4 + .1, T4 + .3)
        g.rect(mx - w.bub / 2, my - w.bh / 2, w.bub, w.bh, LINE, 1 - home, r=26, stroke=4)
        if home:
            bubble(g, mx, my, w.bub, w.bh, q, w.fs, LIME, INK, home)
        if t > T4 + 1.1:
            p = out(t, T4 + 1.1, T4 + 1.4)
            aw = w.bub * 1.02
            with g.group(cx + 28 + aw / 2, my + 110 + 24 * (1 - p), .9 + .1 * p, alpha=p):
                bubble(g, 0, 0, aw, w.bh, "It arrives on Thursday.", w.fs * .92, INK, PAPER)


def machine(g, x, y, s, flip, lamp=0., seam=0.):
    """The box that answers. flip 0 shows a lock, 1 TechAnv AI. seam 1 shows only the line it opens on."""
    sx = abs(math.cos(math.pi * flip)) if 0 < flip < 1 else 1
    with g.group(x, y, sx=max(.02, sx), sy=1):
        g.rect(-s / 2, -s / 2, s, s, DARK, r=s * .05)
        g.rect(-s / 2, -s / 2, s, s, blend(SOFT, LIME, flip), r=s * .05, stroke=s * .016)
        if flip < .5:
            g.icon("lock", 0, 0, s * .34, SOFT)
        else:
            with g.group(alpha=1 - seam):
                g.wordmark(0, -s * .06, s * .76, PAPER)
                g.text("AI", 0, s * .24, s * .2, blend(PAPER, LIME, lamp), 600, .5)
            g.rect(-s * .002, -s / 2 * seam, s * .004, s * seam, LIME, seam)


def world(g, w, t):
    X, Y, z = camera(w, t)
    g.fill(BLACK)

    def scr(p):
        return g.cx + (p[0] - X) * z, g.cy + (p[1] - Y) * z
    grow = io(t, T3 + .75, T3 + 1.5) if t >= T3 else 0
    R = mix(mix(w.r0, w.rs, io(t, T1, T1 + 1.15)), w.r1, grow)
    carry = io(t, T3 + .4, T3 + 1.5, 3.4) if t >= T3 else 0
    bx = mix(w.far, w.near, carry)
    bs = mix(900, w.box, carry)
    a = w.msg
    # the entry side of the machine
    b = (bx[0] - bs / 2, bx[1]) if w.wide else (bx[0], bx[1] + bs / 2)
    bend = (-900 if w.wide else 1100) * (1 - carry)
    mid = ((a[0] + b[0]) / 2 + (0 if w.wide else bend), (a[1] + b[1]) / 2 + (bend if w.wide else 0))
    with g.group(g.cx - X * z, g.cy - Y * z, z):
        g.rect(R[0], R[1], R[2] - R[0], R[3] - R[1], PAPER, r=min(60, 20 / z))
        if t < T5 + .35:
            page(g, w, t)
        if t >= T1:
            head = io(t, T1, T1 + 1.3, 2.4) if t < T2 else 1
            pts = [bez(a, mid, b, head * i / 60) for i in range(61)]
            # On the way home, the line shortens with the trip.
            if t < T4 + .05:
                g.poly(pts, LIME, 5 / z, alpha=.9 * (1 - ph(t, T4 - .25, T4)))
            if t >= T1 + .7:
                machine(g, *bx, bs, ph(t, T3 + .05, T3 + .4) if t >= T3 else 0, ph(t, T4 - .2, T4), out(t, T5 + .08, T5 + .34, 3))
            if t < T3:
                q = pts[-1]
                k = mix(1.1, 2.7 if w.wide else 2.6, ph(head, 0, .5)) * (1 - inn(t, T1 + 1.2, T1 + 1.36))
                for j in range(1, 6):  # everything asked afterwards follows it
                    h = io(t, T1 + .35 + j * .27, T1 + 1.75 + j * .27, 2)
                    if 0 < h < 1:
                        p = bez(a, mid, b, h)
                        g.rect(p[0] - 150, p[1] - 55, 300, 110, LIME, .9, r=46)
                if k > .02:
                    with g.group(*q, k, rot=-3):
                        bubble(g, 0, 0, w.bub, w.bh, "Where is my order?", w.fs, LIME, INK)
            elif T4 < t < T5:
                for j in range(4):  # the trip is now a short hop, there and back
                    h = ph(t, T4 + .1 + j * .55, T4 + .55 + j * .55)
                    if 0 < h < 1:
                        q = h if j % 2 == 0 else 1 - h
                        p = mix((w.pw / 2 + 10, 40), (b[0], 40), q) if w.wide else mix((60, -w.ph / 2 - 10), (60, b[1]), q)
                        g.circle(*p, 24, LIME if j % 2 == 0 else INK)
                        g.circle(*p, 24, INK, stroke=4)
    return scr, R, z, bx, bs


def headline(g, t, s, start, end, color, y=None, size=None, accent=None):
    size = size or (84 if g.wide else 72)
    g.words(s, g.cx, y or (158 if g.wide else 300), g.fit(s, size, g.W * .88), color, t, start, end=end, accent=accent)


# ---- close on the machine ---------------------------------------------------
ASKED = ("Where is my order?", "I moved. Here is my address.", "My invoice looks wrong.")


def inside(g, t):
    g.fill(BLACK)
    u = t - T2
    s = 640 if g.wide else 760
    drift = 1 + .05 * out(t, T2, T3, 2)
    bx, by = (mix(1390, 960, io(t, T2 + 1.5, T2 + 1.95)), 620) if g.wide else (540, 820)
    s *= drift
    g.rect(bx - s / 2, by - s / 2, s, s, DARK, r=32)
    for i, m in enumerate(ASKED):
        lane = by + (i - 1) * 165
        size = 40 if g.wide else 42
        w = g.width(m, size, 560) + 76
        p = io(t, T2 - .35 + i * .5, T2 + .75 + i * .5, 1.35)
        if g.wide:
            x, y = mix(-120 - w * .3 + (330 if i == 0 else 0), bx + 40, p), lane
            edge = bx - s / 2
            with g.clip(0, 0, edge, g.H):
                bubble(g, x, y, w, 92, m, size, LIME, INK)
        else:
            x, y = bx, mix(2000 - (460 if i == 0 else 0), lane, p)
            edge = by + s / 2
            with g.clip(0, edge, g.W, g.H - edge):
                bubble(g, x, y, w, 96, m, size, LIME, INK)
        # Past the wall every word turns into a bar.
        q = out(t, T2 + .32 + i * .5, T2 + .85 + i * .5)
        g.rect(bx - s * .39, lane - 40, s * .78 * q, 80, "#3a3a3a", r=6)
        g.rect(bx - s * .39, lane - 40, s * .78 * q, 80, LIME, .75 * (1 - ph(t, T2 + .5 + i * .5, T2 + 1.05 + i * .5)) * ph(q, 0, .1), r=6)
    g.rect(bx - s / 2, by - s / 2, s, s, SOFT, r=32, stroke=7)
    lock = ph(t, T2 + 1.75, T2 + 1.95)
    if lock:
        with g.group(bx, by, mix(1.35, 1, out(t, T2 + 1.75, T2 + 2.05)), alpha=lock):
            g.circle(0, 0, 118, BLACK)
            g.icon("lock", 0, 4, 128, PAPER)
    headline(g, t, "You can’t see inside.", T2 + .1, None, PAPER)


# ---- open it ----------------------------------------------------------------
CODE = (("# when a visitor asks something", 1), ("def reply(question):", 0), ("    pages = site.search(question)", 0),
        ("    answer = model.write(question, pages)", 0), ("    history.save(question, answer)", 2), ("    return answer", 0))
TOOLS = ("AI agents", "Content tools", "Analytics")


def opened(g, t):
    g.fill(LIME)
    size = 48 if g.wide else 36
    lh = 86 if g.wide else 92
    x0 = g.cx - g.width(CODE[3][0], size, mono=True) / 2
    y0 = 400 if g.wide else 640
    pull = io(t, T6, T6 + .42)
    # three bars that the listing folds into
    bh, gap = (180, 26) if g.wide else (230, 30)
    W = 1180 if g.wide else 900
    top = 330 if g.wide else 560
    for i, (s, kind) in enumerate(CODE):
        a = T5 + .44 + i * .09
        y = y0 + i * lh
        w = g.width(s.strip(), size, mono=True)
        ind = (len(s) - len(s.strip())) * size * .6
        if pull <= 0:
            p = out(t, a, a + .3)
            if p <= 0:
                continue
            if kind == 2:
                h = out(t, T5 + 1.45, T5 + 1.75)
                g.rect(x0 + ind - 18, y - size * 1.05, (w + 36) * h, size * 1.5, INK, r=8)
                c = INK
            else:
                c = "#4a6a10" if kind == 1 else INK
            with g.clip(x0 - 30, y - size * 1.2, (w + ind + 80) * p, size * 1.8):
                g.text(s, x0, y, size, c, 500, mono=True)
                if kind == 2:
                    with g.clip(x0 + ind - 18, y - size * 1.05, (w + 36) * h, size * 1.5):
                        g.text(s, x0, y, size, PAPER, 500, mono=True)
        elif pull < 1:
            j = i // 2
            by = top + j * (bh + gap) + (i % 2) * bh / 2
            g.rect(mix(x0 + ind, g.cx - W / 2, pull), mix(y - size * .8, by, pull), mix(w, W, pull),
                   mix(size, bh / 2 + 1, pull), INK)
    if t > T6 + .3:
        for j, s in enumerate(TOOLS):
            a = T6 + .32 + j * .16
            p = out(t, a, a + .32)
            sz = 92 if g.wide else 96
            beat = T6 + (1 + j) * B
            on = out(t, beat, beat + .16) * (1 - io(t, beat + B * .9, beat + B * 1.2, 2))  # each bar steps forward on its beat
            if pull >= 1:
                grow = on * (110 if g.wide else 60)
                g.rect(g.cx - W / 2 - grow, top + j * (bh + gap), W + 2 * grow, bh, blend(INK, PAPER, on))
            with g.clip(g.cx - W / 2, top + j * (bh + gap), W, bh):
                g.text(s, g.cx, top + j * (bh + gap) + bh / 2 + sz * .35 + 70 * (1 - p), sz, blend(LIME, INK, on), 600, .5, alpha=ph(t, a, a + .12))
    if t < T6:
        headline(g, t, "You can read the code.", T5 + .6, T6 - .16, INK)
        p = out(t, T5 + 1.55, T5 + 1.85)
        s = "Saved on the server you chose"
        yy = y0 + 6 * lh + (40 if g.wide else 60)
        g.text(s, g.cx, yy + 20 * (1 - p), 44 if g.wide else 46, INK, 560, .5, alpha=p)
    else:
        headline(g, t, "Open source, for your website.", T6 + .3, None, INK)


def scene(g, t):
    w = World(g)
    end = SECONDS - 2.8
    if t < T2 or T3 <= t < T5 + .42:
        scr, R, z, bx, bs = world(g, w, t)
        if t < T1:
            headline(g, t, "A customer asks your website.", -.32, T1 - .16, INK)
        elif t < T2:
            low = 940 if g.wide else 300
            headline(g, t, "Often their message leaves your site.", T1 + .7, None, PAPER, low, 76)
            a = out(t, T1 + 1.0, T1 + 1.3)
            x, y = scr((0, w.rs[3]))
            g.text("Your website", x, y + 56, 36, PAPER, 520, .5, alpha=a)
            x, y = scr((bx[0], bx[1] + (bs / 2 if g.wide else -bs / 2)))
            g.text("A third party", x, y + (58 if g.wide else -30), 36, PAPER, 520, .5, alpha=a)
        elif t < T4:
            headline(g, t, "Host TechAnv AI yourself.", T3 + .15, T4 - .16, PAPER, accent={1: LIME, 2: LIME})
        elif t < T5 + .1:
            headline(g, t, "You choose where it runs.", T4 + .02, T5 - .1, PAPER)
            i = min(2, int((t - T4) / B))
            s = ("On your own server", "In your cloud account", "In your office")[i]
            a = T4 + i * B
            y = scr((0, R[3]))[1] + (100 if g.wide else 92)
            p = out(t, a, a + .22) if i else 1
            size = 54 if g.wide else 56
            wd = g.width(s, size, 560) + 80
            ga = 1 - ph(t, T5 - .05, T5 + .08)
            g.rect(g.cx - wd / 2, y - size * 1.12, wd, size * 1.65, LIME, ga, r=10)
            g.text(s, g.cx, y + 14 * (1 - p), size, INK, 560, .5, alpha=ph(p, 0, .4) * ga)
    elif t < T3:
        inside(g, t)
    else:
        opened(g, t)
        d = io(t, T5 + .42, T5 + .82, 2.6)
        if d < 1:  # the machine's own face parts down the middle
            for sgn in (-1, 1):
                with g.group(sgn * g.W / 2 * d, 0):
                    with g.clip(0 if sgn < 0 else g.cx, 0, g.cx, g.H):
                        g.rect(0, 0, g.W, g.H, DARK)
                        g.rect(g.cx - 5, 0, 10, g.H, LIME)
    g.endcard(t, end, "techanv.com/run-it-yourself", "Run it yourself.")


PAGE = dict(
    order=10, name="TechAnv AI", title="Run the AI on your website yourself.",
    description="TechAnv AI is an open-source platform for adding AI agents, content tools and analytics to websites. Host it where you choose.",
    poster=T4 + 1.7, poster_tall=T4 + 1.7,
    intro="Adding an AI assistant to a website often means sending customer conversations to a third party. TechAnv AI gives developers the option to host the platform themselves.",
    beats=[(T1 + 2.2, "The message leaves", "A visitor types into your page. With many hosted assistants, that text is processed and stored on systems you don’t run."),
           (T4 + 1.7, "The platform comes home", "Host TechAnv AI on infrastructure you control. The conversation stays between your website and the server you picked."),
           (T5 + 2.2, "The code is open", "Developers can inspect the code behind each integration, including what gets saved and where.")],
    sections=[("What it adds to a website", "AI agents that talk to visitors, tools for working on content, and analytics. All three belong to one open-source platform."),
              ("Before you host it", "Running the platform yourself means you also look after updates, backups and access. We can review your setup, choose a model with you and plan the deployment.")],
    links=[("Visit TechAnv AI", "https://ai.techanv.com"), ("TechAnv on GitHub", "https://github.com/techanvconsulting")],
    cta="Hosting TechAnv AI",
    transcript=["A customer asks your website.", "Where is my order?", "Often their message leaves your site.", "You can’t see inside.",
                "Host TechAnv AI yourself.", "You choose where it runs.", "On your own server. In your cloud account. In your office.",
                "It arrives on Thursday.", "You can read the code.", "Saved on the server you chose", "Open source, for your website.",
                "AI agents. Content tools. Analytics.", "Run it yourself.", "techanv.com/run-it-yourself"],
    note="The website, chat window, customer messages and code listing are illustrations. They do not show the actual TechAnv AI interface or source.",
)
