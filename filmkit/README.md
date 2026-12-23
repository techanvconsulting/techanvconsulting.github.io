# TechAnv film studio

Every film on techanv.com is code. `films/<slug>.py` draws one frame for any moment in time,
`kit.py` holds the stage, type, brand mark and synthesized foley, `make.py` renders and `pages.py` writes the web pages.

    uv venv venv --python 3.12
    uv pip install --python venv/bin/python -r requirements.txt
    venv/bin/python make.py openarmor sheet            # contact sheet
    venv/bin/python make.py openarmor build            # landscape + vertical, WebM + MP4 + posters
    venv/bin/python make.py openarmor check            # frame count, size, loudness
    venv/bin/python pages.py                           # rebuild /films/ and the film pages

Needs FFmpeg with libsvtav1, libopus and libx264. Music lives in `audio/` and is not committed.
Sources and licences are in `credits.json`. Download a track again from its page before rebuilding.

Direction follows the Cinetic Studio skill (github.com/Leonxlnx/cinetic, MIT). `vendor/` holds three of its scripts.
Inter and JetBrains Mono are under the SIL Open Font License.

The homepage chapter uses short silent cuts. After rebuilding a film, run `python previews.py <film>` and then `python pages.py`, which also rewrites the films chapter in `index.html` and the video entries in `sitemap.xml`.
