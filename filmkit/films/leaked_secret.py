"""You deleted the key. Git still has it. 120 bpm, one beat = .5 s."""
import skia

from kit import *

SLUG = "leaked-secret"
SECONDS = 21.3
END = SECONDS - 2.8
MUSIC = dict(file="too-fly.mp3", start=8.34, db=0, fade_out=1.4, duck=[(12.5, 6, .4), (4.98, 3, .25)])
BLUR = [(3.5, 4.0, 4), (16.5, 17.0, 4)]
CUTS = [5.0, 7.5, 12.5, 14.5, 16.5]
CUES = [(.42, "key", -14, -.1), (.52, "key", -15, 0), (.62, "key", -14, .1), (.72, "key", -15, .1), (.9, "thud", -14, 0),
        (2.3, "whoosh", -15, 0), (3.72, "whoosh", -11, .4), (4.7, "tick", -13, 0), (5.0, "key", -10, 0),
        (5.5, "slam", -13, 0), (6.5, "thud", -12, 0), (7.5, "tick", -12, 0), (8.0, "tick", -13, -.3), (8.5, "tick", -12, .3),
        (9.0, "tick", -12, -.2), (9.5, "tick", -11, .2), (10.0, "shuffle", -13, 0), (12.44, "rise", -16, 0),
        (12.5, "slam", -7, 0), (14.3, "shuffle", -13, 0), (15.0, "tick", -11, -.3), (15.25, "tick", -11, -.1),
        (15.5, "tick", -11, .1), (15.75, "ok", -13, .2), (16.85, "whoosh", -14, -.3), (17.0, "thud", -8, .2),
        (17.6, "error", -13, 0), (END + .1, "sweep", -14, 0), (END + .9, "thud", -13, 0)]

KEY = "EXAMPLE-KEY-0000"
KEYLINE = "API_KEY=" + KEY
COMMITS = [("a91f3c2", "remove key"), ("7d02be4", "add login"), ("3c8e51a", "fix header"), ("51b0c9d", "add .env")]


def head(g, s, t, a, b, col, accent=None):
    size = g.fit(s, 100 if g.wide else 92, g.core)
    g.words(s, g.cx, 176 if g.wide else 372, size, col, t, a, gap=.08, end=b, accent=accent)


def dims(g):
    return (1240, 560) if g.wide else (930, 640)


def card(g, commit, key=1., cut=0., drop=0., glow=0., edge=.0, sel=0.):
    """One commit as a page, centered on the local origin. key: is the line there. drop: gap closed after deletion."""
    w, h = dims(g)
    x, y = -w / 2, -h / 2
    g.rect(x, y, w, h, INK)
    if edge:
        g.rect(x, y, w, h, AMBER, edge, stroke=3)
    hs = 32 if g.wide else 36
    g.text(".env", x + 48, y + 66, hs, PAPER, 500, mono=True)
    g.text(commit[0] + "  " + commit[1], x + w - 48, y + 66, hs, AMBER, 500, 1, mono=True, alpha=.9)
    g.rect(x, y + 100, w, 2, PAPER, .22)
    fs, lh = (54, 98) if g.wide else (50, 108)
    ly = y + 100 + lh * 1.05
    g.text("APP_ENV=production", x + 48, ly, fs, PAPER, 500, mono=True, alpha=.62)
    ky = ly + lh
    if key > 0:
        kw = g.width(KEYLINE, fs, 500, True)
        n = len(KEYLINE) - int(cut * len(KEYLINE))
        if n:
            s = KEYLINE[:n]
            on = max(sel, glow)
            if on > 0:
                g.rect(x + 34, ky - fs * 1.02, (kw + 28) * (n / len(KEYLINE)) * on, fs * 1.4, AMBER)
            g.text(s, x + 48, ky, fs, INK if on > .55 else AMBER, 500, mono=True)
    gap = lh * (1 - drop) if key > 0 else 0
    g.text("PORT=8080", x + 48, ky + gap, fs, PAPER, 500, mono=True, alpha=.62)
    g.text("LOG_LEVEL=info", x + 48, ky + gap + lh, fs, PAPER, 500, mono=True, alpha=.62)


def tilt(g, x, y, q):
    """Oblique plane: q=0 faces the viewer, q=1 lies in the stack."""
    s = mix(1, .86 if g.wide else .80, q)
    g.c.save()
    g.c.translate(x, y)
    g.c.concat(skia.Matrix.MakeAll(s, .46 * q * s, 0, -.17 * q * s, mix(1, .52, q) * s, 0, 0, 0, 1))


def opening(g, t):
    g.fill(AMBER)
    cy = g.cy + (80 if g.wide else 60)
    cut, drop = ph(t, .4, .8), out(t, .8, 1.05)
    if t < 2.0:
        z = 1 + .0 * t
        with g.group(g.cx, cy + 14 * drop * (1 - out(t, .9, 1.3)), z):
            card(g, ("working tree", ""), 1 if drop < 1 else 0, cut, drop, sel=out(t, .0, .3))
            if t > 1.35:
                w, h = dims(g)
                p = out(t, 1.35, 1.6)
                g.rect(-w / 2, h / 2 - 96, w * p, 96, PAPER)
                if p > .7:
                    g.text("git commit -m \"remove key\"", -w / 2 + 48, h / 2 - 34, 40, INK, 500, mono=True)
                    g.icon("check", w / 2 - 70, h / 2 - 48, 52, INK, p=out(t, 1.55, 1.8))
        head(g, "You deleted the key.", t, -.12, 1.86, INK)
        return
    q = io(t, 2.0, 2.75) * (1 - io(t, 4.15, 4.85))
    sp_ = (92 if g.wide else 168) * out(t, 2.15, 3.0) * (1 - io(t, 4.15, 4.7))
    lift = inn(t, 3.5, 4.05, 2)
    base = cy - (130 if g.wide else 190) * q
    for i in (3, 2, 1, 0):
        if i == 0 and lift >= 1:
            continue
        x, y = g.cx, base + sp_ * (i if t < 3.5 else i - io(t, 3.9, 4.4) * min(i, 1))
        if i == 0:
            x, y = x + g.W * .9 * lift, y - g.H * .62 * lift
        tilt(g, x, y, q)
        card(g, COMMITS[i], 0 if i == 0 else 1, edge=q if i else q, glow=out(t, 3.62, 3.9) if i == 1 else 0)
        g.c.restore()
    head(g, "Git still has it.", t, 2.5, 4.84, INK)


def pill(g, x, y, w, h, fs, live=True, strike=0., rot=0.):
    with g.group(x, y, rot=rot):
        if live:
            g.rect(-w / 2, -h / 2, w, h, AMBER)
        else:
            g.rect(-w / 2, -h / 2, w, h, INK, .55, stroke=3)
        g.text(KEY, 0, fs * .35, fs, INK, 500, .5, mono=True, alpha=1 if live else .55)
        if strike:
            g.rect(-w / 2 + 14, -3, (w - 28) * strike, 6, INK)


def terminal(g, t):
    g.fill(INK)
    w, h = dims(g)
    fs = 54 if g.wide else 50
    lh = 98 if g.wide else 108
    x = g.cx - w / 2 + 48
    # Same position as the key line on the page we just looked at.
    ky = g.cy + (80 if g.wide else 60) - h / 2 + 100 + lh * 2.05
    cmd = "$ git log -p -- .env"
    n = int(mix(12, len(cmd), ph(t, 5.0, 5.2)))
    up = 0 if g.wide else 60
    g.text(cmd[:n], x, ky - lh * 2.1 - up * .3, fs, PAPER, 500, mono=True)
    if t < 5.25:
        g.rect(x + g.width(cmd[:n], fs, 500, True) + 6, ky - lh * 2.1 - up * .3 - fs * .8, fs * .5, fs, AMBER)
    rows = ["commit a91f3c2"]
    if t >= 5.25:
        g.text(rows[0], x, ky - lh * 1.0, fs, PAPER, 500, mono=True, alpha=.6)
    k = out(t, 5.5, 5.75)
    if t >= 5.5:
        kw = g.width("-" + KEYLINE, fs, 500, True)
        g.rect(x - 14, ky - fs * 1.02, (kw + 28) * k, fs * 1.4, AMBER)
        g.text("-" + KEYLINE, x, ky, fs, INK, 500, mono=True)
    for i, s in enumerate((" APP_ENV=production", " PORT=8080", " LOG_LEVEL=info")):
        if t >= 6.5 and i:  # the commit that added the key turns up next
            y = ky + lh * (i + 1)
            if i == 1:
                g.text("commit 51b0c9d", x, y, fs, PAPER, 500, mono=True, alpha=.6)
            else:
                kw = g.width("+" + KEYLINE, fs, 500, True)
                g.rect(x - 14, y - fs * 1.02, (kw + 28) * out(t, 6.5, 6.75), fs * 1.4, AMBER)
                g.text("+" + KEYLINE, x, y, fs, INK, 500, mono=True)
        elif t > 5.62 + .06 * i:
            g.text(s, x, ky + lh * (i + 1), fs, PAPER, 500, mono=True, alpha=.45)
    head(g, "One command brings it back.", t, 5.12, 7.4, PAPER)


def grid(g):
    if g.wide:
        return [(1, 1), (2, 1), (2, 2), (4, 2), (4, 4), (4, 8)], (g.cx - 800, 262, 1600, 756)
    return [(1, 1), (1, 2), (2, 2), (2, 4), (2, 8), (2, 14)], (g.cx - 480, 470, 960, 1120)


def cell(g, lv, c, r):
    L, (x, y, w, h) = grid(g)
    n, m = L[lv]
    cw, ch = w / n, h / m
    pw = min(cw * .9, 900 if lv == 0 else 700)
    phh = min(ch * .76, 190 - 20 * lv)
    fs = min(pw / (len(KEY) * .6 + 2.2), phh * .62, 78)
    return x + cw * (c + .5), y + ch * (r + .5), pw, phh, fs


def clones(g, t):
    dead = t >= 12.5
    g.fill(AMBER if dead else INK)
    L, _ = grid(g)
    lv = min(5, int(max(0, t - 7.5) / .5))
    p = out(t, 7.5 + lv * .5, 7.5 + lv * .5 + .3)
    n, m = L[lv]
    for c in range(n):
        for r in range(m):
            a = cell(g, lv, c, r)
            if lv:
                pn, pm = L[lv - 1]
                b = cell(g, lv - 1, c * pn // n, r * pm // m)
            else:
                w, h = dims(g)
                fs = 54 if g.wide else 50
                kw = g.width(KEYLINE, fs, 500, True)
                lh = 98 if g.wide else 108
                b = (g.cx - w / 2 + 48 + kw / 2, g.cy + (80 if g.wide else 60) - h / 2 + 100 + lh * 2.05 - fs * .32, kw + 28, fs * 1.4, fs)
            v = mix(b, a, p)
            if dead:
                k = out(t, 12.5, 12.85)
                f = max(0, t - 13.95 - .28 * rnd(c, r, 1)) if t > 13.95 else 0
                tl = (rnd(c, r) - .5) * 9
                pill(g, v[0], v[1] + 5 * k + 5200 * f * f, v[2], v[3], v[4], False, out(t, 12.5 + .05, 12.75), tl * k + f * 90 * (rnd(c, r, 4) - .5))
            else:
                pill(g, *v)
    if t < 12.5:
        head(g, "Every clone keeps a copy.", t, 7.8, 10.86, PAPER)
        head(g, "Revoke the key first.", t, 11.02, None, PAPER, {0: AMBER})
    else:
        head(g, "Every copy stops working.", t, 12.62, 14.3, INK)
    # The control
    if 11.25 <= t < 14.1:
        s = out(t, 11.25, 11.55)
        press = 1 - .06 * (ph(t, 12.38, 12.46) - out(t, 12.5, 12.7))
        w, h = (640, 190) if g.wide else (700, 220)
        gy = 640 if g.wide else 1030
        x = g.cx
        fall = max(0, t - 13.95)
        with g.group(x, gy + 5200 * fall ** 2, press):
            g.rect(-w / 2 - 24, -h / 2 - 24, w + 48, h + 48, AMBER if dead else INK, s)
            with g.clip(-w / 2 * s, -h / 2, w * s, h):
                g.rect(-w / 2, -h / 2, w, h, INK if dead else PAPER)
                g.text("Revoked" if dead else "Revoke key", -44 if dead else 0, 26, 76, AMBER if dead else INK, 600, .5)
                if dead:
                    g.icon("check", 172, 2, 72, AMBER, p=out(t, 12.55, 12.8))
        if not dead:
            q = out(t, 11.6, 12.25)
            g.icon("cursor", mix(g.W + 60, x + 205, q), mix(g.H * .95, gy + 34, q), 84, RED)


def history(g, t):
    g.fill(AMBER)
    w, h = (1180, 168) if g.wide else (920, 216)
    pitch = 190 if g.wide else 262
    y0 = 262 if g.wide else 500
    fs = 44 if g.wide else 46
    for i, (sha, msg) in enumerate(COMMITS):
        p = out(t, 14.42 + .05 * i, 14.75 + .05 * i)
        x, y = g.cx - w / 2 + (1 - p) * g.W * (.8 if i % 2 else -.8), y0 + i * pitch
        g.rect(x, y, w, h, INK)
        clean = out(t, 15.0 + .25 * (i - 1), 15.0 + .25 * (i - 1) + .28) if i else 1
        rid = f"{'c4e81f0 90ab2d7 e17c55b 2f6d0a3'.split()[i]}"
        nw = t >= 15.0 + .25 * (i - 1) if i else t >= 15.75
        g.text(rid if nw else sha, x + 40, y + (60 if g.wide else 76), 34 if g.wide else 38, AMBER, 500, mono=True)
        g.text(msg, x + w - 40, y + (60 if g.wide else 76), 34 if g.wide else 38, PAPER, 500, 1, mono=True, alpha=.8)
        ky = y + h - (36 if g.wide else 52)
        kw = g.width(KEYLINE, fs, 500, True)
        if i and clean < 1:
            with g.clip(x + 26 + (kw + 28) * clean, y, w, h):
                g.rect(x + 26, ky - fs, kw + 28, fs * 1.36, AMBER)
                g.text(KEYLINE, x + 40, ky, fs, INK, 500, mono=True)
        if i and clean > 0:
            g.rect(x + 40, ky - fs * .4, kw * clean, 6, PAPER, .3)
    head(g, "Then clean the history.", t, 14.56, 16.38, INK)


def scan(g, t):
    g.fill(INK)
    # A gate built from one bar of the mark. The page runs into it.
    p = mix(.3, 1, inn(t, 16.5, 17.0, 1.6))
    hit = max(0, t - 17.0)
    rec = math.exp(-9 * hit) * math.sin(min(hit * 16, math.pi)) if hit else 0
    w, h = (1060, 470) if g.wide else (860, 620)
    if g.wide:
        gx, x, y = 1500, mix(-w, 1500 - w - 14, p) - 60 * rec, g.cy + 90 - h / 2
        g.rect(gx + 14 * rec, 270, 74, 720, AMBER)
    else:
        gx = g.cx
        x, y = g.cx - w / 2, mix(g.H + 40, 620 + 14, p) + 60 * rec
        g.rect(70, 546 - 14 * rec, g.W - 140, 74, AMBER)
    g.rect(x, y, w, h, PAPER)
    fs, lh = (50, 90) if g.wide else (48, 104)
    lx = x + 44
    g.text("next commit", lx, y + 70, 36, INK, 500, mono=True, alpha=.65)
    ky = y + 70 + lh * 2
    g.text("APP_ENV=production", lx, ky - lh, fs, INK, 500, mono=True, alpha=.6)
    s = ph(t, 17.1, 17.55)
    found = t >= 17.1 + .45 * .55
    kw = g.width(KEYLINE, fs, 500, True)
    if found:
        g.rect(lx - 14, ky - fs * 1.02, (kw + 28) * out(t, 17.35, 17.55), fs * 1.4, RED)
    g.text(KEYLINE, lx, ky, fs, PAPER if t > 17.42 else INK, 500, mono=True)
    g.text("PORT=8080", lx, ky + lh, fs, INK, 500, mono=True, alpha=.6)
    if 0 < s < 1:
        g.rect(x, y + h * s - 5, w, 10, RED)
    if t >= 17.6:
        a = out(t, 17.6, 17.8)
        g.rect(x, y + h - 88, w * a, 88, INK)
        g.rect(x, y + h - 88, w * a, 88, RED, stroke=4)
        g.text("gitleaks: secret found", lx, y + h - 30, 40, RED if a > .6 else INK, 500, mono=True, alpha=ph(a, .6, .9))
    head(g, "Scan before every commit.", t, 16.5, None, PAPER)


def scene(g, t):
    if t < 5.0:
        opening(g, t)
    elif t < 7.5:
        terminal(g, t)
    elif t < 14.5:
        clones(g, t)
    elif t < 16.5:
        history(g, t)
    else:
        scan(g, t)
    g.endcard(t, END, "techanv.com/leaked-secret", "Revoke it. Then clean up.", ground=AMBER)


PAGE = dict(
    order=7, name="Leaked secret", title="You deleted the key. Git still has it.",
    description="A 21-second explainer on why deleting an API key from your code does not remove it from Git, and what to do first.",
    poster=4.0, poster_tall=4.0,
    intro="Removing a key from a file creates a new commit. The commits before it still hold the key, and so does every clone. This film shows what to fix, and in which order.",
    beats=[(6.7, "Git keeps the old line", "A commit that removes a line leaves the earlier version readable. Anyone with the repository can run git log -p and see it."),
           (13.4, "Revoke it first", "You can’t reach every clone and fork. Once the provider revokes the key, all of those copies stop working together."),
           (18.2, "Catch the next one", "A scanner such as gitleaks reads a change before it is committed. The key is flagged while it’s still on one laptop.")],
    sections=[("Start with the provider", "Revoke or rotate the key where it was issued, then move the replacement out of the code and into a secrets manager or environment variable. Check the provider’s logs for use you don’t recognize."),
              ("Then rewrite the history", "Tools such as git filter-repo can remove the value from past commits. This changes commit IDs, so agree on a time with everyone who has a clone. Forks and cached copies may still hold the old value, which is why revoking comes first."),
              ("Then scan every change", "Run gitleaks as a pre-commit hook and again in CI. The hook catches mistakes early. The CI job covers anyone who skipped the hook. Gitleaks is also part of the pipeline in Warden, our project for securing AI-led development.")],
    links=[("Secrets management on our blog", "https://blog.techanv.com/post/secrets-management-stop-hardcoding/"), ("Gitleaks on GitHub", "https://github.com/gitleaks/gitleaks"), ("Watch the Warden film", "https://techanv.com/secure-ai/")],
    cta="Help with a leaked secret",
    transcript=["You deleted the key.", "Git still has it.", "One command brings it back.", "Every clone keeps a copy.", "Revoke the key first.", "Every copy stops working.", "Then clean the history.", "Scan before every commit.", "Revoke it. Then clean up."],
    note="The key, commits and file are invented. git log -p and gitleaks are real. Terminal and scanner output is simplified for reading.")
