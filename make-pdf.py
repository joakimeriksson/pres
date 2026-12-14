#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["websockets>=12"]
# ///
"""Print a reveal.js deck in this folder to PDF: one page per slide, every fragment shown.

    ./make-pdf.py agents-in-the-factory/sv.html          -> ~/Downloads/agents-in-the-factory-sv.pdf
    ./make-pdf.py edge-ai-in-the-loop                    -> ~/Downloads/edge-ai-in-the-loop.pdf
    ./make-pdf.py agents-in-the-factory/sv.html out.pdf  -> out.pdf
    ./make-pdf.py 100x --link                            -> every page links to its slide in the live deck
                                                            (GitHub Pages of this repo; --link URL for another site)

Serves this folder on a free local port, opens <deck>?print-pdf in headless Chrome and drives it over the DevTools
protocol: it waits until reveal.js has laid out its print pages (in real time, so decks with live demos work too),
then prints. Chrome's own --print-to-pdf cannot be told to wait for that, and prints too early now and then.
"""
import asyncio, base64, functools, http.server, json, os, socket, subprocess, sys, tempfile, threading, time, urllib.request
from pathlib import Path

import websockets

ROOT = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# Runs before any deck script: whatever the deck's own config says, print one page per slide with every fragment
# shown (reveal's default makes a page per fragment step). reveal.js assigns window.Reveal; catch that assignment.
FORCE_ONE_PAGE_PER_SLIDE = """
Object.defineProperty(window, 'Reveal', { configurable: true, get() { return undefined; }, set(r) {
  const init = r.initialize.bind(r);
  r.initialize = (opts = {}) => { tagSlideHashes(); return init({ ...opts, pdfSeparateFragments: false }); };
  Object.defineProperty(window, 'Reveal', { value: r, writable: true, configurable: true });
}});
// Note each slide's URL hash (#/h or #/h/v) while the slides are still in their stacks: the print layout moves
// them into flat .pdf-page wrappers. Hidden slides are removed by reveal, so they take no index.
function tagSlideHashes() {
  const visible = s => s.dataset.visibility !== 'hidden';
  [...document.querySelectorAll('.reveal .slides > section')].filter(visible).forEach((sec, h) => {
    const inner = [...sec.querySelectorAll(':scope > section')].filter(visible);
    if (inner.length) inner.forEach((v, i) => v.dataset.pdfHash = h + '/' + i);
    else sec.dataset.pdfHash = String(h);
  });
}
"""

# Runs once the print layout exists, for decks in this repo's style. reveal's print CSS zeroes every slide's padding
# (titles end up in the corner, under the part chip): re-declare each deck's own section padding for print. Count-up
# numbers only animate on the slide being shown, so put their final values in. Gradient text clipped to the glyphs
# prints with stray box edges: print it in the gradient's first colour. Animated dots freeze wherever they happen to
# be, and demo buttons mean nothing on paper: hide both.
POLISH_FOR_PRINT = r"""
(() => {
  const css = [];
  for (const sheet of document.styleSheets) {
    let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
    for (const r of rules) {
      if (!(r instanceof CSSStyleRule) || !r.style.padding || /reveal-print/.test(r.selectorText)) continue;
      // the deck's own slide rules (".reveal .slides section", "... section.divider"), not reveal's transition themes
      // (".reveal.cube ..."); never a vertical stack's wrapper, which is in the page flow: padding there shifts
      // every later page
      const sels = r.selectorText.split(',').map(s => s.trim())
        .filter(s => /^\.reveal\s.*\bsection\b[^\s]*$/.test(s) && !/stack|::/.test(s));
      if (sels.length) css.push(sels.map(s => 'html.reveal-print ' + s + ':not(.stack)').join(',') + '{padding:' + r.style.padding + '!important}');
    }
  }
  css.push('html.reveal-print .reveal svg circle:has(> animateMotion){display:none}',
           'html.reveal-print .reveal .demo-nav{display:none}');
  const style = document.createElement('style');
  style.textContent = css.join('\n');
  document.head.appendChild(style);
  document.querySelectorAll('.count[data-to]').forEach(el => {
    const n = +el.dataset.to;
    el.textContent = n >= 1000 ? n.toLocaleString('en').replace(/,/g, ' ') : String(n);
  });
  for (const el of document.querySelectorAll('.reveal *')) {
    const cs = getComputedStyle(el);
    if (cs.webkitBackgroundClip !== 'text' && cs.backgroundClip !== 'text') continue;
    const first = cs.backgroundImage.match(/rgba?\([^)]*\)/);
    el.style.setProperty('background', 'none', 'important');
    el.style.setProperty('-webkit-background-clip', 'border-box', 'important');
    el.style.setProperty('background-clip', 'border-box', 'important');
    el.style.setProperty('color', first ? first[0] : cs.color, 'important');
  }
  return css.length;
})()
"""

# --link: a small link at the bottom left of every page to the same slide in the live deck
ADD_LIVE_LINKS = r"""
((url) => {
  const style = document.createElement('style');
  style.textContent = 'html.reveal-print .pdf-page a.pdf-live-link{position:absolute;left:64px;bottom:12px;z-index:50;' +
    'font:15px/1 "Helvetica Neue",Helvetica,Arial,sans-serif;color:#8a8a8a;text-decoration:none}';
  document.head.appendChild(style);
  let n = 0;
  document.querySelectorAll('.pdf-page').forEach(page => {
    const s = page.querySelector('section[data-pdf-hash]');
    const href = url + (s ? '#/' + s.dataset.pdfHash : '');
    const a = document.createElement('a');
    a.className = 'pdf-live-link'; a.href = href; a.textContent = 'Live: ' + href.replace(/^https?:\/\//, '') + ' ↗';
    page.appendChild(a); n++;
  });
  return n;
})(__URL__)
"""


def pages_url():
    """https://<user>.github.io/<repo>/ for this repo's GitHub remote"""
    import re
    remote = subprocess.run(["git", "-C", str(ROOT), "remote", "get-url", "origin"],
                            capture_output=True, text=True).stdout.strip()
    m = re.search(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?$", remote)
    if not m:
        sys.exit(f"--link: no GitHub remote ({remote or 'none'}); give the site's URL: --link https://...")
    user, repo = m.groups()
    return f"https://{repo}/" if repo.lower() == f"{user.lower()}.github.io" else f"https://{user}.github.io/{repo}/"


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class QuietServer(http.server.ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        pass   # Chrome drops connections mid-transfer (iframes, WASM); not worth a traceback


def serve(port):
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    httpd = QuietServer(("127.0.0.1", port), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


async def print_pdf(url, out, live_url=None):
    profile = tempfile.mkdtemp(prefix="deckpdf-")
    chrome = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars",
                               "--remote-debugging-port=0", f"--user-data-dir={profile}", "about:blank"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        port_file = Path(profile, "DevToolsActivePort")
        for _ in range(100):
            if port_file.exists() and port_file.read_text().strip():
                break
            time.sleep(0.1)
        devtools = int(port_file.read_text().split()[0])
        targets = json.load(urllib.request.urlopen(f"http://127.0.0.1:{devtools}/json/list"))
        ws_url = next(t["webSocketDebuggerUrl"] for t in targets if t["type"] == "page")

        async with websockets.connect(ws_url, max_size=None) as ws:
            ids = iter(range(1, 1 << 30))

            async def call(method, **params):
                i = next(ids)
                await ws.send(json.dumps({"id": i, "method": method, "params": params}))
                while True:
                    msg = json.loads(await ws.recv())
                    if msg.get("id") == i:
                        if "error" in msg:
                            raise RuntimeError(f"{method}: {msg['error']}")
                        return msg["result"]

            async def js(expr):
                r = await call("Runtime.evaluate", expression=expr, awaitPromise=True, returnByValue=True)
                return r["result"].get("value")

            await call("Page.enable")
            await call("Page.addScriptToEvaluateOnNewDocument", source=FORCE_ONE_PAGE_PER_SLIDE)
            await call("Page.navigate", url=url)

            # reveal's print layout is done when the .pdf-page wrappers exist and their count stops changing
            pages, stable, deadline = 0, 0, time.time() + 60
            while time.time() < deadline:
                await asyncio.sleep(0.5)
                n = await js("window.Reveal && Reveal.isReady && Reveal.isReady() ? "
                             "document.querySelectorAll('.pdf-page').length : 0") or 0
                stable = stable + 1 if n and n == pages else 0
                pages = n
                if stable >= 3:
                    break
            if not pages:
                raise RuntimeError("reveal.js never built its print layout (is it a reveal deck?)")
            await js(POLISH_FOR_PRINT)
            if live_url:
                await js(ADD_LIVE_LINKS.replace("__URL__", json.dumps(live_url)))
            await js("document.fonts.ready.then(() => true)")
            await asyncio.sleep(2)   # images, iframes, charts

            pdf = await call("Page.printToPDF", printBackground=True, preferCSSPageSize=True)
            Path(out).parent.mkdir(parents=True, exist_ok=True)
            Path(out).write_bytes(base64.b64decode(pdf["data"]))
            return pages
    finally:
        chrome.terminate()
        chrome.wait(timeout=10)


def main():
    args, link = [], None
    argv = sys.argv[1:]
    while argv:
        a = argv.pop(0)
        if a == "--link":
            link = argv.pop(0) if argv and argv[0].startswith("http") else "auto"
        elif a.startswith("--link="):
            link = a.split("=", 1)[1]
        else:
            args.append(a)
    if len(args) not in (1, 2):
        sys.exit(__doc__.strip().split("\n\n")[1])
    deck = Path(args[0].rstrip("/"))
    if (ROOT / deck).is_dir():
        deck = deck / "index.html"
    if not (ROOT / deck).is_file():
        sys.exit(f"no such deck: {deck}")
    name = str(deck.parent) if deck.name == "index.html" else f"{deck.parent}-{deck.stem}"
    out = Path(args[1]) if len(args) == 2 else Path.home() / "Downloads" / f"{name}.pdf"
    if not Path(CHROME).exists():
        sys.exit(f"Google Chrome not found at {CHROME}")

    live_url = None
    if link:
        base = pages_url() if link == "auto" else link.rstrip("/") + "/"
        live_url = base + deck.parent.as_posix() + "/" + ("" if deck.name == "index.html" else deck.name)

    port = free_port()
    httpd = serve(port)
    try:
        pages = asyncio.run(print_pdf(f"http://127.0.0.1:{port}/{deck.as_posix()}?print-pdf", out, live_url))
    finally:
        httpd.shutdown()
    print(f"{out} ({pages} pages{', linked to ' + live_url if live_url else ''})")


if __name__ == "__main__":
    main()
