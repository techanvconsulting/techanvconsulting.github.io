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


# Label for the homepage index, then the page title written for search results.
SEARCH = {
    "openarmor": ("Windows endpoint detection", "OpenArmor: open-source EDR for Windows"),
    "secure-ai": ("AI code security", "Warden: security checks for AI coding agents"),
    "private-ai": ("Private document AI", "Local RAG: ask your PDFs without the cloud"),
    "follow-the-data": ("Data flow mapping", "Data flow mapping: follow the data"),
    "prompt-injection": ("Prompt injection", "What is prompt injection? A 23-second film"),
    "file-watch": ("Linux file monitoring", "Linux file change monitoring, explained"),
    "leaked-secret": ("Leaked keys in Git", "Leaked an API key in Git? What to do first"),
    "fix-first": ("Security review", "Security review: which findings to fix first"),
    "zero-trust": ("Zero trust", "What is zero trust? Explained in 22 seconds"),
    "run-it-yourself": ("Self-hosted AI agents", "Self-host the AI agent on your website"),
}


def v(path):
    return f"/{path}?v={hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:12]}"


def clock(t):
    return f"{int(t) // 60}:{int(t) % 60:02d}"


def films():
    mods = [make.film(p.stem.replace("_", "-")) for p in sorted((make.HERE / "films").glob("*.py")) if p.stem != "__init__"]
    return sorted(mods, key=lambda m: m.PAGE["order"])


def shell(title, desc, path, image, body, item, cls="", preload="", crumb=""):
    url = f"{SITE}/{path}/"
    crumbs = [("TechAnv", SITE + "/"), ("Films", SITE + "/films/")] + ([(crumb, url)] if path != "films" else [])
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
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:image:width" content="1280">
  <meta property="og:image:height" content="720">
  <meta property="og:image:alt" content="Still from {e(crumb or 'Follow the data')}, a short film by TechAnv">
  <meta property="og:locale" content="en_IN">
  <meta name="robots" content="max-image-preview:large, max-video-preview:-1">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="preload" href="/assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{v('assets/css/films.css')}">
  <script src="{v('assets/js/motion.js')}" defer></script>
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
        f'      <button data-seek="{t}"><img src="{base}-{i}.webp" srcset="{base}-{i}-480.webp 480w, {base}-{i}.webp 960w" sizes="(max-width: 760px) 92vw, 31vw" width="960" height="540" loading="lazy" decoding="async" alt="">'
        f'<h2>{e(h)}</h2><p>{e(d)}</p><time>Play from {clock(t)}</time></button>' for i, (t, h, d) in enumerate(p["beats"], 1))
    secs = "\n".join(f"      <section><h2>{e(h)}</h2><p>{e(d)}</p></section>" for h, d in p["sections"])
    links = "".join(f'<li><a class="arrow" href="{e(u)}">{e(n)}</a></li>' for n, u in p["links"])
    lines = "".join(f"<li>{e(x)}</li>" for x in p["transcript"])
    subject = p["cta"].replace("&", "%26").replace(" ", "%20").replace("?", "%3F")
    body = f"""    <div class="lead"><h1>{e(p['title'])}</h1><p>{e(p['intro'])}</p></div>
    <section class="theatre" aria-label="Film">
      <video controls playsinline preload="metadata" width="1920" height="1080" data-base="{base}" aria-label="{e(p['name'])} film. The on-screen text is transcribed below.">
        <source src="{base}.webm" type='video/webm; codecs="av01.0.09M.10, opus"'>
        <source src="{base}.mp4" type="video/mp4">
      </video>
      <script>document.currentScript.previousElementSibling.poster = matchMedia('(max-width: 760px) and (orientation: portrait)').matches ? '{base.replace("/films/", "/films/home/")}-tall.webp' : '{base}.webp'</script>
      <noscript><img src="{base}.webp" width="1920" height="1080" alt=""></noscript>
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
          "thumbnailUrl": f"{SITE}{base}.webp", "contentUrl": f"{SITE}{base}.mp4", "uploadDate": PUBLISHED[s] + "T00:00:00+05:30",
          "duration": f"PT{round(m.SECONDS)}S", "inLanguage": "en", "isFamilyFriendly": True, "transcript": " ".join(p["transcript"]),
          "hasPart": [{"@type": "Clip", "name": h, "startOffset": int(t), "endOffset": int(end), "url": f"{SITE}/{s}/?t={int(t)}"}
                      for (t, h, _), end in zip(p["beats"], [b[0] for b in p["beats"][1:]] + [m.SECONDS])],
          "publisher": {"@type": "Organization", "@id": SITE + "/#company", "name": "TechAnv Consulting", "url": SITE + "/", "logo": SITE + "/assets/img/techanv-logo.png"}}
    pre = f'\n  <meta property="og:video" content="{SITE}{base}.mp4">\n  <meta property="og:video:type" content="video/mp4">\n  <meta property="og:video:width" content="1920">\n  <meta property="og:video:height" content="1080">'
    return shell(f"{SEARCH[s][1]} | TechAnv", p["description"], s, base + "-card.jpg", body, ld, preload=pre, crumb=p["title"])


def index_page(ms):
    cards = "\n".join(
        f"""      <a class="film" href="/{m.SLUG}/"><figure><img src="/assets/films/home/{m.SLUG}.webp" srcset="/assets/films/home/{m.SLUG}-640.webp 640w, /assets/films/home/{m.SLUG}.webp 1280w{f', /assets/films/{m.SLUG}.webp 1920w' if i % 5 == 0 else ''}" sizes="(max-width: 760px) 92vw, {'97vw' if i % 5 == 0 else '48vw'}" width="1280" height="720" alt="" decoding="async"{' loading="lazy"' if i else ' fetchpriority="high"'}><video muted loop playsinline preload="none" data-webm="/assets/films/home/{m.SLUG}.webm" data-mp4="/assets/films/home/{m.SLUG}.mp4" aria-hidden="true"></video></figure><div><div><h2 class="arrow">{e(m.PAGE['title'])}</h2></div><time>{clock(m.SECONDS)}</time></div><p>{e(m.PAGE['intro'])}</p></a>"""
        for i, m in enumerate(ms))
    desc = "Short films from TechAnv on security, AI and the systems behind them. Every frame is drawn in code, and the source is public."
    body = f"""    <div class="lead"><h1>Short films about how systems fail.</h1><p>Each one takes a single problem we work on and shows it happening. They run about twenty seconds, make sense with the sound off, and are drawn entirely in code.</p></div>
    <div class="films">
{cards}
    </div>
    <section class="ask"><h2>Seen one of these<br> at your company?</h2><a class="btn primary arrow" href="mailto:contact@techanv.com?subject=I%20watched%20the%20films">Email our engineers</a></section>"""
    ld = {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i, "name": m.PAGE["title"], "url": f"{SITE}/{m.SLUG}/"} for i, m in enumerate(ms, 1)]}
    return shell("Short films on security and AI | TechAnv", desc, "films", "/assets/films/follow-the-data-card.jpg", body, ld, "index")


def homepage(ms):
    """Rewrite the films chapter and its ItemList between the markers in the homepage."""
    page = ROOT / "index.html"
    html = page.read_text()
    index = "\n".join(f'            <a href="{m.SLUG}/"><b>{i:02d}</b>{e(SEARCH[m.SLUG][0])}</a>' for i, m in enumerate(ms, 1))
    cards = "\n".join(f"""            <li class="film" data-clip="assets/films/home/{m.SLUG}"><a href="{m.SLUG}/">
              <figure><picture><source media="(max-width: 800px), (max-height: 539px)" srcset="assets/films/home/{m.SLUG}-tall.webp" width="720" height="1280"><img src="assets/films/home/{m.SLUG}.webp" srcset="assets/films/home/{m.SLUG}-640.webp 640w, assets/films/home/{m.SLUG}.webp 1280w" sizes="68vw" width="1280" height="720" loading="lazy" decoding="async" alt="Still from the film “{e(m.PAGE['title'].rstrip('.'))}”"></picture><time class="micro" datetime="PT{round(m.SECONDS)}S">{clock(m.SECONDS)}</time></figure>
              <h3 class="arrow">{e(m.PAGE['title'])}</h3>
              <p>{e(m.PAGE['intro'])}</p></a></li>""" for m in ms)
    chapter = f"""      <!-- films: written by filmkit/pages.py -->
      <section class="split films" id="films" aria-labelledby="films-title">
        <div class="rail">
          <div class="work-index">
            <p class="micro">Films <span class="reel-count">01 / {len(ms)}</span></p>
{index}
          </div>
          <div class="summary">
            <h2 id="films-title">Short films about how systems fail.</h2>
            <p>Each one shows a single problem we work on, in about twenty seconds.</p>
            <a class="btn arrow" href="films/">Watch all with sound</a>
          </div>
        </div>
        <div class="screening">
          <ol class="screen">
{cards}
          </ol>
        </div>
      </section>
      <!-- /films -->"""
    html, n = re.subn(r"      <!-- films: .*?<!-- /films -->", lambda _: chapter, html, flags=re.S)
    assert n == 1, "homepage markers missing"
    ld = re.search(r'(<script type="application/ld\+json">\s*)(\{.*?\})(\s*</script>)', html, re.S)
    data = json.loads(ld[2])
    graph = [x for x in data["@graph"] if x.get("@id") != SITE + "/#films"]
    next(x for x in graph if x["@type"] == "WebPage")["hasPart"] = {"@id": SITE + "/#films"}
    graph.append({"@type": "ItemList", "@id": SITE + "/#films", "name": "Short films about how systems fail", "url": SITE + "/films/", "numberOfItems": len(ms),
                  "itemListElement": [{"@type": "ListItem", "position": i, "name": m.PAGE["title"], "url": f"{SITE}/{m.SLUG}/"} for i, m in enumerate(ms, 1)]})
    data["@graph"] = graph
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/").replace("\n", "\n    ")
    html = html[: ld.start(2)] + text + html[ld.end(2):]
    for path in ("assets/css/styles.css", "assets/js/main.js", "assets/js/motion.js", "assets/css/signals.css", "assets/js/signals.js", "assets/js/wordmark.js", "assets/css/reel.css", "assets/js/reel.js"):
        html = re.sub(re.escape(path) + r"(\?v=\w+)?\"", v(path)[1:] + '"', html)
    page.write_text(html)
    for name in ("lab", "studio"):
        other = ROOT / name / "index.html"
        text = other.read_text()
        for script in ("motion", "wordmark"):
            text = re.sub(rf'assets/js/{script}\.js(\?v=\w+)?"', v(f"assets/js/{script}.js")[1:] + '"', text)
        other.write_text(re.sub(rf'"{name}\.js(\?v=\w+)?"', '"' + v(f"{name}/{name}.js").split("/")[-1] + '"', text))


def video_entry(m):
    s, p = m.SLUG, m.PAGE
    base = f"{SITE}/assets/films/{s}"
    return (f"    <video:video>\n      <video:thumbnail_loc>{base}-card.jpg</video:thumbnail_loc>\n      <video:title>{e(p['title'])}</video:title>\n"
            f"      <video:description>{e(p['description'])}</video:description>\n      <video:content_loc>{base}.mp4</video:content_loc>\n"
            f"      <video:duration>{round(m.SECONDS)}</video:duration>\n      <video:publication_date>{PUBLISHED[s]}T00:00:00+05:30</video:publication_date>\n    </video:video>\n")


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
    homepage(ms)
    site = ROOT / "sitemap.xml"
    xml = re.sub(r"\s*<!-- films -->.*<!-- /films -->", "", site.read_text(), flags=re.S)
    xml = re.sub(r"<urlset[^>]*>", '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">', xml)
    videos = {m.SLUG: video_entry(m) for m in ms}
    urls = "\n".join(f"  <url>\n    <loc>{SITE}/{k}/</loc>\n    <lastmod>{PUBLISHED.get(k, max(PUBLISHED.values()))}</lastmod>\n{videos.get(k, '')}  </url>" for k in pages)
    site.write_text(re.sub(r"\s*</urlset>", f"\n\n  <!-- films -->\n{urls}\n  <!-- /films -->\n\n</urlset>", xml))
    print(len(pages), "pages")


if __name__ == "__main__":
    main()
