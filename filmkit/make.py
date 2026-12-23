"""Film builder.

  python make.py SLUG sheet [--tall] [--every .5] [--from 0 --to 9]   contact sheet
  python make.py SLUG still --tall 3.2 4.0                            full-size frames
  python make.py SLUG strip 3.2 [--n 8]                               consecutive frames from 3.2 s
  python make.py SLUG build [--wide|--tall]                           picture, sound, webm, mp4, poster
  python make.py SLUG check                                           inspect the delivered files
"""
import argparse
import fcntl
import importlib
import json
import os
import subprocess as sp
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE / "vendor")]
import kit  # noqa: E402
import skia  # noqa: E402

OUT = HERE.parent / "assets" / "films"
WORK = HERE / ".work"
JOBS = int(os.environ.get("JOBS", 3))
FF = ["ffmpeg", "-hide_banner", "-v", "error", "-y"]


def film(slug):
    return importlib.import_module("films." + slug.replace("-", "_"))


def dims(tall):
    return (1080, 1920) if tall else (1920, 1080)


def frame(m, t, tall, scale=1., surface=None):
    W, H = dims(tall)
    s = surface or skia.Surface(round(W * scale), round(H * scale))
    c = s.getCanvas()
    c.save()
    c.scale(scale, scale)
    c.clear(skia.ColorBLACK)
    m.scene(kit.Stage(c, W, H), max(0, t))
    c.restore()
    a = np.empty((s.height(), s.width(), 4), "u1")
    s.readPixels(skia.ImageInfo.Make(s.width(), s.height(), skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a, s.width() * 4, 0, 0)
    return a[..., :3]


def exposed(m, i, tall, surface=None):
    """Average subframes where the film asks for motion blur: BLUR = [(from, to, samples)]."""
    t = i / kit.FPS
    n = max([k for a, b, k in getattr(m, "BLUR", ()) if a <= t < b], default=1)
    if n == 1:
        return frame(m, t, tall, 1, surface)
    cuts = getattr(m, "CUTS", ())
    acc = np.zeros((*dims(tall)[::-1], 3), "u2")
    for k in range(n):
        u = t + (k / n) * .5 / kit.FPS
        if any(t < c <= u for c in cuts):
            u = t
        acc += frame(m, u, tall, 1, surface)
    return ((acc + n // 2) // n).astype("u1")


def _segment(a):
    slug, tall, lo, hi, path = a
    m, (W, H) = film(slug), dims(tall)
    surf = skia.Surface(W, H)
    p = sp.Popen(FF + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(kit.FPS), "-i", "-",
                       "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p10le,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
                       "-c:v", "libx264", "-preset", "ultrafast", "-crf", "6", "-threads", "2", path], stdin=sp.PIPE)
    for i in range(lo, hi):
        p.stdin.write(exposed(m, i, tall, surf).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("segment failed")
    return path


def picture(slug, tall):
    m = film(slug)
    n = round(m.SECONDS * kit.FPS)
    d = WORK / slug / ("tall" if tall else "wide")
    d.mkdir(parents=True, exist_ok=True)
    step = -(-n // (JOBS * 4))
    todo = [(slug, tall, a, min(n, a + step), str(d / f"{a:05d}.mkv")) for a in range(0, n, step)]
    with ProcessPoolExecutor(JOBS) as ex:
        parts = list(ex.map(_segment, todo))
    (d / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
    sp.run(FF + ["-f", "concat", "-safe", "0", "-i", str(d / "list.txt"), "-c", "copy", str(d / "master.mkv")], check=True)
    for p in parts:
        os.unlink(p)
    return d / "master.mkv"


def audio(slug):
    """MUSIC = dict(file, start, db, fade_in, fade_out, duck=[(t, dB, seconds)]); CUES = [(t, kind, dB, pan)]."""
    m = film(slug)
    n = round(m.SECONDS * kit.RATE)
    mu = m.MUSIC
    raw = sp.run(FF + ["-ss", str(mu.get("start", 0)), "-t", str(m.SECONDS), "-i", str(HERE / "audio" / mu["file"]),
                       "-f", "f32le", "-ar", str(kit.RATE), "-ac", "2", "-"], stdout=sp.PIPE, check=True).stdout
    bed = np.frombuffer(raw, "<f4").reshape(-1, 2)[:n].copy()
    bed = np.pad(bed, ((0, n - len(bed)), (0, 0)))
    bed *= 10 ** (-20 / 20) / np.sqrt((bed ** 2).mean()) * 10 ** (mu.get("db", 0) / 20)
    tt = np.arange(n) / kit.RATE
    env = np.clip(tt / mu.get("fade_in", .02), 0, 1) * np.clip((m.SECONDS - tt) / mu.get("fade_out", 1.2), 0, 1)
    for at, db, length in mu.get("duck", ()):  # a quick dip, then recovery
        x = tt - at
        env *= 10 ** (-abs(db) * np.where(x < 0, np.clip(1 + x / .04, 0, 1), np.clip(1 - x / length, 0, 1)) / 20)
    bus = bed * env[:, None]
    for j, cue in enumerate(m.CUES):
        at, kind, db, pan = (*cue, -12, 0)[:4] if len(cue) < 4 else cue
        y, hit = kit.sfx(kind, j)
        y = y / np.abs(y).max() * 10 ** (db / 20)
        k = round((at - hit) * kit.RATE)
        y = y[max(0, -k):]
        k = max(0, k)
        y = y[:max(0, n - k)]
        bus[k:k + len(y)] += y[:, None] * np.sqrt([1 - pan, 1 + pan])
    d = WORK / slug
    d.mkdir(parents=True, exist_ok=True)
    src, dst = d / "mix.f32", d / "mix.wav"
    bus.astype("<f4").tofile(src)
    inp = ["-f", "f32le", "-ar", str(kit.RATE), "-ac", "2", "-i", str(src)]
    ln = "loudnorm=I=-15:TP=-2:LRA=11"
    log = sp.run(["ffmpeg", "-hide_banner", *inp, "-af", ln + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    q = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    sp.run(FF + inp + ["-af", f"{ln}:measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true", "-ar", "48000", str(dst)], check=True)
    src.unlink()
    return dst


def encode(slug, tall, master, wav):
    OUT.mkdir(parents=True, exist_ok=True)
    name = slug + ("-vertical" if tall else "")
    tags = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
    src = ["-i", str(master), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-map_metadata", "-1"]
    # 10-bit AV1 keeps flat gradients clean at a fraction of the H.264 size.
    webm = sp.Popen(FF + src + ["-pix_fmt", "yuv420p10le", "-c:v", "libsvtav1", "-preset", "5", "-crf", "24", "-g", "240", "-svtav1-params", "tune=0:lp=2",
                                *tags, "-c:a", "libopus", "-b:a", "160k", "-cues_to_front", "1", str(OUT / f"{name}.webm")], stderr=sp.DEVNULL)
    mp4 = sp.Popen(FF + src + ["-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M", "-threads", "4",
                               *tags, "-af", "volume=-0.9dB", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(OUT / f"{name}.mp4")])
    if webm.wait() or mp4.wait():
        raise RuntimeError("encode failed")


def poster(slug, tall):
    m = film(slug)
    t = m.PAGE.get("poster_tall" if tall else "poster", m.PAGE["poster"])
    img = frame(m, t, tall)
    skia.Image.fromarray(np.dstack([img, np.full(img.shape[:2], 255, "u1")]).copy(), colorType=skia.kRGBA_8888_ColorType).save(
        str(OUT / f"{slug}{'-vertical' if tall else ''}.webp"), skia.kWEBP, 88)
    if not tall:
        for i, (at, *_rest) in enumerate(m.PAGE["beats"]):
            write(OUT / f"{slug}-{i + 1}.webp", frame(m, at, False, .5))


def write(path, img):
    skia.Image.fromarray(np.dstack([img, np.full(img.shape[:2], 255, "u1")]).copy(), colorType=skia.kRGBA_8888_ColorType).save(
        str(path), skia.kWEBP if str(path).endswith("webp") else skia.kPNG, 88)


def sheet(slug, times, tall, path, cols=None):
    m = film(slug)
    sc = .2 if tall else .25
    cells = []
    for t in times:
        im = frame(m, t, tall, sc).copy()
        s = skia.Surface(im.shape[1], im.shape[0])
        c = s.getCanvas()
        c.drawImage(skia.Image.fromarray(np.dstack([im, np.full(im.shape[:2], 255, "u1")]).copy(), colorType=skia.kRGBA_8888_ColorType), 0, 0)
        c.drawRect(skia.Rect.MakeWH(58, 18), skia.Paint(Color=0xFF000000))
        c.drawString(f"{t:.2f}", 4, 14, skia.Font(skia.Typeface.MakeFromFile(kit.MONO), 13), skia.Paint(Color=0xFFFFFFFF, AntiAlias=True))
        cells.append(np.pad(s.makeImageSnapshot().toarray(colorType=skia.kRGB_888x_ColorType)[..., :3], ((0, 6), (0, 6), (0, 0)), constant_values=255))
    cols = cols or (8 if tall else 4)
    while len(cells) % cols:
        cells.append(np.full_like(cells[0], 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    write(path, np.vstack([np.hstack(cells[i:i + cols]) for i in range(0, len(cells), cols)]))
    print(path)


def check(slug):
    m, bad = film(slug), []

    def one(f):
        p = json.loads(sp.run(["ffprobe", "-v", "error", "-count_packets", "-show_entries", "stream=codec_name,width,height,nb_read_packets,r_frame_rate:format=duration,size", "-of", "json", str(f)], capture_output=True, text=True).stdout)
        v, a = p["streams"][0], p["streams"][1]
        r = sp.run(["ffmpeg", "-hide_banner", "-i", str(f), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        s = r[r.rindex("Summary"):]
        lufs, tp = (float(s.split(k)[1].split()[0]) for k in ("I:", "Peak:"))
        ok = int(v["nb_read_packets"]) == round(m.SECONDS * kit.FPS) and tp < -1 and abs(lufs + 15) < 1.5
        return ok, f"{'ok ' if ok else 'BAD'} {f.name:34} {v['codec_name']}/{a['codec_name']} {v['width']}x{v['height']} {v['nb_read_packets']}f {int(p['format']['size'])/1e6:.2f}MB {lufs} LUFS {tp} dBTP"
    files = [OUT / f"{slug}{s}.{e}" for s in ("", "-vertical") for e in ("webm", "mp4")]
    with ThreadPoolExecutor(4) as ex:
        for ok, line in ex.map(one, files):
            print(line)
            bad += [] if ok else [line]
    return not bad


def slot(limit=1):
    """Wait for one of a few build slots so parallel builds never swamp the machine."""
    WORK.mkdir(exist_ok=True)
    while True:
        for i in range(limit):
            f = open(WORK / f"slot{i}", "w")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return f
            except BlockingIOError:
                f.close()
        time.sleep(1)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("slug")
    p.add_argument("cmd", choices=["sheet", "still", "strip", "build", "sound", "poster", "check"])
    p.add_argument("at", nargs="*", type=float)
    p.add_argument("--tall", action="store_true")
    p.add_argument("--wide", action="store_true")
    p.add_argument("--every", type=float, default=.5)
    p.add_argument("--from", dest="lo", type=float, default=0)
    p.add_argument("--to", dest="hi", type=float)
    p.add_argument("--n", type=int, default=8)
    a = p.parse_args()
    d = WORK / a.slug / "review"
    k = "tall" if a.tall else "wide"
    if a.cmd == "sheet":
        sheet(a.slug, list(np.arange(a.lo, a.hi or film(a.slug).SECONDS, a.every)), a.tall, d / f"sheet-{k}.png")
    elif a.cmd == "strip":
        sheet(a.slug, [a.at[0] + i / kit.FPS for i in range(a.n)], a.tall, d / f"strip-{k}.png")
    elif a.cmd == "still":
        d.mkdir(parents=True, exist_ok=True)
        for t in a.at:
            write(d / f"{k}-{t:06.2f}.png", frame(film(a.slug), t, a.tall))
            print(d / f"{k}-{t:06.2f}.png")
    elif a.cmd == "sound":
        print(audio(a.slug))
    elif a.cmd == "poster":
        poster(a.slug, False), poster(a.slug, True)
    elif a.cmd == "check":
        sys.exit(not check(a.slug))
    else:
        os.nice(10)
        held = slot()  # noqa: F841  released when the process exits
        wav = audio(a.slug)

        def one(tall):
            master = picture(a.slug, tall)
            encode(a.slug, tall, master, wav)
            poster(a.slug, tall)
            master.unlink()
            print("built", a.slug, "tall" if tall else "wide", flush=True)
        # Each format renders in its own processes, so the two run side by side.
        with ThreadPoolExecutor(2) as ex:
            list(ex.map(one, [False, True] if a.wide == a.tall else [a.tall]))


if __name__ == "__main__":
    main()
