# 100x: The agentic coding burnout — web deck

Five-minute talk, eleven slides. `data-timing` per slide sums to 300 s and the speaker-note time stamps follow it.
Same look as the other decks; reveal.js and the RISE logo are taken from `../fm1-emu-short/` (no copy here), so
serve the repo root:

    python3 -m http.server 8000      # then open http://localhost:8000/100x/

Keys: `S` speaker view, `F` full screen. PDF: `./make-pdf.py 100x --link` from the repo root; every page links to its
slide in the live deck.

The fifteen-minute version is `../100x-long/` (it uses the pictures in this folder's `assets/projects/`).

Slides: title · my GitHub 2019–2026 · 2026 month by month · one Sunday night · the pauses disappeared ·
from maker to reviewer · nothing tells you to stop · what I'm trying · for those of us who lead ·
the other side of 100x (a gallery of this year's projects in three rows: work on IoT ports, emulators and
simulators; work on agents and robots; synths and games for fun) · close.

The gallery uses YouTube thumbnails from youtube.com/@JoakimEriksson and pictures from the other decks. Pictures
under `assets/projects/` fall back to their GitHub or YouTube URL when the local copy is missing (so offline, copy them in).

## Data

The charts are drawn by the script at the bottom of `index.html` from arrays in the file:

* **Per year and per month:** the public contribution calendar for github.com/joakimeriksson, fetched 14 Dec 2026
  (2026: 5 928 by 13 Dec; November 2 376; 264 on 22 Nov; a 57-day streak 18 Oct–13 Dec; 41 % on weekends,
  about 11 % in 2019–2024 but already 43 % in 2025)
  from `/users/joakimeriksson/contributions?from=YYYY-01-01&to=YYYY-12-31`. Private contributions count only if they
  are switched on in the profile.
* **By hour, and the Sunday-night log:** GitHub commit search (`author:joakimeriksson`) on 14 Dec 2026: 865 unique
  commits from 22–30 Nov 2026, in Stockholm time (72 % outside 08–17; the Sunday-night log matches them).
* **Gallery tally:** the channel's Videos and Shorts tabs on 14 Dec 2026: 28 videos and 11 Shorts since September,
  about 200 000 views together (158 000 + 44 000, rounded as YouTube shows them), 84 000 of them on
  "I emulated the M-VAVE FM-1 so you can play it in a browser". Before that: four Sun SPOT videos, 2007–2009.
  New repositories since 1 Sep: 23 public non-fork ones under joakimeriksson plus 2 under mikroverk.
  Stars from the GitHub API (mikroverk/esp32sim 1 390, joakimeriksson/fm1-emu 399).
