# 100x: The agentic coding burnout — 15-minute web deck

Fifteen-minute talk, seventeen slides. `data-timing` per slide sums to 785 s (13:05), timed at my real speaking pace
(the five-minute version, planned at 300 s, ran 7–8 minutes); the speaker-note time stamps follow it.
The five-minute version is `../100x/`; this one takes its gallery pictures from `../100x/assets/projects/`, and
reveal.js and the RISE logo from `../fm1-emu-short/` (no copies here), so serve the repo root:

    python3 -m http.server 8000      # then open http://localhost:8000/100x-long/

Keys: `S` speaker view, `F` full screen. PDF: `./make-pdf.py 100x-long --link` from the repo root; every page links to its slide in the live deck.

Slides: title · my GitHub 2019–2026 · 2026 month by month · one Sunday night · it's not just me (Berkeley/HBR) ·
one project start to finish (fm1-emu, 18 days) · the price: released before it was tested · the pauses disappeared ·
from maker to reviewer · nothing tells you to stop · feeling fast is not being fast (METR, MIT) ·
what I'm trying: before I start · …and how I stop · for those of us who lead · an AI practice (Berkeley/HBR) ·
the other side of 100x (a gallery of this year's projects in three rows: work on IoT ports, emulators and
simulators; work on agents and robots; synths and games for fun) · close.

The gallery uses YouTube thumbnails from youtube.com/@JoakimEriksson and pictures from the other decks. Pictures
under `../100x/assets/projects/` fall back to their GitHub or YouTube URL when the local copy is missing (so offline, copy them in).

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
* **fm1-emu, per day:** GitHub API commits of joakimeriksson/fm1-emu up to 27 Oct 2026 00:00 UTC, 255 commits, in
  Stockholm time (68 % on weekends or outside 08–17, 22 between 00 and 05). The story (FM-1 SID offered on 11 Oct,
  issues #22/#24 on 19 Oct, the unit on 23 Oct, four recoveries): `../fm1-emu/` and its tech report.

## Research

* Ranganathan & Ye, "AI Doesn't Reduce Work—It Intensifies It", HBR, 9 Feb 2026 (paywalled); the quotes and the
  "AI practice" recommendations are the authors' words in UC Berkeley's interview, vcresearch.berkeley.edu/node/29618
  (18 Feb 2026). Eight-month ethnography, one ~200-person US tech company, in progress.
* METR, metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/ (16 developers, 246 tasks; expected +24 %,
  felt +20 %, measured 19 % slower; Cursor with Claude 3.5/3.7 Sonnet) and its update metr.org/blog/2026-02-24-uplift-update/ (developers declined to
  work without AI; no reliable new number).
* Kosmyna et al., "Your Brain on ChatGPT: Accumulation of Cognitive Debt when Using an AI Assistant for Essay Writing
  Task", MIT Media Lab, June 2025 (54 participants; preprint).
