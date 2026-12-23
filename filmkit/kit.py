"""TechAnv film kit: vector stage, type, motion, brand marks and synthesized foley.

A film is a module in films/ exposing SLUG, SECONDS, scene(g, t), MUSIC, CUES, PAGE.
scene() draws one instant. It must be a pure function of t (seconds) so frames can
be rendered out of order. g.wide tells landscape (1920x1080) from vertical (1080x1920).
"""
import math
import os
import re
import sys
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import numpy as np

os.environ["FONTCONFIG_FILE"] = str(Path(__file__).parent / "fonts" / "fonts.conf")
import skia  # noqa: E402

# Some distributions ship font rules that make fontconfig print dozens of warnings.
_err, _null = os.dup(2), os.open(os.devnull, os.O_WRONLY)
os.dup2(_null, 2)
skia.FontMgr().matchFamily("Inter")
os.dup2(_err, 2)
os.close(_err), os.close(_null)

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "vendor"))
import fx  # noqa: E402,F401  (Cinetic compositor, for films that need raster effects)
import lettering  # noqa: E402

INTER, MONO, MONO_M = (str(HERE / "fonts" / f) for f in ("inter.ttf", "mono.ttf", "mono-medium.ttf"))
FPS = 60
INK, GRAY, PAPER, BLACK, SOFT = "#191919", "#cecece", "#fafaf8", "#131313", "#696969"
LIME, BLUE, RED, AMBER = "#c6ff61", "#486bfb", "#ff4a2e", "#ffb224"


# ---- time -----------------------------------------------------------------
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ph(t, a, b):
    """Linear 0..1 progress between times a and b."""
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)


def out(t, a, b, p=4):
    """Fast start, long settle. The default for arrivals."""
    return 1 - (1 - ph(t, a, b)) ** p


def inn(t, a, b, p=3):
    return ph(t, a, b) ** p


def io(t, a, b, p=3):
    """Symmetric ease. For travel between two places on screen."""
    x = ph(t, a, b)
    return .5 * (2 * x) ** p if x < .5 else 1 - .5 * (2 - 2 * x) ** p


def spring(t, a, dur=.6, bounce=.18):
    x = ph(t, a, a + dur)
    return 1 - math.exp(-6.5 * x) * math.cos(x * math.pi * (1.4 + 3 * bounce)) * (1 - x) if x < 1 else 1.


def mix(a, b, p):
    if isinstance(a, (tuple, list)):
        return tuple(mix(x, y, p) for x, y in zip(a, b))
    return a + (b - a) * p


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return c


def blend(a, b, p):
    """Mix two colors in sRGB."""
    return tuple(mix(rgb(a), rgb(b), clamp(p)))


def rnd(*seed):
    """Stable pseudo-random 0..1 from any numbers. Never use random() in a scene."""
    x = 0x9E3779B9
    for s in seed:
        x = (x ^ int(s * 1000 + 7919)) * 0x85EBCA6B & 0xFFFFFFFF
        x ^= x >> 13
    return (x * 0xC2B2AE35 & 0xFFFFFFFF) / 0xFFFFFFFF


@lru_cache(maxsize=256)
def svg(d):
    """Absolute M L H V Q C Z path data to a Skia path."""
    path, x, y = skia.Path(), 0., 0.
    for op, args in re.findall(r"([MLHVQCZ])([^MLHVQCZ]*)", d):
        v = [float(n) for n in re.findall(r"-?[\d.]+", args)]
        if op == "Z":
            path.close()
        elif op in "HV":
            x, y = (v[0], y) if op == "H" else (x, v[0])
            path.lineTo(x, y)
        else:
            {"M": path.moveTo, "L": path.lineTo, "Q": path.quadTo, "C": path.cubicTo}[op](*v)
            x, y = v[-2:]
    return path


# ---- stage ----------------------------------------------------------------
@lru_cache(maxsize=4096)
def _line(text, weight, mono, track):
    if mono:
        return lettering.shape(MONO_M if weight >= 500 else MONO, text, tracking=track, features={"liga": False})
    return lettering.shape(INTER, text, tracking=track, axes={"wght": weight})


class Stage:
    def __init__(self, canvas, W, H):
        self.c, self.W, self.H = canvas, W, H
        self.wide = W > H
        self.cx, self.cy = W / 2, H / 2
        # Content column shared by both formats.
        self.core = 1560 if self.wide else 940
        self.x0, self.x1 = self.cx - self.core / 2, self.cx + self.core / 2

    def paint(self, color, alpha=1., blur=0, stroke=0, cap="round"):
        r, g, b = rgb(color)
        p = skia.Paint(AntiAlias=True, Color=skia.Color(int(clamp(r, 0, 255)), int(clamp(g, 0, 255)), int(clamp(b, 0, 255)), int(255 * clamp(alpha) + .5)))
        if stroke:
            p.setStyle(skia.Paint.kStroke_Style)
            p.setStrokeWidth(stroke)
            p.setStrokeCap({"round": skia.Paint.kRound_Cap, "butt": skia.Paint.kButt_Cap}[cap])
            p.setStrokeJoin(skia.Paint.kRound_Join if cap == "round" else skia.Paint.kMiter_Join)
        if blur > .05:
            p.setImageFilter(skia.ImageFilters.Blur(blur, blur))
        return p

    def fill(self, color):
        self.c.clear(skia.Color(*[int(clamp(v, 0, 255)) for v in rgb(color)]))

    def rect(self, x, y, w, h, color, alpha=1., r=0, blur=0, stroke=0):
        """x,y is the top-left corner."""
        if w <= 0 or h <= 0 or alpha <= 0:
            return
        q = self.paint(color, alpha, blur, stroke, "butt")
        R = skia.Rect.MakeXYWH(x, y, w, h)
        self.c.drawRoundRect(R, r, r, q) if r else self.c.drawRect(R, q)

    def circle(self, x, y, r, color, alpha=1., stroke=0, blur=0):
        if r > 0 and alpha > 0:
            self.c.drawCircle(x, y, r, self.paint(color, alpha, blur, stroke))

    def line(self, x1, y1, x2, y2, color, width=2, alpha=1., cap="butt"):
        self.c.drawLine(x1, y1, x2, y2, self.paint(color, alpha, 0, width, cap))

    def poly(self, pts, color, width=0, alpha=1., upto=1., close=False, blur=0):
        """Filled polygon (width=0) or stroked polyline drawn up to a fraction of its length."""
        path = skia.Path()
        path.moveTo(*pts[0])
        for p in pts[1:]:
            path.lineTo(*p)
        if close:
            path.close()
        self.path(path, color, width, alpha, upto, blur)

    def path(self, path, color, width=0, alpha=1., upto=1., blur=0):
        if alpha <= 0 or upto <= 0:
            return
        if width and upto < 1:
            m, piece = skia.PathMeasure(path, False), skia.Path()
            m.getSegment(0, m.getLength() * upto, piece, True)
            path = piece
        self.c.drawPath(path, self.paint(color, alpha, blur, width))

    @contextmanager
    def group(self, x=0, y=0, scale=1., rot=0, alpha=1., blur=0, sx=None, sy=None):
        """Local space with its origin moved to x,y. alpha/blur apply to the group as one image."""
        self.c.save()
        self.c.translate(x, y)
        if rot:
            self.c.rotate(rot)
        self.c.scale(sx if sx is not None else scale, sy if sy is not None else scale)
        layer = alpha < .999 or blur > .05
        if layer:
            p = skia.Paint(Alphaf=clamp(alpha))
            if blur > .05:
                p.setImageFilter(skia.ImageFilters.Blur(blur, blur))
            self.c.saveLayer(None, p)
        try:
            yield self
        finally:
            if layer:
                self.c.restore()
            self.c.restore()

    @contextmanager
    def clip(self, x, y, w, h, r=0):
        self.c.save()
        R = skia.Rect.MakeXYWH(x, y, max(0, w), max(0, h))
        self.c.clipRRect(skia.RRect.MakeRectXY(R, r, r), True) if r else self.c.clipRect(R, True)
        try:
            yield self
        finally:
            self.c.restore()

    # -- type --
    def width(self, s, size, weight=600, mono=False, track=None):
        return _line(s, weight, mono, (0 if mono else -.035) if track is None else track).width(size)

    def text(self, s, x, y, size, color, weight=600, align=0., mono=False, alpha=1., blur=0, track=None):
        """Single line. y is the baseline. align 0 left, .5 center, 1 right. Returns advance width."""
        ln = _line(s, weight, mono, (0 if mono else -.035) if track is None else track)
        if alpha > 0:
            self.c.drawPath(ln.place(size, x, y, align=align).path, self.paint(color, alpha, blur))
        return ln.width(size)

    def fit(self, s, size, width, weight=600, mono=False):
        """Largest size up to `size` at which s fits in width."""
        return min(size, size * width / self.width(s, size, weight, mono))

    def words(self, s, x, y, size, color, t, start, gap=.07, dur=.28, align=.5, weight=600, end=None, rise=.22, accent=None):
        """A line whose words arrive one at a time into fixed final slots, then leave together at `end`.

        accent: {word_index: color}. Words never move after they settle, so the read is stable.
        """
        parts = s.split(" ")
        if align == .5 and self.width(s, size, weight) > self.W * .94:
            raise ValueError(f"Line too wide for frame: {s!r}")
        left = x - align * self.width(s, size, weight)
        gone = inn(t, end, end + .16, 2) if end is not None else 0
        if gone >= 1:
            return
        for i, w in enumerate(parts):
            a = start + i * gap
            if t < a:
                continue
            p = out(t, a, a + dur)
            dx = self.width(" ".join(parts[:i]) + " .", size, weight) - self.width(".", size, weight) if i else 0
            self.text(w, left + dx, y + size * rise * (1 - p) - size * .12 * gone, size, (accent or {}).get(i, color), weight,
                      alpha=ph(t, a, a + dur * .5) * (1 - gone), blur=size * .09 * (1 - p) + 6 * gone)

    # -- small vector icons, centered on x,y inside a box of side s --
    def icon(self, name, x, y, s, color, width=None, p=1., alpha=1.):
        w = width or s * .12
        k = s / 2
        if name == "check":
            self.poly([(x - .62 * k, y + .02 * k), (x - .16 * k, y + .48 * k), (x + .66 * k, y - .48 * k)], color, w, alpha, p)
        elif name == "cross":
            self.poly([(x - .5 * k, y - .5 * k), (x + .5 * k, y + .5 * k)], color, w, alpha, clamp(p * 2))
            if p > .5:
                self.poly([(x + .5 * k, y - .5 * k), (x - .5 * k, y + .5 * k)], color, w, alpha, clamp(p * 2 - 1))
        elif name == "arrow":
            self.poly([(x - .7 * k, y), (x + .7 * k, y)], color, w, alpha, p)
            if p > .6:
                self.poly([(x + .2 * k, y - .5 * k), (x + .7 * k, y), (x + .2 * k, y + .5 * k)], color, w, alpha)
        elif name == "lock":
            self.rect(x - .55 * k, y - .1 * k, 1.1 * k, .85 * k, color, alpha, r=.12 * k)
            self.c.drawArc(skia.Rect.MakeLTRB(x - .34 * k, y - .75 * k, x + .34 * k, y + .15 * k), 180, 180, False, self.paint(color, alpha, 0, w))
        elif name == "doc":
            path = skia.Path()
            for i, q in enumerate([(-.6, -.8), (.25, -.8), (.6, -.45), (.6, .8), (-.6, .8)]):
                (path.lineTo if i else path.moveTo)(x + q[0] * k, y + q[1] * k)
            path.close()
            self.path(path, color, w, alpha)
            for j in (-.15, .15, .45):
                self.line(x - .32 * k, y + j * k, x + .32 * k, y + j * k, color, w * .8, alpha)
        elif name == "cursor":
            pts = [(0, 0), (0, 1.45), (.36, 1.12), (.6, 1.66), (.82, 1.56), (.58, 1.04), (1.06, 1.02)]
            self.poly([(x + a * k, y + b * k) for a, b in pts], color, 0, alpha, close=True)
        else:
            raise ValueError(name)

    # -- brand --
    def mark(self, x, y, s, color, bars=(1., 1., 1.)):
        """Three-bar motif, centered. A graphic device. The logo is wordmark()."""
        k = s / 24
        for (by, bw), p in zip(((5, 24), (13, 24), (21, 8)), bars):
            self.rect(x - bw * k * p / 2, y + (by - 16) * k, bw * k * p, 6 * k, color)

    def wordmark(self, x, y, w, color=INK, front=1., fold=1.):
        """Official TechAnv lettering centered on x,y at width w. Vector redraw of techanv-logo.png.

        front: 0..1 left-to-right reveal of the letters. fold: 0..1 scale of the gradient A.
        """
        k = w / 390
        c = self.c
        c.save()
        c.translate(x - 217 * k, y - 32 * k)
        c.scale(k, k)
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(0, -20, 20 + 395 * front, 90))
        p = self.paint(color, 1, 0, 8.8)
        p.setStrokeCap(skia.Paint.kSquare_Cap)
        for d in LETTERS:
            c.drawPath(svg(d), p)
        c.restore()
        if fold > 0:
            c.translate(263, 34)
            c.scale(fold, fold)
            c.translate(-263, -34)
            for d, p0, p1, cols, pos in FOLD:
                q = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], cols, pos))
                c.drawPath(svg(d), q)
        c.restore()

    def endcard(self, t, start, url, line, ground=GRAY, ink=INK):
        """Shared signature. Three bars wipe the frame, tighten into rails and resolve into the wordmark. Allow 2.8 s.

        Covers the outgoing shot during the first .35 s, then paints the closing card.
        """
        if t < start:
            return
        H3 = self.H / 3
        if t < start + .36:
            for i in range(3):
                p = out(t, start + i * .05, start + .26 + i * .05, 3)
                self.rect(self.W * (1 - p) if i % 2 else 0, H3 * i - 1, self.W * p, H3 + 2, ink)
            return
        self.fill(ground)
        w = 760 if self.wide else 820
        k = w / 390
        my = self.cy - (70 if self.wide else 110)
        q = out(t, start + .36, start + .78, 4)
        front = io(t, start + .66, start + 1.02, 2)
        if front < 1:  # rails on the three stroke heights of the letters, cut away ahead of the reveal
            left = self.cx - w / 2
            for i, sy in enumerate((11.5, 31.5, 52)):
                h = mix(H3 + 2, 8.8 * k, q)
                yy = mix(H3 * i - 1, my + (sy - 32) * k - 4.4 * k, q)
                lo, hi = mix(0, left, q), mix(self.W, left + w, q)
                lo = max(lo, left + w * front) if front > 0 else lo
                self.rect(lo, yy, hi - lo, h, ink)
        if front > 0:
            self.wordmark(self.cx, my, w, ink, front, spring(t, start + .84, .5))
        base = my + 32 * k + (110 if self.wide else 130)
        self.words(line, self.cx, base, self.fit(line, 58, self.core), ink, t, start + .95, gap=.05)
        self.text(url, self.cx, base + 74, 36, blend(ink, ground, .3), 500, .5, alpha=out(t, start + 1.25, start + 1.5))


# Coordinates from assets/js/wordmark.js, in the original logo's 442 x 72 space.
LETTERS = ("M26 11.5H66", "M46 11.5V54", "M82 11.5H116", "M116 31.5H87Q85 31.5 85 34V41Q85 51.5 94 51.5H116",
           "M167 11.5H145Q135.5 11.5 135.5 24V39Q135.5 52 145 52H167", "M186.5 9V54.5", "M186.5 31.5H217.5", "M217.5 9V54.5",
           "M309 54.5V14Q309 11.5 311.5 11.5H313Q315 11.5 316 14L337.5 50Q339 52 341 52H342Q344.5 52 344.5 49V9",
           "M366 8L382 48Q386 56 390 48L405.5 8")
FOLD = (("M264 36L276 55C281 64 296 59 292 47L282 30Z", (264, 30), (271, 60), [0xFF2300FC, 0xFFD000EE], [0, 1]),
        ("M234.5 46L256 8C259 2 267 2 270 8L291 46Q292.6 49 292.5 51C283 40 262 41 250 56C243 65 229 56 234.5 46Z",
         (283, 6), (252, 55), [0xFF00DFC3, 0xFF176CE7, 0xFF3200FE], [0, .49, 1]))


# ---- sound ----------------------------------------------------------------
RATE = 48000


def _env(n, a, d):
    t = np.arange(n) / RATE
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def _noise(n, lo, hi, seed):
    f = np.fft.rfftfreq(n, 1 / RATE)
    z = np.fft.rfft(np.random.default_rng(seed).normal(0, 1, n))
    z *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    y = np.fft.irfft(z, n)
    return y / np.abs(y).max()


def sfx(kind, seed=0):
    """Return (mono float array, seconds from start to the attack)."""
    def t(n):
        return np.arange(n) / RATE
    if kind == "tick":  # small dry UI contact
        n = 3000
        return _noise(n, 1800, 9000, seed) * _env(n, .0004, .006) + .5 * np.sin(2 * np.pi * 2100 * t(n)) * _env(n, .0004, .008), 0
    if kind == "key":
        n = 5000
        return _noise(n, 500 + 90 * (seed % 5), 5200, seed) * _env(n, .0006, .012) + .6 * np.sin(2 * np.pi * (170 + 9 * (seed % 4)) * t(n)) * _env(n, .001, .018), 0
    if kind == "click":  # button press + release
        n = 9000
        y = np.zeros(n)
        for at, g in ((0, 1), (3600, .5)):
            y[at:at + 3000] += g * _noise(3000, 1200, 7000, seed + at) * _env(3000, .0004, .007)
        return y, 0
    if kind == "thud":  # soft heavy landing
        n = 30000
        f = 48 + 90 * np.exp(-t(n) / .03)
        return np.sin(2 * np.pi * np.cumsum(f) / RATE) * _env(n, .002, .13) + .18 * _noise(n, 200, 2200, seed) * _env(n, .001, .02), 0
    if kind == "slam":  # hard stop with a metallic tail
        n = 48000
        f = 44 + 130 * np.exp(-t(n) / .025)
        y = np.sin(2 * np.pi * np.cumsum(f) / RATE) * _env(n, .001, .2)
        for q, a in ((612, .12), (987, .08), (1490, .05)):
            y += a * np.sin(2 * np.pi * q * t(n)) * _env(n, .001, .16)
        return y + .4 * _noise(n, 300, 5000, seed) * _env(n, .0008, .03), 0
    if kind in ("whoosh", "sweep"):  # attack marks the peak of the pass
        n = int(RATE * (.5 if kind == "whoosh" else .9))
        x = np.linspace(0, 1, n)
        lo, hi = _noise(n, 200, 1400, seed), _noise(n, 1200, 7500, seed + 1)
        pk = .55
        e = np.where(x < pk, (x / pk) ** 2.4, ((1 - x) / (1 - pk)) ** 2)
        return (lo * (1 - e * .4) + hi * e * .8) * e, pk * n / RATE
    if kind == "rise":  # tension before a cut. Attack is the end.
        n = int(RATE * 1.1)
        x = np.linspace(0, 1, n)
        y = np.sin(2 * np.pi * np.cumsum(180 * 2 ** (2 * x)) / RATE) * .35 + _noise(n, 700, 6000, seed) * x
        return y * x ** 2.2 * np.minimum(1, (1 - x) * 40), n / RATE
    if kind in ("chime", "ok"):  # confirmation
        n = 60000
        fs = (659.3, 987.8, 1318.5) if kind == "chime" else (523.3, 784)
        y = sum(np.roll(np.sin(2 * np.pi * f * t(n)) * _env(n, .003, .28), i * 2600) * (.8 ** i) for i, f in enumerate(fs))
        return y, 0
    if kind == "error":  # low double pulse, not a buzzer
        n = 24000
        e = _env(n, .003, .07) + np.roll(_env(n, .003, .09), 6700)
        return (np.sin(2 * np.pi * 196 * t(n)) + .4 * np.sin(2 * np.pi * 293 * t(n))) * e, 0
    if kind == "shuffle":  # paper or many small items moving
        n = 24000
        g = np.zeros(n)
        for i, p in enumerate(np.random.default_rng(seed).integers(0, 20000, 26)):
            g[p:p + 1800] += _env(1800, .0008, .008)
        return _noise(n, 900, 7000, seed) * g, 0
    raise ValueError(kind)
