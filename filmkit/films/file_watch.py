"""One word in a server config changes. Follow the write into the kernel and bring back a time."""
from kit import *

SLUG = "file-watch"
B = 60 / 110.1  # one beat of the score
b = lambda n: n * B
END = b(32)
SECONDS = round(END + 2.8, 3)
CUTS = [b(12), b(25), b(28)]
BLUR = [(b(8.2), b(9.8), 4), (b(20.4), b(21.9), 4)]

NIGHT, PANEL, EDGE, DIM, SKY = "#070b16", "#0f1729", "#24304d", "#6c7ba3", "#8fa6ff"
LINES = ["Port 22", "AddressFamily any", "LoginGraceTime 2m", "PermitRootLogin ", "StrictModes yes",
         "MaxAuthTries 6", "PubkeyAuthentication yes", "PasswordAuthentication no", "X11Forwarding no", "UsePAM yes"]
KEY = 3
PATH = "/etc/ssh/sshd_config"
CALLS = [("read", "/proc/stat"), ("futex", "0x7f2c"), ("epoll_wait", "fd 9"), ("mmap", "4096"), ("write", "/var/log/syslog"),
         ("openat", "/etc/hosts"), ("close", "fd 12"), ("recvmsg", "fd 7"), ("fstat", "fd 5"), ("write", "/tmp/session.lock"),
         ("clock_nanosleep", "1ms"), ("openat", "/usr/lib/libc.so.6"), ("read", "fd 4"), ("sendto", "192.0.2.14"), ("poll", "fd 3")]


def headline(g, s, t, a, z):
    y = g.H * .155 if g.wide else 400
    g.words(s, g.cx, y, g.fit(s, 84 if g.wide else 74, g.core), PAPER, t, a, gap=.04, dur=.24, end=z - .14)


def typed(t):
    """The value of the one setting that changes."""
    s = "no"
    if t > b(1):
        s = "n" if t < b(1.25) else ""
        for i, at in enumerate((1.6, 1.85, 2.1)):
            if t >= b(at):
                s = "yes"[:i + 1]
    return s


def editor(g, t, zoom, value, lift=0., dy=0., glow=1.):
    """The config in a fixed window. zoom pulls between the single line and the whole file."""
    top = (g.H * .25 if g.wide else 520) + dy
    h = g.H * .67 if g.wide else 1010
    g.rect(g.x0, top, g.core, h, PANEL, r=14)
    g.rect(g.x0, top, g.core, h, EDGE, r=14, stroke=2)
    g.text(PATH, g.x0 + 36, top + 52, 30 if g.wide else 34, DIM, 400, mono=True)
    g.line(g.x0, top + 78, g.x1, top + 78, EDGE, 2)
    size, step = (40, 58) if g.wide else (44, 84)
    big = 2.5 if g.wide else 1.65
    z = mix(big, 1., zoom)
    cw = g.width("m", size, 400, True)
    # Local origin is the middle of the changed line. It moves from window center to its row.
    ox = mix(g.cx - cw * 9.5 * big, g.x0 + 120, zoom)
    oy = mix(top + 78 + (h - 78) / 2, top + 132 + step * KEY + 20, zoom)
    with g.clip(g.x0, top + 80, g.core, h - 82):
        with g.group(ox, oy, z):
            for i, s in enumerate(LINES):
                y = (i - KEY) * step + size * .36
                hot = i == KEY
                a = 1 if hot else mix(.42, .8, zoom)
                g.text(str(i + 14), -cw * 2.9, y, size * .8, DIM, 400, mono=True, alpha=.6 * zoom)
                if hot:
                    g.rect(-cw * 3.4, -step / 2, g.core * 1.5, step, BLUE, .15 * glow)
                    g.text(s, 0, y, size, PAPER, 500, mono=True, alpha=1 - lift)
                    w = cw * 16
                    if value:
                        new = t > b(1.5)
                        g.text(value, w, y, size, SKY if new else PAPER, 500, mono=True, alpha=1 - lift)
                    if t < b(4):
                        g.rect(w + cw * len(value) + 3, -size * .52, cw * .5, size * 1.08, SKY)
                    # Two questions pin themselves to the changed line.
                    for j, (q, at) in enumerate((("was no", 5.5), ("by ?", 6.5))):
                        if j == 0 and not g.wide:
                            continue
                        if t > b(at) and lift < 1:
                            pw = 190 if j == 0 else 130
                            px = g.core - 120 - 30 - (130 + 14 if j == 0 else 0) - pw
                            v = spring(t, b(at), .4)
                            with g.group(px + pw / 2, 0, v, alpha=1 - lift):
                                g.rect(-pw / 2, -25, pw, 50, PAPER if j else EDGE, r=8)
                                g.text(q, 0, 12, 34, NIGHT if j else PAPER, 600, .5)
                else:
                    g.text(s, 0, y, size, PAPER, 400, mono=True, alpha=a)


def chip(g, x, y, k, left, right, hot=1., alpha=1.):
    """A system call as an object. Returns its width."""
    s = 34 * k
    wl, wr = g.width(left, s, 500, True), g.width(right, s, 400, True)
    w, h = wl + wr + s * 2, s * 1.9
    g.rect(x - w / 2, y - h / 2, w, h, blend(EDGE, BLUE, hot), alpha, r=s * .3)
    g.text(left, x - w / 2 + s * .65, y + s * .34, s, PAPER, 500, mono=True, alpha=alpha)
    g.text(right, x + w / 2 - s * .65 - wr, y + s * .34, s, blend(DIM, PAPER, hot), 400, mono=True, alpha=alpha)
    return w


def border(g, y):
    """The line between programs and the kernel."""
    g.rect(0, y, g.W, g.H * 3, "#0a1130")
    if not -80 < y < g.H + 80:
        return
    g.line(0, y, g.W, y, SKY, 5)
    g.text("Your programs", g.x0, y - 34, 40, DIM, 500)
    g.text("Linux kernel", g.x0, y + 66, 40, SKY, 600)


def dive(g, t):
    """The edited line leaves the file and drops through the kernel boundary."""
    p = io(t, b(8.2), b(9.8), 3)
    g.fill(NIGHT)
    drop = p * g.H * 1.25
    border(g, g.H * 1.25 - drop * 1.2)
    if p < .98:
        editor(g, t, 1, "yes", lift=ph(t, b(8), b(8.15)), dy=-drop, glow=1 - ph(t, b(8), b(8.2)))
    if t > b(9.6):
        stream(g, t, ph(t, b(9.6), b(11.6)), 0, 0, hero=False)
    # From its row in the file to the center of the frame.
    q = io(t, b(8), b(9), 2)
    size = 40 if g.wide else 44
    cw = g.width("m", size, 400, True)
    top = g.H * .25 if g.wide else 520
    step = 58 if g.wide else 84
    y0 = top + 132 + step * KEY + 20
    x = mix(g.x0 + 120 + cw * 9.5, g.cx, q)
    y = mix(y0, g.H * .6, q)
    turn = b(9.35)
    if t < turn:
        w = cw * 19 + 60 * q
        g.rect(x - w / 2, y - 42, w, 84, blend("#18264f", BLUE, q), r=13)
        g.text("PermitRootLogin yes", x, y + size * .36, size, PAPER, 500, .5, mono=True)
    else:
        k = 1.45 if g.wide else 1.02
        s = 1 + .22 * (1 - out(t, turn, turn + .3))
        r = ph(t, turn, turn + .5)
        g.rect(x - g.core * .5 * r, y - 3, g.core * r, 6, SKY, .8 * (1 - r))
        chip(g, x, y, k * s, "write", PATH)
    if t > b(9.6):
        headline(g, "Saving it is a system call.", t, b(9.6), b(12))


def stream(g, t, dense, f1, f2, hero=True):
    """Rows of calls passing. f1 flattens everything but opens and writes, f2 all but the target."""
    n = 13 if g.wide else 17
    y0, y1 = (g.H * .27, g.H * .95) if g.wide else (560, 1640)
    mid = n // 2
    for r in range(n):
        if r == mid or rnd(r, 5) >= dense:
            continue
        y = mix(y0, y1, r / (n - 1))
        speed = (900 + 1300 * rnd(r, 1)) * (1 if r % 2 else -1)
        slot = 560
        off = speed * (t - b(10)) + rnd(r, 2) * slot
        base = math.floor(off / slot)
        for j in range(-1, int(g.W / slot) + 2):
            idx = j - base
            c = CALLS[int(rnd(r, idx, 3) * len(CALLS))]
            x = j * slot + off - base * slot + 40 * rnd(r, idx, 4)
            near = abs(x - g.cx) / g.W
            keep = c[0] in ("write", "openat")
            fl = clamp(f1 * 1.8 - near * .9) if not keep else clamp(f2 * 1.8 - near * .9)
            if keep:
                fl = max(fl, 0)
            fl = fl * fl * (3 - 2 * fl)
            s = 28 if g.wide else 34
            if fl < .97:
                with g.group(x, y, sx=1, sy=1 - fl):
                    chip(g, 0, 0, s / 34, c[0], c[1], hot=.42 * f1 if keep else 0)
            if fl > .05:
                g.rect(x - 170, y - 3, 340, 6, EDGE, fl)
    if hero:
        return mix(y0, y1, mid / (n - 1))


def kernel(g, t):
    g.fill("#0a1130")
    f1 = out(t, b(15), b(16.4), 2)
    f2 = out(t, b(18), b(19.2), 2)
    up = io(t, b(20.4), b(22), 3)
    with g.group(0, up * g.H * 1.25):
        y = stream(g, t, 1, f1, f2)
    if up > 0:
        # Climbing back out through the same boundary.
        yb = -g.H * .28 + up * g.H * 1.32
        g.rect(0, 0, g.W, max(0, yb), NIGHT)
        if yb > -80:
            g.line(0, yb, g.W, yb, SKY, 5)
            g.text("Linux kernel", g.x0, yb + 66, 40, SKY, 600, alpha=float(yb > (g.H * .17 if g.wide else 430)))
    s0 = 1.45 if g.wide else 1.02
    lane = 28 / 34 if g.wide else 1.
    k = mix(s0, lane, out(t, b(12), b(12.7)))
    grow = spring(t, b(18.6), .55)
    k = mix(k, 1.75 if g.wide else 1.1, grow)
    cy = mix(mix(g.H * .6, y, out(t, b(12), b(12.7))), g.H * .6, grow)
    hot = mix(1, .75, ph(t, b(12), b(12.6)) * (1 - f1))
    shake = 26 * math.sin(t * 2.3) * (1 - grow) * ph(t, b(12), b(13))
    if t < b(22):
        w = chip(g, g.cx + shake, cy, k, "write", PATH, hot)
        a = out(t, b(18.6), b(19.4))
        if t > b(18.6):
            m = mix(150, 34, a)
            h = 34 * k * .95 + m
            q = w / 2 + m
            if not g.wide:
                q = min(q, g.W / 2 - 18)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    px, py = g.cx + sx * q, cy + sy * h
                    g.poly([(px - sx * 46, py), (px, py), (px, py - sy * 46)], PAPER, 6, a)
    if t < b(20.6):
        headline(g, "It joins thousands of others.", t, b(12), b(15))
        headline(g, "eBPF can watch them pass.", t, b(15), b(18))
    headline(g, "Then filter for one file.", t, b(18), b(22))


def stamp(g, t):
    g.fill(NIGHT)
    size = 190 if g.wide else 128
    y = g.H * .56
    s = "02:14:07.318"
    cw = g.width("0", size, 500, True)
    left = g.cx - cw * len(s) / 2
    p = out(t, b(22), b(22.7), 3)
    hit = 1 - out(t, b(22), b(23.2), 3)
    g.rect(0, y - size * .82 - 40 * hit, g.W, size * 1.28 + 80 * hit, BLUE, mix(1, .92, p))
    for i, ch in enumerate(s):
        settle = b(22) + .05 + .035 * i
        if ch.isdigit() and t < settle:
            ch = str(int(rnd(i, int(t * 30)) * 10))
        g.text(ch, left + i * cw, y + size * .12, size, PAPER, 500, mono=True)
    g.text("write  " + PATH, g.cx, y + size * .46 + 96, 44 if g.wide else 40, SKY, 400, .5, mono=True, alpha=ph(t, b(22.6), b(23)))
    headline(g, "And stamp the time.", t, b(22), b(25))


def night(g, t):
    """The time finds its place beside the maintenance schedule."""
    g.fill(NIGHT)
    x0, x1 = g.x0 + 20, g.x1 - 20
    lo, hi = 1.5, 4.0
    X = lambda h: mix(x0, x1, (h - lo) / (hi - lo))
    y = g.H * .72 if g.wide else 1200
    g.line(x0, y, mix(x0, x1, out(t, b(25), b(25.6))), y, DIM, 4)
    for q in range(31):
        h = lo + q / 12
        major = q % 6 == 0
        on = out(t, b(25) + q * .009, b(25) + q * .009 + .18)
        g.line(X(h), y, X(h), y + (34 if major else 16) * on, DIM, 3)
        if major:
            g.text(f"{int(h):02d}:{int(h % 1 * 60 + .5):02d}", X(h), y + 80, 32 if g.wide else 34, DIM, 400, .5, mono=True, alpha=on)
    # Match move: the blue band from the last shot contracts onto 02:14.
    ev = 2 + 14 / 60
    p = out(t, b(25), b(25.8), 4)
    hh = 300 if g.wide else 420
    w = mix(g.W, 10, p)
    cx = mix(g.cx, X(ev), p)
    sz = 243 if g.wide else 164
    top = mix(g.H * .56 - sz * .64, y - hh, p)
    g.rect(cx - w / 2, top, w, mix(sz, hh, p), BLUE)
    if t > b(25.35):
        a = out(t, b(25.35), b(25.8))
        tw = 200 if g.wide else 214
        g.rect(X(ev) - 5, y - hh - 4, tw * a, 84, BLUE)
        g.text("02:14", X(ev) + tw / 2, y - hh + 56, 52, PAPER, 500, .5, mono=True, alpha=a)
    # The planned update.
    s = spring(t, b(26), .5)
    if t > b(26):
        ux, uw = X(3), X(3.42) - X(3)
        uh = 150 if g.wide else 220
        g.rect(ux, y - uh * s, uw, uh * s, PAPER)
        g.text("update", ux + 22, y - uh * s + 54, 38 if g.wide else 36, NIGHT, 600, alpha=ph(t, b(26.2), b(26.5)))
        g.text("03:00", ux + 22, y - uh * s + 104, 38 if g.wide else 34, NIGHT, 400, mono=True, alpha=ph(t, b(26.2), b(26.5)))
    # Distance between them.
    d = out(t, b(26.5), b(27))
    if t > b(26.5):
        yy = y - 62
        a0, a1 = X(ev) + 22, X(3) - 18
        g.line(a0, yy, mix(a0, a1, d), yy, SKY, 5)
        g.text("46 min", (a0 + a1) / 2, yy - 24, 42 if g.wide else 38, SKY, 600, .5, alpha=ph(t, b(26.7), b(26.95)))
    headline(g, "The update runs at 03:00.", t, b(25), b(28))


ROWS = [("time", "02:14:07.318"), ("file", PATH), ("process", "vim (4182)"), ("user", "deploy")]


def event(g, t):
    g.fill(NIGHT)
    top = g.H * .27 if g.wide else 560
    step = 150 if g.wide else 200
    for i, (k, v) in enumerate(ROWS):
        a = b(28) + (0 if i < 2 else (i - 1) * b(.75))
        if t < a:
            continue
        p = out(t, a, a + .3)
        y = top + i * step
        hot = i == 3
        w = g.core * p
        h = step - 14
        g.rect(g.x0, y, w, h, BLUE if hot else PANEL, r=10)
        with g.clip(g.x0, y, w, h):
            if g.wide:
                g.text(k, g.x0 + 40, y + h / 2 + 16, 44, PAPER if hot else DIM, 500)
                g.text(v, g.x0 + 420, y + h / 2 + 20, 60, PAPER, 500, mono=True)
            else:
                g.text(k, g.x0 + 36, y + 62, 38, PAPER if hot else DIM, 500)
                g.text(v, g.x0 + 36, y + 138, 60, PAPER, 500, mono=True)
        if hot:
            u = out(t, b(30), b(30.7))
            s = "asked"
            x = g.x1 - 100
            if t > b(30):
                g.icon("arrow", x, y + h / 2, 90, PAPER, 9, u)
    headline(g, "Now you know who to ask.", t, b(28), b(32))


def scene(g, t):
    if t < b(8):
        g.fill(NIGHT)
        z = io(t, b(4), b(5.1), 3)
        drift = .06 * ph(t, 0, b(1))
        editor(g, t, max(z, 0) if t >= b(4) else drift * 0, typed(t))
        headline(g, "One word changed.", t, b(1.9), b(4.2))
        headline(g, "Was it a scheduled update?", t, b(4.6), b(8))
    elif t < b(12):
        dive(g, t)
    elif t < b(22):
        kernel(g, t)
    elif t < b(25):
        stamp(g, t)
    elif t < b(28):
        night(g, t)
    else:
        event(g, t)
    g.endcard(t, END, "techanv.com/file-watch", "Know when it changed.")


MUSIC = dict(file="aesynch.mp3", start=.15 + 44 * B, db=0, fade_out=1.4, duck=[(b(22), 5, .4)])
CUES = [(b(1), "key", -12, 0), (b(1.25), "key", -14, .1), (b(1.6), "key", -11, -.1), (b(1.85), "key", -13, .1), (b(2.1), "key", -10, 0),
        (b(4.6), "whoosh", -16, 0), (b(5.5), "tick", -14, .2), (b(6.5), "tick", -12, .3), (b(9), "sweep", -10, 0), (b(9.35), "thud", -8, 0), (b(12), "whoosh", -13, -.3), (b(15.2), "shuffle", -12, .2),
        (b(18.2), "shuffle", -13, -.2), (b(18.7), "click", -9, 0), (b(21.2), "sweep", -11, 0), (b(22), "slam", -7, 0), (b(25.3), "whoosh", -14, -.4),
        (b(26), "thud", -12, .3), (b(26.5), "tick", -14, .1), (b(28), "tick", -13, -.2), (b(28.75), "tick", -12, 0), (b(29.5), "chime", -14, .1),
        (END + .28, "thud", -9, 0)]

PAGE = dict(
    order=6, name="Watch one file", title="A file on your server changed. When?",
    description="Follow one edit to a server config into the Linux kernel and see how eBPF can turn a file write into an exact time you can investigate.",
    poster=b(24), poster_tall=b(24),
    intro="Someone edits one word in a server’s SSH config. This film follows that edit into the Linux kernel and back out as a time you can check against your schedule.",
    beats=[(b(3.4), "One word is enough", "Changing PermitRootLogin from no to yes lets the root account log in over SSH. The file looks almost the same as before."),
           (b(17.4), "The kernel sees the write", "Programs save files by asking the kernel. eBPF lets a small, verified program observe those requests as they happen and keep the ones for the file you chose."),
           (b(27.8), "A time gives you a question", "If the maintenance job runs at 03:00 and the file changed at 02:14, you know the job didn’t do it. You can start with who was logged in.")],
    sections=[("What eBPF adds", "Checking a file every few minutes tells you that it changed at some point since the last check. A probe on the write call records the moment, along with the process and user that made it."),
              ("Where our project is today", "ebpf-file-monitor is a small, MIT-licensed Rust experiment for Linux in the OpenArmor organization. It watches one file at a time. The source published today uses the kernel’s inotify interface and reports when the file is read. Tracing writes with eBPF, as in the film, is the design its README describes. It isn’t in the published code yet."),
              ("If you need this in production", "We can help you choose the files worth watching, the tool that fits your servers and what should happen when one of them changes.")],
    links=[("ebpf-file-monitor on GitHub", "https://github.com/openarmor/ebpf-file-monitor"), ("What is eBPF?", "https://ebpf.io/what-is-ebpf/")],
    cta="Monitoring files on our servers",
    transcript=["One word changed.", "Was it a scheduled update?", "Saving it is a system call.", "It joins thousands of others.", "eBPF can watch them pass.",
                "Then filter for one file.", "And stamp the time.", "The update runs at 03:00.", "Now you know who to ask.", "Know when it changed."],
    note="The server, times, process and user are made up. The film illustrates how eBPF file tracing works. It is not a recording of ebpf-file-monitor.")
