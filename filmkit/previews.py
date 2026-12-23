"""Cut the silent homepage previews, their posters and the share cards from the finished films.

    python previews.py            every film
    python previews.py zero-trust one film
"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import make

FILMS = make.HERE.parent / "assets" / "films"
HOME = FILMS / "home"
LENGTH = 8
os.environ["SVT_LOG"] = "1"
# The preview opens on the first chapter unless a film reads better from elsewhere.
START = {}


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *map(str, args)], check=True)


def cut(slug):
    start = START.get(slug, max(0, make.film(slug).PAGE["beats"][0][0] - 0.4))
    for src, name, size in ((slug, slug, "1280:720"), (f"{slug}-vertical", f"{slug}-tall", "720:1280")):
        clip = ["-ss", start, "-t", LENGTH, "-i", FILMS / f"{src}.webm", "-an", "-vf", f"fps=30,scale={size}:flags=lanczos"]
        ff(*clip, "-c:v", "libsvtav1", "-preset", 8, "-crf", 35, "-g", 240, "-pix_fmt", "yuv420p10le", "-svtav1-params", "lp=2", "-cues_to_front", 1, HOME / f"{name}.webm")
        ff(*clip, "-c:v", "libx264", "-threads", 2, "-preset", "fast", "-crf", 27, "-pix_fmt", "yuv420p", "-movflags", "+faststart", HOME / f"{name}.mp4")
        ff("-i", FILMS / f"{src}.webp", "-vf", f"scale={size}:flags=lanczos", "-quality", 82, HOME / f"{name}.webp")
    ff("-i", HOME / f"{slug}.webp", "-vf", "scale=640:-2:flags=lanczos", "-quality", 78, HOME / f"{slug}-640.webp")
    for i in (1, 2, 3):
        ff("-i", FILMS / f"{slug}-{i}.webp", "-vf", "scale=480:-2:flags=lanczos", "-quality", 78, FILMS / f"{slug}-{i}-480.webp")
    # JPEG because several link unfurlers still ignore WebP.
    ff("-i", FILMS / f"{slug}.webp", "-vf", "scale=1280:720:flags=lanczos", "-pix_fmt", "yuvj420p", "-q:v", 3, FILMS / f"{slug}-card.jpg")
    return slug


if __name__ == "__main__":
    HOME.mkdir(exist_ok=True)
    slugs = sys.argv[1:] or [p.stem.replace("_", "-") for p in sorted((make.HERE / "films").glob("*.py")) if p.stem != "__init__"]
    with ThreadPoolExecutor(4) as pool:
        for slug in pool.map(cut, slugs):
            print("cut", slug, flush=True)
