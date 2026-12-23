"""Write /films/, one page per film and sitemap.xml from the PAGE data in films/."""
import hashlib
import json
import os
import re
from datetime import date
from html import escape as e
from pathlib import Path

import make

ROOT = Path(os.environ.get("SITE_ROOT", make.HERE.parent))
SITE = "https://techanv.com"
CREDITS = json.loads((make.HERE / "credits.json").read_text())
# Set once per film so a rebuild does not rewrite publication dates.
PUBLISHED = json.loads((make.HERE / "published.json").read_text()) if (make.HERE / "published.json").exists() else {}


def v(path):
    return f"/{path}?v={hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:12]}"


def clock(t):
    return f"{int(t) // 60}:{int(t) % 60:02d}"


def films():
    mods = [make.film(p.stem.replace("_", "-")) for p in sorted((make.HERE / "films").glob("*.py")) if p.stem != "__init__"]
    return sorted(mods, key=lambda m: m.PAGE["order"])


def shell(title, desc, path, image, body, item, cls="", preload=""):
    url = f"{SITE}/{path}/"
    crumbs = [("TechAnv", SITE + "/"), ("Films", SITE + "/films/")] + ([(title.split(" | ")[0], url)] if path != "films" else [])
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "TechAnv Consulting", "publisher": {"@id": SITE + "/#company"}},
        {"@type": "WebPage", "@id": url + "#page", "name": title, "description": desc, "url": url, "image": SITE + image, "inLanguage": "en",
         "isPartOf": {"@id": SITE + "/#website"}, "publisher": {"@id": SITE + "/#company"}, "mainEntity": {"@id": url + "#main"},
         "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(crumbs, 1)]}},
        {"@id": url + "#main", **item}]}
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <link rel="canonical" href="{SITE}/{path}/">
  <link rel="icon" href="/assets/img/techanv-favicon.ico">
  <meta name="theme-color" content="#cecece">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{SITE}/{path}/">
  <meta property="og:site_name" content="TechAnv Consulting">
  <meta property="og:type" content="{'video.other' if preload else 'website'}">
  <meta property="og:image" content="{SITE}{image}">{preload}
  <meta property="og:image:width" content="1920">
  <meta property="og:image:height" content="1080">
  <meta name="robots" content="max-image-preview:large">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="preload" href="/assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{v('assets/css/films.css')}">
  <script src="{v('assets/js/films.js')}" defer></script>
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')}</script>
</head>
<body{f' class="{cls}"' if cls else ''}>
  <a class="skip" href="#main">Skip to content</a>
  <header class="top">
    <a class="brand" href="/" aria-label="TechAnv Consulting home"><img src="/assets/img/techanv-logo.png" width="442" height="72" alt="TechAnv"></a>
    <nav aria-label="Main"><a href="/films/">Films</a><a class="wide" href="/lab/">Lab</a><a class="wide" href="https://blog.techanv.com">Blog</a><a class="arrow" href="mailto:contact@techanv.com">Let’s talk</a></nav>
  </header>
  <main id="main">
{body}
  </main>
  <footer>
    <div><a href="mailto:contact@techanv.com">contact@techanv.com</a><a href="tel:+919407601376">+91 94076 01376</a></div>
    <div><a href="/">Home</a><a href="/films/">Films</a><a href="/lab/">Engineering lab</a><a href="/studio/">Signal Studio</a><a href="https://github.com/techanvconsulting">GitHub</a><a href="https://www.linkedin.com/company/techanv">LinkedIn</a></div>
    <p>© TechAnv Consulting, Ramkrishnapur, Pakhanjur, Chhattisgarh, India</p>
  </footer>
</body>
</html>
"""


def film_page(m, following):
    s, p = m.SLUG, m.PAGE
    base = f"/assets/films/{s}"
    tr = CREDITS[m.MUSIC["file"]]
    beats = "\n".join(
        f'      <button data-seek="{t}"><img src="{base}-{i}.webp" width="960" height="540" loading="lazy" alt="">'
        f'<h2>{e(h)}</h2><p>{e(d)}</p><time>Play from {clock(t)}</time></button>' for i, (t, h, d) in enumerate(p["beats"], 1))
    secs = "\n".join(f"      <section><h2>{e(h)}</h2><p>{e(d)}</p></section>" for h, d in p["sections"])
    links = "".join(f'<li><a class="arrow" href="{e(u)}">{e(n)}</a></li>' for n, u in p["links"])
    lines = "".join(f"<li>{e(x)}</li>" for x in p["transcript"])
    subject = p["cta"].replace("&", "%26").replace(" ", "%20").replace("?", "%3F")
    body = f"""    <div class="lead"><h1>{e(p['title'])}</h1><p>{e(p['intro'])}</p></div>
    <section class="theatre" aria-label="Film">
      <video controls playsinline preload="metadata" width="1920" height="1080" poster="{base}.webp" data-base="{base}" aria-label="{e(p['name'])} film. The on-screen text is transcribed below.">
        <source src="{base}.webm" type='video/webm; codecs="av01.0.09M.10, opus"'>
        <source src="{base}.mp4" type="video/mp4">
      </video>
      <div class="bar">
        <div><button data-format="wide" aria-pressed="true">Landscape</button><button data-format="vertical" aria-pressed="false">Vertical</button></div>
        <div><a href="{base}.webm" download>Download WebM</a><a href="{base}.mp4" download>Download MP4</a></div>
      </div>
    </section>
    <div class="beats">
{beats}
    </div>
    <div class="prose">
{secs}
      <section><h2>Go deeper</h2><div><ul>{links}</ul>
        <details><summary>On-screen text</summary><ol>{lines}</ol></details>
        <details><summary>About this film</summary><p>{e(p['note'])}</p><p>Music: <a href="{e(tr['url'])}">“{e(tr['title'])}” by {e(tr['artist'])}</a>, {tr['license']}, excerpted and mixed with sound effects. Everything on screen is drawn in code. <a href="https://github.com/techanvconsulting/techanvconsulting.github.io/tree/main/filmkit">See the source</a>.</p></details>
      </div></section>
    </div>
    <section class="ask"><h2>What’s slowing<br> your team down?</h2><a class="btn primary arrow" href="mailto:contact@techanv.com?subject={e(subject)}">Email our engineers</a></section>
    <a class="next" href="/{following.SLUG}/"><p>Next film, {round(following.SECONDS)} seconds</p><h2 class="arrow">{e(following.PAGE['title'])}</h2></a>"""
    ld = {"@type": "VideoObject", "name": p["title"], "description": p["description"],
          "thumbnailUrl": f"{SITE}{base}.webp", "contentUrl": f"{SITE}{base}.mp4", "uploadDate": PUBLISHED[s],
          "duration": f"PT{round(m.SECONDS)}S", "publisher": {"@type": "Organization", "name": "TechAnv Consulting", "url": SITE + "/"}}
    pre = f'\n  <meta property="og:video" content="{SITE}{base}.mp4">\n  <meta property="og:video:type" content="video/mp4">'
    return shell(f"{p['title']} | TechAnv", p["description"], s, base + ".webp", body, ld, preload=pre)


def index_page(ms):
    cards = "\n".join(
        f"""      <a class="film" href="/{m.SLUG}/"><figure><img src="/assets/films/{m.SLUG}.webp" width="1920" height="1080" alt=""{' loading="lazy"' if i > 1 else ''}><video muted loop playsinline preload="none" data-webm="/assets/films/{m.SLUG}.webm" data-mp4="/assets/films/{m.SLUG}.mp4" aria-hidden="true"></video></figure><div><div><h2 class="arrow">{e(m.PAGE['title'])}</h2></div><time>{clock(m.SECONDS)}</time></div><p>{e(m.PAGE['intro'])}</p></a>"""
        for i, m in enumerate(ms))
    desc = "Short films from TechAnv on security, AI and the systems behind them. Every frame is drawn in code, and the source is public."
    body = f"""    <div class="lead"><h1>Short films about how systems fail.</h1><p>Each one takes a single problem we work on and shows it happening. They run about twenty seconds, make sense with the sound off, and are drawn entirely in code.</p></div>
    <div class="films">
{cards}
    </div>
    <section class="ask"><h2>Seen one of these<br> at your company?</h2><a class="btn primary arrow" href="mailto:contact@techanv.com?subject=I%20watched%20the%20films">Email our engineers</a></section>"""
    ld = {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i, "url": f"{SITE}/{m.SLUG}/"} for i, m in enumerate(ms, 1)]}
    return shell("Short films on security and AI | TechAnv", desc, "films", "/assets/films/follow-the-data.webp", body, ld, "index")


def main():
    ms = films()
    for m in ms:
        assert len(m.PAGE["description"]) <= 160, (m.SLUG, "description too long")
        PUBLISHED.setdefault(m.SLUG, date.today().isoformat())
    (make.HERE / "published.json").write_text(json.dumps(PUBLISHED, indent=1) + "\n")
    pages = {"films": index_page(ms)} | {m.SLUG: film_page(m, ms[(i + 1) % len(ms)]) for i, m in enumerate(ms)}
    for path, html in pages.items():
        (ROOT / path).mkdir(exist_ok=True)
        (ROOT / path / "index.html").write_text(html)
    site = ROOT / "sitemap.xml"
    xml = re.sub(r"\s*<!-- films -->.*<!-- /films -->", "", site.read_text(), flags=re.S)
    urls = "\n".join(f"  <url>\n    <loc>{SITE}/{k}/</loc>\n    <lastmod>{PUBLISHED.get(k, max(PUBLISHED.values()))}</lastmod>\n  </url>" for k in pages)
    site.write_text(re.sub(r"\s*</urlset>", f"\n\n  <!-- films -->\n{urls}\n  <!-- /films -->\n\n</urlset>", xml))
    print(len(pages), "pages")


if __name__ == "__main__":
    main()
