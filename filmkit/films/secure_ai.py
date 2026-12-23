"""Warden. A line of code becomes the barrier that stops its own merge."""
from kit import *

SLUG = "secure-ai"
B = 60 / 142.0


def b(n):
    return n * B


SLAM, SPLIT, FIX, GATE, CLICK, END = b(12), b(18), b(24), b(30), b(37), b(44)
SECONDS = round((END + 2.8) * 60) / 60

ADDED = [
    "def fetch_invoices(account_id):", "    url = f\"{BASE}/invoices/{account_id}\"", "    res = session.get(url, timeout=10)",
    "    res.raise_for_status()", "    return [Invoice(**r) for r in res.json()]", "", "def total_due(invoices):",
    "    open_items = [i for i in invoices", "                  if not i.paid]", "    return sum(i.amount for i in open_items)", "",
    "@app.get(\"/accounts/<id>/due\")", "def due(id):", "    invoices = fetch_invoices(id)", "    return {\"due\": total_due(invoices)}", "",
    "def send_reminder(account):", "    due = total_due(fetch_invoices(account.id))", "    if due > 0:", "        mail.send(account.email, due)",
]
KEY = len(ADDED)
SECRET = 'API_KEY = "sk-EXAMPLE-fake-key-0000"'
FIXED = 'API_KEY = os.environ["API_KEY"]'
MORE = ["session = Session(api_key=API_KEY)", "", "def retry(call, times=3):", "    for n in range(times):", "        try:",
        "            return call()", "        except Timeout:", "            sleep(2 ** n)", "", "def export_csv(invoices, path):",
        "    with open(path, \"w\") as f:", "        writer = csv.writer(f)"]
LINES = ADDED + [SECRET] + MORE
RULES = ["Encryption at rest and in transit", "Access logging on intermediaries", "Application-level logging", "HTTP security headers",
         "Input validation on API parameters", "Least-privilege access policies", "Restrictive network configuration", "Application-level access control",
         "Hardening and misconfiguration", "Software supply chain security", "Secure design principles", "Domain-specific rules"]


class G:
    """Layout numbers for one format."""
    def __init__(s, g):
        w = g.wide
        s.head, s.size = (158, 88) if w else (345, 80)
        s.bar, s.barh = (232, 64) if w else (430, 78)
        s.top = s.bar + s.barh
        s.lh, s.fs = (66, 35) if w else (76, 34)
        s.x = 300 if w else 64
        s.low = g.H - (150 if w else 330)          # baseline of the line being typed
        s.slabh = 330 if w else 440
        s.floor = g.H


def typed(t, rows):
    """(line under the pen as a float, scroll in lines). Fast, a slow read on the key, fast again."""
    if t < b(6):
        n = mix(9, KEY, ph(t, 0, b(6)))
        return n, n
    if t < b(9.2):
        return KEY + ph(t, b(6), b(8)) * .999, KEY + io(t, b(8.7), b(9.2), 2)
    n = mix(KEY + 1, KEY + rows, ph(t, b(9.2), SLAM) ** 1.35)
    return n, n


def shake(t, at, amp):
    x = t - at
    return amp * math.exp(-x * 14) * math.cos(x * 95) if 0 <= x < .5 else 0


def code(g, L, s, y, n=None, ink=INK, bg=LIME, sign="+", a=1., bga=.30, squash=1.):
    """One diff row on baseline y. n = visible characters."""
    top = y - L.lh * .68 * squash
    g.rect(0, top, g.W, L.lh * squash + .6, bg, bga * a)
    with g.group(0, y, sx=1, sy=squash, alpha=1):
        if sign.strip():
            g.text(sign, L.x - (74 if g.wide else 44), 0, L.fs, ink, 500, mono=True, alpha=.55 * a)
        v = s if n is None else s[:n]
        if v.strip():
            g.text(v, L.x, 0, L.fs, ink, 500, mono=True, alpha=a)
        if n is not None and n < len(s):
            g.rect(L.x + len(v) * g.width("0", L.fs, 500, True) + 4, -L.fs * .8, L.fs * .55, L.fs, ink)


def branch(g, L, state, color, ink=PAPER, ground=INK, dy=0):
    g.rect(0, L.bar + dy, g.W, L.barh, ground)
    y = L.bar + dy + L.barh * .66
    g.text("main", L.x, y, L.fs, ink, 500, mono=True)
    w = g.width(state, L.fs, 600)
    r = g.W - (L.x if g.wide else 64)
    g.text(state, r, y, L.fs, ink, 600, 1)
    g.circle(r - w - 28, y - L.fs * .34, 10, color)


def stream(g, t):
    """Code is typed at the bottom, scrolls up and slides under main."""
    L = G(g)
    # The key line rides up until it touches main exactly at SLAM.
    rows = (L.low - (L.top + L.lh * .68)) / L.lh
    n, scroll = typed(t, rows)
    i0 = int(n)
    with g.clip(0, L.top, g.W, g.H - L.top):
        for i in range(-10, KEY + 1 + 14):
            y = L.low - (scroll - i) * L.lh
            if i > n or y < L.top - 20:
                continue
            s = MORE[i % len(MORE)] if i < 0 else LINES[i] if i < len(LINES) else MORE[(i - KEY - 1) % len(MORE)]
            chars = int((n - i) * len(s) * (1 if i == KEY else 1.5)) if i == i0 else None
            if chars is not None and chars >= len(s):
                chars = None
            if i == KEY:
                h = out(t, b(8.2), b(8.8))
                code(g, L, s, y, chars, bga=.30 * (1 - h))
                if h:
                    q = '"sk-EXAMPLE-fake-key-0000"'
                    x = L.x + g.width("API_KEY = ", L.fs, 500, True)
                    w = g.width(q, L.fs, 500, True)
                    g.rect(x - 8, y - L.lh * .56, (w + 16) * h, L.lh * .78, RED)
                    with g.clip(x - 8, y - L.lh, (w + 16) * h, L.lh * 2):
                        g.text(q, x, y, L.fs, "#ffffff", 500, mono=True)
            else:
                code(g, L, s, y, chars)
    g.rect(0, 0, g.W, L.bar, PAPER)
    branch(g, L, "Merging", LIME)
    # Lines already accepted tick along main.
    m = max(0, n - rows)
    x0, x1 = L.x + (170 if g.wide else 150), g.W - (620 if g.wide else 420)
    for j in range(40):
        x = x0 + (j * 34 + 0) - (n * 34) % 34
        if x0 <= x <= x1:
            g.rect(x, L.bar + L.barh * .42, 20, L.barh * .16, LIME, .85 if j < m + 14 else .2)
    g.words("Your AI agent writes fast.", g.cx, L.head, L.size, INK, t, -.45, end=b(5.6))
    g.words("One line holds a secret key.", g.cx, L.head, g.fit("One line holds a secret key.", L.size, g.core + 40), INK, t, b(6), end=b(11.4), gap=.06, accent={4: RED, 5: RED})


def slab(g, t):
    """The key line is now the barrier. Everything behind it piles up."""
    L = G(g)
    x = t - SLAM
    p = out(t, SLAM, SLAM + .13, 3)
    h = mix(L.lh, L.slabh, p) + 26 * math.exp(-x * 9) * math.sin(x * 40)
    dy = shake(t, SLAM, 16)
    bottom = L.top + h + dy
    # The queued change shoves at the slab on every beat and gets nowhere.
    push = sum(11 * math.exp(-(t - b(q)) * 9) * math.cos((t - b(q)) * 30) for q in (14, 15, 16, 17) if t >= b(q))
    # Rows arrive from below and compress against the slab.
    for j in range(16, -1, -1):
        s = MORE[j % len(MORE)]
        hit = SLAM + .02 + j * .055
        sq = .42 + .58 * out(t, hit + .1, hit + .75, 3)
        come = (hit - t) * 900 if t < hit else 0
        y = bottom + sum(L.lh * (.42 + .58 * out(t, SLAM + .12 + m * .055, SLAM + .77 + m * .055, 3)) for m in range(j)) + L.lh * .68 * sq + max(0, come) + max(0, 14 - push if x > .9 else 0) * ph(t, SLAM + .8, b(14))
        code(g, L, s, y, squash=sq, bga=.30 * (1 - .75 * ph(t, SLAM, SLAM + .5)), a=1 - .62 * ph(t, SLAM + .2, SLAM + .8))
    g.rect(0, 0, g.W, L.bar, PAPER)
    g.rect(0, L.top + dy, g.W, h, RED)
    branch(g, L, "Blocked", RED, dy=dy)
    c = L.top + dy + h / 2
    a = ph(t, SLAM + .05, SLAM + .12)
    z = 150 if g.wide else 124
    word = "Merge blocked"
    w = g.width(word, z)
    ic = z * .8
    x0 = g.cx - (w + ic * 1.35) / 2
    q = 1 + .10 * (1 - out(t, SLAM + .05, SLAM + .3))
    with g.group(g.cx, c - (18 if g.wide else 24), scale=q):
        g.icon("cross", x0 + ic / 2 - g.cx, 0, ic, "#ffffff", ic * .15, alpha=a)
        g.text(word, x0 + ic * 1.35 - g.cx, z * .34, z, "#ffffff", 700, alpha=a)
    d = SLAM + b(1)
    s = "gitleaks: hardcoded secret in this change"
    n = int(ph(t, d, d + .45) * len(s))
    if n:
        full = g.width(s, L.fs, 500, True)
        g.text(s[:n], g.cx - full / 2, c + (118 if g.wide else 150), L.fs, "#ffffff", 500, mono=True)
    g.words("Warden stops the merge.", g.cx, L.head, L.size, INK, t, SLAM + b(1), end=SPLIT - .16)


def rules(g, t):
    """The slab splits into the twelve blocking rules, then closes onto one line."""
    L = G(g)
    g.rect(0, 0, g.W, g.H, PAPER)
    area = (g.H - L.top) if g.wide else (1640 - L.top)
    rh = area / 12
    close = io(t, FIX - .30, FIX, 3)
    for i in range(12):
        p = out(t, SPLIT + i * .022, SPLIT + .28 + i * .022, 4)
        h0 = L.slabh / 12
        y = mix(L.top + i * h0, L.top + i * rh, p)
        h = mix(h0, rh - 4, p)
        ty = mix(g.cy if g.wide else 900, 0, 0)
        y, h = mix(y, ty - L.lh * .68 + L.lh * i / 12, close), mix(h, L.lh / 12 + .8, close)
        side = 1 if i % 2 else -1
        # A pulse runs down the list: each rule is checked in turn.
        k = SPLIT + b(1) + i * b(.25)
        lit = math.exp(-max(0, t - k) * 5) if t >= k else 0
        g.rect(0, y, g.W, h, blend(RED, "#ffffff", .75 * lit))
        a = out(t, SPLIT + .08 + i * .025, SPLIT + .35 + i * .025) * (1 - ph(close, 0, .35))
        if a > 0:
            c = INK if lit > .35 else "#ffffff"
            base = y + h * .5 + L.fs * .35
            dx = side * 60 * (1 - a)
            g.text(f"SECURITY-{i + 1:02d}", L.x + dx, base, L.fs if g.wide else 34, c, 500, mono=True, alpha=a)
            g.text(RULES[i], (g.W - L.x if g.wide else g.W - 64) + dx, base, 38 if g.wide else 35, c, 600, 1, alpha=a)
    branch(g, L, "Blocked", RED)
    g.words("12 rules. Each can block.", g.cx, L.head, L.size, INK, t, SPLIT + .1, end=FIX - .2, gap=.06)


def fix(g, t):
    L = G(g)
    c = g.cy if g.wide else 900
    x = t - FIX
    g.fill(PAPER)
    ctx = [(-4, MORE[1]), (-3, "BASE = \"https://api.example.com\""), (-2, "TIMEOUT = 10"), (-1, ""), (2, ""), (3, MORE[0]), (4, "session.headers[\"Accept\"] = JSON"), (5, "")]
    grow = out(t, FIX + b(1.5), FIX + b(1.5) + .22)
    for k, s in ctx:
        y = c + (k - (1 - grow if k > 0 else 0)) * L.lh
        ap = out(t, FIX + abs(k) * .03, FIX + .25 + abs(k) * .03)
        if s:
            code(g, L, s, y + (1 - ap) * 50 * (1 if k > 0 else -1), a=.55 * ap, bga=0, sign=" ")
    # Removed line.
    fade = out(t, FIX + b(1), FIX + b(1.6))
    g.rect(0, c - L.lh * .68, g.W, L.lh, blend(RED, "#ffd3cb", fade))
    col = blend("#ffffff", "#8c2413", fade)
    g.text("-", L.x - (74 if g.wide else 44), c, L.fs, col, 500, mono=True)
    g.text(SECRET, L.x, c, L.fs, col, 500, mono=True)
    g.rect(L.x, c - L.fs * .36, g.width(SECRET, L.fs, 500, True) * out(t, FIX + b(.8), FIX + b(1.3)), 4, "#8c2413")
    # Replacement.
    if grow > 0:
        y = c + L.lh * grow
        g.rect(0, y - L.lh * .68, g.W, L.lh, LIME, grow)
        n = int(ph(t, FIX + b(1.7), FIX + b(3)) * len(FIXED))
        g.text("+", L.x - (74 if g.wide else 44), y, L.fs, INK, 500, mono=True, alpha=grow)
        if n:
            g.text(FIXED[:n], L.x, y, L.fs, INK, 500, mono=True)
        if n < len(FIXED):
            g.rect(L.x + n * g.width("0", L.fs, 500, True) + 4, y - L.fs * .8, L.fs * .55, L.fs, INK)
    # Four named scanners run again on the change.
    tools = ("gitleaks", "semgrep", "grype", "checkov")
    y = (g.H - 96) if g.wide else 1440
    for i, s in enumerate(tools):
        a = out(t, FIX + b(3) + i * .06, FIX + b(3) + .25 + i * .06)
        if a <= 0:
            continue
        if g.wide:
            px, py, w = L.x + i * 340, y, 310
        else:
            px, py, w = 64 + (i % 2) * 486, y + (i // 2) * 100, 466
        ok = t >= FIX + b(3.5 + i * .5)
        q = out(t, FIX + b(3.5 + i * .5), FIX + b(3.5 + i * .5) + .2)
        g.rect(px, py - 50, w, 74, blend("#e4e4e0", LIME, q), a)
        g.text(s, px + 24, py, 35, INK, 500, mono=True, alpha=a)
        if ok:
            g.icon("check", px + w - 40, py - 12, 40, INK, 6, q)
    # Main waits on a person.
    g.rect(0, 0, g.W, L.bar, PAPER)
    done = t >= FIX + b(5.2)
    branch(g, L, "Needs review" if done else "Blocked", AMBER if done else RED)
    g.words("The agent fixes the line.", g.cx, L.head, L.size, INK, t, FIX + .05, end=GATE - .16)


def gate(g, t):
    """Lines become the two halves of one decision. The agent cannot press them."""
    L = G(g)
    g.fill(PAPER)
    p = out(t, GATE, GATE + .3, 4)
    gap = 28
    if g.wide:
        y0, h = 420, 440
        wA = (g.core - gap) / 2
        boxes = [(g.x0, y0, wA, h), (g.x0 + wA + gap, y0, wA, h)]
        start = [(0, g.cy - L.lh * .68, g.W, L.lh), (0, g.cy + L.lh * .32, g.W, L.lh)]
    else:
        boxes = [(64, 660, g.W - 128, 330), (64, 660 + 330 + gap, g.W - 128, 330)]
        start = [(0, 900 - L.lh * .68, g.W, L.lh), (0, 900 + L.lh * .32, g.W, L.lh)]
    press = 1 - .035 * math.sin(math.pi * ph(t, CLICK - .06, CLICK + .1))
    bump = [b(33), b(34)]
    flood = io(t, CLICK, CLICK + .34, 3)
    for i, (label, col) in enumerate((("Request Changes", "#dcdcd8"), ("Approve & Continue", LIME))):
        x, y, w, h = mix(start[i], boxes[i], p)
        if i and flood:
            x, y, w, h = mix((x, y, w, h), (0, 0, g.W, g.H), flood)
        dx = 0
        if i:
            for q in bump:
                dx += shake(t, q, 9)
        base = blend("#ffd3cb" if i == 0 else LIME, col, p)
        z = press if i else 1
        cx, cy = x + w / 2 + dx, y + h / 2
        with g.group(cx, cy, scale=z):
            g.rect(-w / 2, -h / 2, w, h, base)
            fs = g.fit(label, 74, boxes[i][2] - 90)
            g.text(label, 0, fs * .34, fs, INK, 650, .5, alpha=out(t, GATE + .12 + i * .06, GATE + .4 + i * .06) * (1 - ph(flood, 0, .4)))
        if i and flood:
            with g.clip(x, y, w, h):
                merged_rows(g, L, t)
    if flood:
        return
    # The agent's caret block tries to approve, twice, and bounces off.
    bx, by, bw, bh = boxes[1]
    if t < bump[1] + .5 and t > GATE + b(1.4):
        s = 92 if g.wide else 100
        rest, touch = 190, 0
        def d(tt):
            v = 260
            for q in bump:
                if tt < q:
                    v = min(v, mix(rest, touch, inn(tt, q - .26, q, 2)))
                    return v
                if tt < q + .22:
                    return mix(touch, rest, out(tt, q, q + .22, 3))
            return mix(rest, 700, inn(tt, bump[1] + .22, bump[1] + .5, 2))
        r = d(t)
        a = out(t, GATE + b(1.4), GATE + b(1.4) + .2)
        if g.wide:
            ax, ay = bx + bw / 2, by + bh + r + s / 2 - 0
        else:
            ax, ay = bx + bw / 2, by + bh + r + s / 2
        g.rect(ax - 105, ay - s / 2, 210, s, INK, a)
        g.text("agent", ax, ay + 12, 37, PAPER, 500, .5, mono=True, alpha=a)
        for q in bump:
            f = ph(t, q, q + .3)
            if 0 < f < 1:
                g.rect(bx + dx * 0, by + bh - 10, bw, 10, RED, 1 - f)
    # The person's pointer.
    u = io(t, b(35), CLICK - .08, 3)
    if t >= b(35):
        px = mix(g.W * .86, bx + bw * .68, u)
        py = mix(g.H + 60, by + bh * .66, u)
        g.icon("cursor", px, py, 92, INK)
    g.rect(0, 0, g.W, L.bar, PAPER)
    branch(g, L, "Needs review", AMBER)
    g.words("It can’t approve itself.", g.cx, L.head, L.size, INK, t, GATE + b(1), end=b(34.4))
    g.words("A person decides.", g.cx, L.head, L.size, INK, t, b(35), gap=.06)


def merged_rows(g, L, t):
    v = t - CLICK
    fall = 14.5 * v + 9 * v * v * .25
    rows = ADDED + [FIXED] + MORE
    for i in range(110):
        y = g.H + (i - 1 - fall * 1.15) * L.lh
        if L.top - L.lh < y < g.H + L.lh:
            s = rows[i % len(rows)]
            code(g, L, s, y, bg="#ffffff" if s == FIXED else LIME, bga=.9 if s == FIXED else 0, a=1)
    return fall


def merge(g, t):
    """Main opens. The clean change streams through."""
    L = G(g)
    g.fill(LIME)
    fall = merged_rows(g, L, t)
    g.rect(0, 0, g.W, L.bar, LIME)
    k = out(t, CLICK + .3, CLICK + .55)
    dy = -(L.top) * (1 - k)
    branch(g, L, "Merged", LIME, dy=dy)
    if k > .9:
        x0, x1 = L.x + (170 if g.wide else 150), g.W - (620 if g.wide else 420)
        for j in range(40):
            x = x0 + j * 34 - (fall * 34) % 34
            if x0 <= x <= x1:
                g.rect(x, L.bar + L.barh * .42, 20, L.barh * .16, LIME)
    g.words("Now it can merge.", g.cx, L.head, L.size, INK, t, CLICK + b(1))


def scene(g, t):
    g.fill(PAPER)
    if t < SLAM:
        stream(g, t)
    elif t < SPLIT:
        slab(g, t)
    elif t < FIX:
        rules(g, t)
    elif t < GATE:
        fix(g, t)
    elif t < CLICK + .34:
        gate(g, t)
    else:
        merge(g, t)
    g.endcard(t, END, "techanv.com/secure-ai", "Security before the merge.")


CUTS = [SLAM, SPLIT, FIX, GATE]
BLUR = [(SLAM, SLAM + .15, 4), (SPLIT, SPLIT + .3, 4), (FIX - .3, FIX, 4), (GATE, GATE + .2, 4), (CLICK, CLICK + .34, 4)]
MUSIC = dict(file="all-out.mp3", start=.04 + 32 * B, db=0, fade_out=1.5, duck=[(SLAM, 9, .6), (CLICK, 5, .3), (END + .4, 5, .4)])
CUES = [(i * .21, "key", -19, -.2 + .1 * (i % 5)) for i in range(12)] + [
    (b(8.2), "tick", -12, .2), (SLAM, "rise", -14, 0), (SLAM, "slam", -5, 0), (SPLIT + .05, "sweep", -12, 0),
    *[(SPLIT + b(1) + i * b(.25), "tick", -17, -.3 + .05 * i) for i in range(12)],
    (FIX, "thud", -10, 0), (FIX + b(1), "whoosh", -16, .2), *[(FIX + b(1.7) + i * .1, "key", -18, 0) for i in range(6)],
    *[(FIX + b(3.5 + i * .5), "tick", -13, -.3 + .2 * i) for i in range(4)],
    (GATE, "whoosh", -12, 0), (b(33), "error", -11, .3), (b(34), "error", -10, .3), (CLICK, "click", -7, .2), (CLICK + .1, "ok", -11, 0),
    (END + .1, "whoosh", -12, 0), (END + .42, "thud", -8, 0)]

PAGE = dict(
    order=2, name="Warden", title="Stop the merge, fix the line",
    description="Warden by TechAnv turns security rules into a hard stop for AI coding agents. See one leaked key block its own merge.",
    poster=SLAM + 1.5, poster_tall=SLAM + 1.5,
    intro="AI coding agents write quickly, and a mistake can reach your main branch just as fast. Warden makes the security check a condition of merging.",
    beats=[
        (SLAM + 1.6, "The key stops the merge", "The change contains a hardcoded secret. The CI pipeline finds it, and the merge stays blocked until the line is fixed."),
        (SPLIT + 1.3, "Twelve rules, all blocking", "SECURITY-01 to SECURITY-12 cover areas such as encryption, input validation, least privilege and supply chain. A violation halts progress."),
        (GATE + b(1) + .75, "A person approves", "At the gate there are two options: Request Changes or Approve & Continue. The agent cannot approve its own work."),
    ],
    sections=[
        ("What runs on each change", "Warden’s pipeline uses seven tools, including gitleaks for secrets, semgrep for code, grype for dependencies and checkov for infrastructure files."),
        ("Where the rules begin", "The rules are given to the coding agent before it writes anything, starting with the design stage. The pipeline then checks the result again."),
    ],
    links=[("Warden on GitHub", "https://github.com/techanvconsulting/warden"), ("The twelve rules", "https://aidlc-sec.techanv.com/framework.html"), ("Warden code review action", "https://github.com/techanvconsulting/warden-action")],
    cta="Securing our AI coding agents",
    transcript=["Your AI agent writes fast.", "One line holds a secret key.", "Merge blocked. gitleaks: hardcoded secret in this change.", "Warden stops the merge.",
                "12 rules. Each can block.", "The agent fixes the line.", "It can’t approve itself.", "A person decides.", "Request Changes. Approve & Continue.", "Now it can merge.", "Security before the merge."],
    note="The code, the key and the review screen are illustrations made for this film. The rule names, scanners and two approval options come from the Warden framework.")
