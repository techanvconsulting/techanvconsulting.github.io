"""Zero trust, seen from above. One stolen password walks the same path through two buildings."""
import math

from kit import *

SLUG = "zero-trust"
B = 60 / 98.9
SECONDS = 22.2
END = SECONDS - 2.8
DEEP = "#3654d8"


def b(n):
    return n * B


ROOMS = [("Email", 0, -1), ("Contracts", 0, 1), ("Payroll", 1, -1), ("Backups", 1, 1),
         ("Code", 2, -1), ("Customers", 2, 1), ("Finance", 3, -1), ("Legal", 3, 1)]
PAY = 2
TARGET = 2  # room the camera visits


class Plan:
    """Rooms on both sides of a corridor. u runs along the corridor, v across it."""

    def __init__(self, wide):
        self.wide = wide
        self.ru, self.rd, self.cw, self.dw = (330, 212, 130, 92) if wide else (236, 300, 150, 92)
        self.U = 4 * self.ru
        self.ox, self.oy = (300, 612) if wide else (540, 1400)

    def P(self, u, v):
        return (self.ox + u, self.oy + v) if self.wide else (self.ox + v, self.oy - u)

    def box(self, i, sep):
        _, c, s = ROOMS[i]
        du, dv = (c - 1.5) * 26 * sep, s * 40 * sep
        v0 = s * self.cw / 2 + dv
        return c * self.ru + du, (c + 1) * self.ru + du, v0, v0 + s * self.rd, s

    def door(self, i, sep):
        u0, u1, v0, _, _ = self.box(i, sep)
        return (u0 + u1) / 2, v0


def walk(L, depth):
    """Route visiting each room in turn. depth(i) says how far past the door it gets."""
    pts, hits = [(-190 if L.wide else -160, 0)], []
    for i in range(8):
        u, v0 = L.door(i, depth.sep)
        s = ROOMS[i][2]
        if i % 2 == 0:
            pts.append((u, 0))
        pts.append((u, v0 + s * depth(i)))
        hits.append(len(pts) - 1)
        pts.append((u, 0))
    d = [0]
    for p, q in zip(pts, pts[1:]):
        d.append(d[-1] + math.dist(p, q))
    return pts, d, [d[h] for h in hits]


class Inside:
    sep = 0

    def __call__(self, i):
        return 70


class Refused:
    sep = 1

    def __call__(self, i):
        return 70 if i == PAY else -34


def at(pts, d, s):
    for k in range(1, len(d)):
        if s <= d[k]:
            return mix(pts[k - 1], pts[k], (s - d[k - 1]) / (d[k] - d[k - 1]))
    return pts[-1]


def trail(g, L, pts, d, s, color, width):
    out_, k = [pts[0]], 1
    while k < len(d) and d[k] < s:
        out_.append(pts[k])
        k += 1
    out_.append(at(pts, d, s))
    g.poly([L.P(*p) for p in out_], color, width)


def uvrect(g, L, u0, v0, u1, v1, color, alpha=1.):
    x0, y0 = L.P(u0, v0)
    x1, y1 = L.P(u1, v1)
    g.rect(min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0), color, alpha)


def plan(g, L, doors, floods, sep, front, wrap, labels=1., guard=None):
    """guard[i]: 0..1 strength of the refusal bar in front of a shut door."""
    dw = L.dw
    uvrect(g, L, 0, -L.cw / 2 - 40 * sep, L.U, L.cw / 2 + 40 * sep, DEEP, .55 * (1 - sep))
    for i, (name, c, s) in enumerate(ROOMS):
        u0, u1, v0, v1, _ = L.box(i, sep)
        um = (u0 + u1) / 2
        uvrect(g, L, u0, v0, u1, v1, DEEP)
        f = floods[i]
        x0, y0 = L.P(u0, v0)
        x1, y1 = L.P(u1, v1)
        if f > 0:
            with g.clip(min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0)):
                g.circle(*L.P(um, v0), f * math.hypot(L.ru, L.rd) * 1.02, BLACK)
        # desks
        ink = blend(BLUE, PAPER, .22)
        for k in range(2):
            du = (u0 + 34 + k * (L.ru - 68 - 74))
            uvrect(g, L, du, v1 - s * 26, du + 74, v1 - s * 58, ink, .8)
        X, Y = L.P(*((um, v0 + s * 122) if L.wide else (um + 58, v0 + s * 142)))
        g.text(name, X, Y + 12, 32 if L.wide else 36, PAPER, 600, .5, alpha=labels)
        # walls: a path from one door jamb, round the room, to the other
        J = [(um + dw / 2, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0), (um - dw / 2, v0)]
        xy = [L.P(*p) for p in J]
        g.poly(xy, PAPER, 6)
        # The heavy outer wall owns the far edge (and the end edges). wrap spreads it round each room.
        seg = [math.dist(a, q) for a, q in zip(J, J[1:])]
        tot = sum(seg)
        lo = seg[0] + seg[1] if c < 3 else seg[0]
        hi = sum(seg[:3]) if c > 0 else sum(seg[:4])
        lo, hi = mix(lo, 0, wrap), mix(hi, tot, wrap)
        path = skia.Path()
        path.moveTo(*xy[0])
        for p in xy[1:]:
            path.lineTo(*p)
        piece = skia.Path()
        skia.PathMeasure(path, False).getSegment(lo, hi, piece, True)
        g.path(piece, PAPER, 16)
        # door leaf, hinged on one jamb, swinging into the room
        a = doors[i] * math.radians(82)
        h = (um - dw / 2, v0)
        tip = (h[0] + dw * math.cos(a), h[1] + s * dw * math.sin(a))
        g.poly([L.P(*h), L.P(*tip)], PAPER, 9)
        if guard and guard[i] > 0:
            k = guard[i]
            for j in range(3):
                w = dw * (.5 if j == 2 else .95) * k
                v = v0 - s * (16 + 13 * j)
                uvrect(g, L, um - w / 2, v, um + w / 2, v - s * 8, PAPER)
    # corridor ends: solid back wall, front wall with the only guarded door
    e = 1 - wrap
    if e > .12:
        h = L.cw / 2
        g.poly([L.P(L.U, -h), L.P(L.U, -h + 2 * h * e)], PAPER, 16)
        for q in (-1, 1):
            g.poly([L.P(0, q * h), L.P(0, q * (h - (h - 42) * e))], PAPER, 16)
        a = front * math.radians(84)
        g.poly([L.P(0, -42), L.P(84 * math.sin(a), -42 + 84 * math.cos(a))], PAPER, 14, alpha=ph(e, 0, .5))


def thief(g, x, y, r=21):
    g.circle(x, y, r + 7, PAPER)
    g.circle(x, y, r, BLACK)


def chip(g, x, y, s, size=34, alpha=1.):
    w = g.width(s, size, 500, True) + 44
    g.rect(x - w / 2, y - size * .95, w, size * 1.75, BLACK, alpha, r=8)
    g.text(s, x, y + size * .27, size, PAPER, 500, .5, mono=True, alpha=alpha)


def head(g, s, t, a, e, accent=None, room=None):
    big = g.fit(s, 84 if g.wide else 92, room or g.core)
    g.words(s, g.cx, 172 if g.wide else 320, big, PAPER, t, a, gap=.055, end=e, accent=accent)


def count(g, n, x=None, y=None, size=44, label="rooms reached", alpha=1.):
    x, y = x or g.cx, y or (1030 if g.wide else 1650)
    g.text(f"{n} of 8 {label}", x, y, size, PAPER, 600, .5, alpha=alpha)


def first_run(t):
    """Distance along the route in act one, including the rewind."""
    L = 1.
    s = .055 * io(t, -.3, b(1.5), 2) + .035 * io(t, b(2), b(4), 2) + .91 * ph(t, b(4), b(9)) ** 1.25
    return s * (1 - io(t, b(10.15), b(11.85), 3)) * L


def camera(g, L, z):
    """Zoom from the plan to one doorway. In vertical the building also turns so the room is up."""
    k = mix(1, 2.9 if g.wide else 4.2, z)
    d = L.door(TARGET, 1)
    x, y = L.P(*d)
    tx, ty = g.cx, (500 if g.wide else 800)
    return x, y, mix(x, tx, z), mix(y, ty, z), k, (0 if g.wide else 90 * z)


ASK = [("Who?", "Asha", "Asha’s password"), ("Which device?", "her work laptop", "unknown"), ("What for?", "payroll", "")]


def close(g, t):
    """Three checks in front of one door. First an employee, then the thief."""
    dy = 500 if g.wide else 800
    w, h, gap = (840, 82, 100) if g.wide else (900, 104, 126)
    y0 = dy + (66 if g.wide else 80)
    second = t >= b(20)
    clear = [b(17.25), b(18), b(18.75)] if not second else [b(21), 99, 99]
    size = 42 if g.wide else 46
    bump = 0
    # where the visitor stands: below the last bar it has not cleared
    low = y0 + 3 * gap + (50 if g.wide else 60)
    if not second:
        y = low + 260 * (1 - out(t, b(16.3), b(17.1)))
        for k, c in enumerate(clear):
            y = mix(y, low - (k + 1) * gap, io(t, c + .06, c + .36, 2))
        y = mix(y, dy - (150 if g.wide else 190), io(t, b(19.05), b(19.7), 2))
    else:
        y = low + 260 * (1 - out(t, b(20), b(20.7)))
        y = mix(y, low - gap, io(t, b(21) + .06, b(21) + .36, 2))
        y -= 26 * math.sin(math.pi * ph(t, b(21.8), b(22.25)))
        bump = math.exp(-7 * (t - b(22))) * math.sin((t - b(22)) * 46) * 20 if t >= b(22) else 0
    # Asked from the outside in: the visitor meets the lowest bar first.
    for k, (q, a, bad) in enumerate(ASK):
        yy = y0 + (2 - k) * gap
        enter = out(t, b(16) + k * .06, b(16) + .3 + k * .06) if not second else out(t, b(20) + k * .04, b(20) + .2 + k * .04)
        gone = inn(t, clear[k] + .02, clear[k] + .24, 2)
        ww = w * enter * (1 - gone)
        stop = second and k == 1 and t >= b(22)
        fillc, ink = (PAPER, BLACK) if stop else (BLACK, PAPER)
        x = g.cx + (bump if stop else 0)
        g.rect(x - ww / 2, yy, ww, h, fillc)
        if enter > .9 and gone < 1:
            with g.clip(x - ww / 2, yy, ww, h):
                g.text(q, x - w / 2 + 34, yy + h / 2 + size * .35, size, ink, 600)
                ask = clear[k] - .3 if clear[k] < 90 else (b(22) if k == 1 else 99)
                if t >= ask:
                    s = bad if second else a
                    ww_ = g.width(s, size, 600)
                    g.text(s, x + w / 2 - 34, yy + h / 2 + size * .35, size, ink if stop else "#9fb2ff", 600, 1)
                    if stop:
                        g.icon("cross", x + w / 2 - 34 - ww_ - 44, yy + h / 2, 44, BLACK, p=ph(t, b(22), b(22) + .16))
    if second:
        thief(g, g.cx, y, 34)
    else:
        g.circle(g.cx, y, 40, PAPER)
        g.circle(g.cx, y, 26, BLUE)


def second_route(L):
    return walk(L, Refused())


def second_dist(L, t):
    pts, d, hits = second_route(L)
    return mix(150, d[-1] - 40, ph(t, b(25.4), b(29)) ** 1.05)


def scene(g, t):
    g.fill(BLUE)
    if t >= END + .4:
        g.endcard(t, END, "techanv.com/zero-trust", "Ask at every door.")
        return
    L = Plan(g.wide)

    if t < b(16):
        pts, d, hits = walk(L, Inside())
        s = first_run(t) * (d[-1] + 60)
        if t < b(12):
            doors = [out(s, h - 170, h - 60, 2) for h in hits]
            floods = [ph(s, h - 60, h + 260) for h in hits]
            tail = ph(t, b(9), b(9.6)) * (1 - ph(t, b(10.15), b(10.5)))
            floods = [max(f, tail) for f in floods]
            front = io(t, b(1.6), b(2.1), 2) * (1 - io(t, b(11.4), b(11.85), 2))
            sep = wrap = 0
        else:
            doors, floods, front = [0] * 8, [0] * 8, 0
            wrap = io(t, b(12.3), b(14), 3)
            sep = spring(t, b(13.2), .8)
        plan(g, L, doors, floods, sep, front, wrap)
        if t < b(12):
            trail(g, L, pts, d, s, BLACK, 7)
            # redraw the path over the flooded rooms so it stays visible
            x, y = L.P(*at(pts, d, s))
            thief(g, x, y)
            if t < b(2.4):  # the password is spent at the front door
                fade = 1 - ph(t, b(2), b(2.4))
                chip(g, *((190, y + 92) if g.wide else (x + 200, max(y, 1500))), "••••••••", 34 if g.wide else 40, fade)
        n = sum(f > .15 for f in floods)
        if b(4) <= t < b(11.9):
            count(g, n)
        head(g, "One stolen password", t, -.25, b(3.75))
        head(g, "opens every door inside.", t, b(4), b(9.9))
        head(g, "Run it again.", t, b(10.1), b(12.1))
        head(g, "No more trusted inside.", t, b(12.4), b(15.35))
    if b(15.4) <= t < b(24.9):
        z = io(t, b(15.4), b(16.3), 3) * (1 - io(t, b(24), b(24.9), 3))
        g.fill(BLUE)
        x, y, tx, ty, k, rot = camera(g, L, z)
        doors = [0] * 8
        doors[TARGET] = io(t, b(18.95), b(19.35), 2) * (t < b(20))
        with g.group(tx, ty, k, rot):
            g.c.translate(-x, -y)
            plan(g, L, doors, [0] * 8, 1, 0, 1, labels=1 - ph(z, .05, .3))
        if z > .9:
            g.text("Payroll", g.cx + (190 if g.wide else 215), ty - 70, 40 if g.wide else 46, PAPER, 600, alpha=ph(z, .9, 1))
        if b(16) <= t < b(24):
            close(g, t)
        head(g, "No more trusted inside.", t, b(12.4), b(15.35))
        head(g, "Every door asks for itself.", t, b(16.3), b(19.9), room=820 if g.wide else 850)
        head(g, "A password is not enough.", t, b(20.1), b(23.85), room=820 if g.wide else 850)
    if b(24.9) <= t < b(29.7) or b(24) <= t < b(24.9):
        pts, d, hits = second_route(L)
        s = second_dist(L, t)
        if t >= b(24.9):
            doors, floods, guard = second_state(d, hits, s)
            plan(g, L, doors, floods, 1, 0, 1, guard=guard)
            trail(g, L, pts, d, s, BLACK, 7)
            x, y = L.P(*at(pts, d, s))
            thief(g, x, y)
            if t < b(26.2):
                a = 1 - ph(t, b(25.9), b(26.2))
                chip(g, *((210, y + 96) if g.wide else (780, 1510)), "•••• + laptop", 34 if g.wide else 38, a)
            count(g, sum(f > .15 for f in floods), alpha=ph(t, b(25.4), b(25.7)))
        head(g, "Steal the laptop too", t, b(24.85), b(26.9))
        head(g, "and you reach one room.", t, b(27.1), b(29.6))
    if t >= b(29.7):
        compare(g, L, t)
    g.endcard(t, END, "techanv.com/zero-trust", "Ask at every door.")


def second_state(d, hits, s):
    doors, floods = [0] * 8, [0] * 8
    guard = []
    for i, h in enumerate(hits):
        guard.append(0 if i == PAY else spring(s, h - 40, 90) if s >= h - 40 else 0)
    doors[PAY] = out(s, hits[PAY] - 170, hits[PAY] - 60, 2)
    floods[PAY] = ph(s, hits[PAY] - 60, hits[PAY] + 260)
    return doors, floods, guard


def compare(g, L, t):
    """Both buildings, same scale. The second plan steps aside to make room for the first."""
    p = out(t, b(29.7), b(30.4), 4)
    mid = L.P(L.U / 2, 0)
    k = mix(1, .6 if g.wide else .62, p)
    if g.wide:
        A, B_ = (mix(-700, 500, p), 590), (mix(mid[0], 1420, p), mix(mid[1], 590, p))
    else:
        A, B_ = (540, mix(-500, 660, p)), (540, mix(mid[1], 1255, p))
    for (x, y), old in ((B_, False), (A, True)):
        kk = (.6 if g.wide else .58) if old else k
        if not g.wide:  # lay the tall plans on their side so two fit
            rot = 90 if old else 90 * p
        else:
            rot = 0
        with g.group(x, y, kk, rot):
            g.c.translate(-mid[0], -mid[1])
            if old:
                plan(g, L, [1] * 8, [1] * 8, 0, 1, 0, labels=0)
            else:
                pts, d, hits = second_route(L)
                do, fl, gu = second_state(d, hits, d[-1])
                plan(g, L, do, fl, 1, 0, 1, labels=0, guard=gu)
    a = ph(t, b(30.1), b(30.4))
    y1 = 590 + 280 if g.wide else 0
    if g.wide:
        for x, n, s in ((500, 8, "Trusted network"), (1420, 1, "Zero trust")):
            g.text(s, x, y1, 48, PAPER, 650, .5, alpha=a)
            g.text(f"{n} of 8 rooms reached" if n > 1 else "1 of 8 rooms reached", x, y1 + 58, 38, PAPER, 500, .5, alpha=a)
    else:
        for y, n, s in ((977, 8, "Trusted network"), (1597, 1, "Zero trust")):
            g.text(f"{s}: {n} of 8 rooms", 540, y - 22, 46, PAPER, 600, .5, alpha=a)
    head(g, "Which building is yours?", t, b(29.9), None)


MUSIC = dict(file="make-funk.mp3", start=0.57 + 16 * B, db=-1, fade_out=1.6, duck=[(b(10.1), 7, .5), (b(22), 6, .5), (END, 4, .5)])
CUES = [(b(1.6), "tick", -14, -.5), (b(2.05), "thud", -11, -.5)]
CUES += [(b(4) + (b(5)) * x ** .8, "thud", -17, -.5 + .14 * i) for i, x in enumerate((.09, .2, .33, .45, .58, .71, .84, .95))]
CUES += [(b(11), "sweep", -10, 0), (b(11.85), "thud", -10, 0), (b(13.4), "slam", -13, 0), (b(16), "whoosh", -11, 0),
         (b(17.25), "tick", -13, 0), (b(18), "tick", -13, 0), (b(18.75), "tick", -12, 0), (b(19.1), "ok", -15, 0),
         (b(20), "shuffle", -13, 0), (b(21), "tick", -13, 0), (b(22), "error", -9, 0), (b(24.4), "whoosh", -12, 0),
         (b(29.8), "whoosh", -12, -.3), (END + .28, "slam", -11, 0)]
CUTS = [b(20)]
BLUR = [(b(15.5), b(16.2), 4), (b(24.1), b(24.8), 4), (b(10.4), b(11.6), 4), (b(29.7), b(30.1), 4)]

PAGE = dict(
    order=9, name="Zero trust", title="What zero trust means, seen from above",
    description="A 22 second film. One stolen password walks through a building twice. The second time, every door asks for itself.",
    poster=b(9.5), poster_tall=b(9.5),
    intro="Zero trust sounds like a product. It is a decision about doors: being inside the building stops counting as permission. This film walks one thief through the same floor plan twice.",
    beats=[(b(9.5), "Past the wall, past everything", "When the network itself is trusted, the front door is the only real check. One stolen password gets past it, and all eight rooms are open."),
           (b(18.6), "Three questions at each door", "Who are you, which device is this, and what do you need? An employee answers and walks in. The answer covers this door and no other."),
           (b(28.8), "The same walk, one room", "Take the laptop as well as the password and the thief still reaches only the room that account was allowed to use.")],
    sections=[("What the standard says", "NIST SP 800-207 describes zero trust as giving no implicit trust to an account or device because of where it sits on the network. Access is granted per session, with the least privilege needed for the task."),
              ("Where to start", "List the systems your people reach once they are on the office network or VPN. Pick the one that would hurt most, and put a check for identity, device and purpose in front of it. Then do the next one."),
              ("What it will not do", "Zero trust does not stop passwords from being stolen. It limits what a stolen one can reach, and leaves a record at every door that was tried.")],
    links=[("Zero Trust: why perimeter security is dead", "https://blog.techanv.com/post/zero-trust-perimeter-is-dead/"),
           ("NIST SP 800-207, Zero Trust Architecture", "https://csrc.nist.gov/pubs/sp/800/207/final")],
    cta="Zero trust review",
    transcript=["One stolen password opens every door inside.", "8 of 8 rooms reached", "Run it again.", "No more trusted inside.",
                "Every door asks for itself.", "Who? Asha. Which device? Her work laptop. What for? Payroll.",
                "A password is not enough.", "Who? Asha’s password. Which device? Unknown.",
                "Steal the laptop too and you reach one room.", "1 of 8 rooms reached",
                "Which building is yours?", "Trusted network: 8 of 8 rooms reached. Zero trust: 1 of 8 rooms reached.", "Ask at every door.", "techanv.com/zero-trust"],
    note="The building, its eight rooms and Asha are invented to explain the idea. Real access policies weigh more signals than three, and results depend on how they are set up.")
