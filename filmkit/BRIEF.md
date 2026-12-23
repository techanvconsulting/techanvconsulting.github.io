# Film contract

One film = `films/<slug_with_underscores>.py`. Edit only that file. Never edit kit.py, make.py, other films, index.html or assets/css|js. Put special helpers in your own film. Never commit.

Exports: `SLUG`, `SECONDS` (18-24, ending 2.8 s after the endcard starts), `scene(g, t)`, `MUSIC`, `CUES`, `PAGE`, optional `BLUR=[(from,to,samples)]` (short windows, 4 samples, never over an endcard hold) and `CUTS=[t]`.

    MUSIC = dict(file="baryon.mp3", start=…, db=0, fade_out=1.4, duck=[(t, 5, .35)])   # start: choose so a beat (credits.json bpm/beat0) falls on t=0
    CUES  = [(t, kind, dB, pan)]   # tick key click thud slam whoosh sweep rise chime ok error shuffle. -8 loud … -20 faint. Main hits only.
    PAGE = dict(order=N, name="Short name", title="Page h1", description="≤155 chars", poster=t, poster_tall=t,
      intro="1-2 sentences", beats=[(t, "Heading", "1-2 sentences")]*3,     # t = a strong readable frame, still becomes a card
      sections=[("Heading","paragraph")]*2or3, links=[("Label","https://…")], cta="Mail subject",
      transcript=["every line of on-screen copy, in order"], note="what is illustrative / what is real")

Rules
- Both formats from one scene(): 1920x1080 and 1080x1920. Compose each (g.wide). In vertical keep key content in y 220..1560, body type ≥ 34 px. Landscape code/UI type ≥ 28 px.
- First 2 s: something specific and moving. Start with visible content at t=0 (no black or empty frame). A new visual development at least every ~1 s. No screen with only a caret or drift.
- One headline line at a time, ≤ 5-6 words, sans, sentence case, held long enough to read (≥1.2 s after the last word). Never overlapping UI. Hard cuts on beats and match moves, no crossfade slideshow.
- Put the idea into the motion: at least two memorable transformations of the subject's own material (one either side of midpoint). Bars from the TechAnv mark can be a motif.
- g.endcard(t, SECONDS-2.8, "techanv.com/<slug>", "closing line ≤ 5 words") closes every film.
- Only claims supported by the repos, homepage or well-established public fact. No invented statistics, customers, or endorsements. Fake data must look safe (example names, RFC 5737 IPs, obviously fake keys). No other company's logos.
- Copy: plain, specific, no hype, no em dashes, no "X, not Y" slogans, no triads of fragments.

Verify: view `sheet` for both formats, `still` for dense moments, `strip` across the hardest transitions. Fix overlaps, clipped type, dead time, weak contrast. Then `build` (queues for a slot, may take several minutes: run it in the background), then `check` must print ok ×4, then look at two or three frames extracted from the finished .webm.
Run python as `venv/bin/python make.py …` from filmkit/.
