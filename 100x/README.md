# 100x: The agentic coding burnout — web deck

Five-minute talk, eleven slides. `data-timing` per slide sums to 300 s and the speaker-note time stamps follow it.
Same look as the other decks; reveal.js and the RISE logo are taken from `../fm1-emu-short/` (no copy here), so
serve the repo root:

    python3 -m http.server 8000      # then open http://localhost:8000/100x/

Keys: `S` speaker view, `F` full screen. PDF: `./make-pdf.py 100x`.

Slides: title · my GitHub 2019–2026 · 2026 month by month · one Sunday night · the pauses disappeared ·
from maker to reviewer · nothing tells you to stop · what I'm trying · for those of us who lead ·
the other side of 100x (a gallery of this year's projects in three rows: work on IoT ports, emulators and
simulators; work on agents and robots; synths and games for fun) · close.

The gallery uses YouTube thumbnails from youtube.com/@JoakimEriksson and pictures from the other decks. Pictures
under `assets/projects/` fall back to their GitHub or YouTube URL when the local copy is missing (so offline, copy them in).

## Data

The charts are drawn by the script at the bottom of `index.html` from arrays in the file:

* **Per year and per month:** the public contribution calendar for github.com/joakimeriksson, fetched 30 Nov 2026
  (`/users/joakimeriksson/contributions?from=YYYY-01-01&to=YYYY-12-31`). Private contributions count only if they
  are switched on in the profile.
* **By hour, and the Sunday-night log:** GitHub commit search (`author:joakimeriksson`), the 788 commits from
  22–30 Nov 2026, in Stockholm time.
* **Gallery tally:** the channel's Videos and Shorts tabs on 30 Nov 2026: 18 videos and 9 Shorts from the last two
  months, about 170 000 views together (132 000 + 37 500, rounded as YouTube shows them), 75 000 of them on
  "I emulated the M-VAVE FM-1 so you can play it in a browser". Before that: four Sun SPOT videos, 2007–2009.
  Stars from the GitHub API (mikroverk/esp32sim 1 326, joakimeriksson/fm1-emu 341).
