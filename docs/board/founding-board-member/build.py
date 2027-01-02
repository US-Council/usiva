#!/usr/bin/env python3
"""Build the branded PDF of the founding board member description.

The words come from founding-board-member.md and from nowhere else: this script
adds no text. The wordmark is drawn as a picture with alternative text, so the
text layer of the PDF holds the description only. After the render the script
extracts the text from the PDF and compares it with the Markdown word by word.

Usage: python3 build.py [--out DIR]     (needs headless Chrome and pdftotext)
Exit 0 built and verified, 1 the PDF text differs from the source, 2 a tool failed.

Colours and type are the ones US-Council/usiva shows (src/styles/tokens.css).
US Council has no mark of its own in the group's repositories, so the mark here
is its name set in the display face: no seal, no emblem.
"""
from __future__ import annotations

import argparse
import base64
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "founding-board-member.md"
PDF_NAME = "us-council-founding-board-member.pdf"

# US-Council/usiva src/styles/tokens.css
NAVY = "#162e51"      # --color-navy-deep
NAVY_SOFT = "#1a4480"  # --color-navy-soft
RED = "#b50909"       # --color-accent
GOLD = "#ffbe2e"      # --color-highlight
INK = "#1b1b1b"       # --color-ink
MIST = "#e7edf3"      # --color-mist
DISPLAY = "'Arial Narrow', 'Nimbus Sans Narrow', 'Roboto Condensed', 'Helvetica Neue', Arial, sans-serif"
BODY = "Inter, 'Helvetica Neue', Arial, 'Liberation Sans', sans-serif"


def fail(code: int, message: str) -> "NoReturn":  # type: ignore[name-defined]
    print(f"build.py: {message}", file=sys.stderr)
    sys.exit(code)


def chrome_bin() -> str:
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    fail(2, "no headless Chrome on PATH (google-chrome or chromium)")


def chrome(args: list[str], work: Path) -> None:
    cmd = [chrome_bin(), "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
           f"--user-data-dir={work / 'profile'}", *args]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        fail(2, f"Chrome did not run: {exc}")
    if proc.returncode != 0:
        fail(2, f"Chrome exited {proc.returncode}: {proc.stderr.strip()[-400:]}")


def parse(text: str) -> dict:
    """Read the description into title, tagline and sections. Every line must be used."""
    doc: dict = {"title": None, "tagline": None, "sections": []}
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("- "):
            if not doc["sections"]:
                fail(2, f"list item before any heading: {line!r}")
            doc["sections"][-1]["items"].append(line[2:])
            continue
        m = re.fullmatch(r"\*\*(.+?)\*\*(?:\s+(.+))?", line)
        if m and doc["title"] is None:
            doc["title"] = m.group(1)
        elif m:
            doc["sections"].append({"head": m.group(1), "para": m.group(2), "items": []})
        elif re.fullmatch(r"\*[^*].*\*", line) and doc["tagline"] is None:
            doc["tagline"] = line[1:-1]
        else:
            fail(2, f"line not understood: {line!r}")
    if not doc["title"] or not doc["tagline"] or len(doc["sections"]) != 5:
        fail(2, "the description must have a title, a tagline and five sections")
    return doc


def wordmark_png(work: Path) -> str:
    """The name as a picture (white, transparent ground), returned as a data URI."""
    page = work / "wordmark.html"
    page.write_text(
        "<!doctype html><meta charset=utf-8><style>html,body{margin:0;background:transparent}"
        f"div{{font:700 120px/150px {DISPLAY};color:#fff;letter-spacing:.14em;text-transform:uppercase;"
        "white-space:nowrap;width:900px;height:150px;padding-left:6px}"
        f"b{{color:{GOLD};font-weight:700}}</style><div>US <b>Council</b></div>",
        encoding="utf-8")
    out = work / "wordmark.png"
    chrome(["--window-size=900,150", "--default-background-color=00000000",
            f"--screenshot={out}", page.as_uri()], work)
    return "data:image/png;base64," + base64.b64encode(out.read_bytes()).decode("ascii")


def esc(text: str) -> str:
    """Escape for HTML and keep a hyphenated word on one line."""
    return re.sub(r"\w+(?:-\w+)+", lambda m: f'<span class="nb">{m.group(0)}</span>', html.escape(text))


def section_html(sec: dict, cls: str = "") -> str:
    e = esc
    out = [f'<section class="sec {cls}">']
    if sec["para"]:
        out.append(f'<h2>{e(sec["head"])}</h2><p>{e(sec["para"])}</p>')
    else:
        out.append(f'<h2>{e(sec["head"])}</h2>')
    if sec["items"]:
        out.append("<ul>" + "".join(f"<li>{e(i)}</li>" for i in sec["items"]) + "</ul>")
    out.append("</section>")
    return "".join(out)


def page_html(doc: dict, mark: str) -> str:
    e = html.escape
    role, do, who, send, why = doc["sections"]
    head, _, tail = doc["title"].partition(": ")
    band = f'<header class="band"><img src="{mark}" alt="US Council"></header>'
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{e(doc["title"])}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
@page {{ size: 6in 9in; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; background: #fff; color: {INK}; font-family: {BODY};
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.page {{ width: 6in; height: 9in; position: relative; overflow: hidden; break-after: page;
  display: flex; flex-direction: column; }}
.page:last-child {{ break-after: auto; }}
h1, h2 {{ font-family: {DISPLAY}; margin: 0; }}

.cover, .close {{ background: {NAVY}; color: #fff; }}
.cover .stripe, .close .stripe {{ position: absolute; left: 0; right: 0; bottom: 0; height: .5in;
  background: {RED}; border-top: .06in solid {GOLD}; }}
.cover .mark {{ margin: .6in .55in 0; }}
.cover .mark img {{ display: block; width: 2.5in; height: auto; }}
.cover .rule {{ margin: .28in .55in 0; width: .9in; height: .07in; background: {GOLD}; }}
.cover .words {{ margin: auto .55in 1.25in; }}
.cover h1 {{ font-size: 62pt; line-height: 1.02; font-weight: 700; letter-spacing: -.005em; }}
.cover h1 .lead {{ display: block; font-size: 30pt; letter-spacing: .06em;
  color: {GOLD}; margin-bottom: .16in; }}
.cover .tag {{ margin: .4in 0 0; font-size: 18.5pt; line-height: 1.4; font-style: italic; color: #fff; }}
.cover::before {{ content: ""; position: absolute; right: -.1in; top: 0; width: 2.3in; height: 3.1in;
  background: repeating-linear-gradient(90deg, {NAVY_SOFT} 0 .05in, transparent .05in .42in); opacity: .55; }}

.band {{ background: {NAVY}; height: .72in; display: flex; align-items: center; padding: 0 .55in;
  border-bottom: .06in solid {RED}; flex: none; }}
.band img {{ display: block; width: 1.45in; height: auto; }}
.body {{ padding: .45in .55in .45in; flex: 1; display: flex; flex-direction: column; gap: .4in;
  justify-content: center; }}
.edge {{ position: absolute; left: 0; bottom: 0; right: 0; height: .14in; background: {NAVY};
  border-top: .05in solid {GOLD}; }}
.nb {{ white-space: nowrap; }}
.sec h2 {{ font-size: 29pt; line-height: 1.1; color: {NAVY}; font-weight: 700;
  padding-bottom: .11in; margin-bottom: .17in; border-bottom: .045in solid {GOLD}; }}
.sec p {{ margin: 0; font-size: 16pt; line-height: 1.5; }}
.sec ul {{ margin: 0; padding: 0; list-style: none; }}
.sec li {{ position: relative; padding-left: .34in; font-size: 15.5pt; line-height: 1.4; }}
.sec li + li {{ margin-top: .17in; }}
.sec li::before {{ content: ""; position: absolute; left: 0; top: .09in; width: .13in; height: .13in;
  background: {RED}; }}
.sec.role p {{ font-size: 20pt; line-height: 1.48; }}
.sec.big li {{ font-size: 20pt; line-height: 1.38; padding-left: .42in; }}
.sec.big li + li {{ margin-top: .3in; }}
.sec.big li::before {{ top: .1in; width: .17in; height: .17in; }}
.sec.big h2 {{ font-size: 38pt; margin-bottom: .32in; }}
.sec.role h2 {{ font-size: 38pt; margin-bottom: .26in; }}

.close .body {{ padding: .6in .55in 1.1in; }}
.close .band {{ border-bottom-color: {GOLD}; }}
.close .sec h2 {{ color: {GOLD}; border-bottom-color: {RED}; font-size: 40pt; margin-bottom: .3in; }}
.close .sec p {{ font-size: 25pt; line-height: 1.38; color: #fff; }}

@media screen {{
  html, body {{ background: {MIST}; }}
  .page {{ margin: 0 auto; }}
}}
</style></head>
<body>
<article>
<div class="page cover">
  <div class="mark"><img src="{mark}" alt="US Council"></div>
  <div class="rule"></div>
  <div class="words">
    <h1><span class="lead">{e(head)}:</span> {e(tail)}</h1>
    <p class="tag">{e(doc["tagline"]).replace(". ", ".<br>", 1)}</p>
  </div>
  <div class="stripe"></div>
</div>
<div class="page">{band}<div class="body">{section_html(role, "role")}</div><div class="edge"></div></div>
<div class="page">{band}<div class="body">{section_html(do)}{section_html(who)}</div><div class="edge"></div></div>
<div class="page">{band}<div class="body">{section_html(send, "big")}</div><div class="edge"></div></div>
<div class="page close">{band}<div class="body">{section_html(why)}</div><div class="stripe"></div></div>
</article>
</body></html>
"""


def words(text: str) -> list[str]:
    """The words of a text, without Markdown marks and list dashes."""
    text = re.sub(r"(?m)^\s*-\s+", "", text)
    return text.replace("*", "").split()


def verify(pdf: Path, source: str) -> None:
    try:
        proc = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        fail(2, f"pdftotext did not run: {exc}")
    if proc.returncode != 0:
        fail(2, f"pdftotext exited {proc.returncode}: {proc.stderr.strip()}")
    # A hyphenated word broken at its hyphen by a line wrap is one word.
    got, want = words(re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "-", proc.stdout)), words(source)
    if got != want:
        for n, (a, b) in enumerate(zip(got, want)):
            if a != b:
                fail(1, f"PDF text differs from the source at word {n + 1}: PDF {a!r}, source {b!r}")
        fail(1, f"PDF has {len(got)} words, the source {len(want)}")
    print(f"verified: the PDF holds the {len(want)} words of the source, in order, and nothing more")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=HERE, help="folder for the PDF and the HTML (default: beside the source)")
    args = ap.parse_args()
    try:
        source = SOURCE.read_text(encoding="utf-8")
    except OSError as exc:
        fail(2, f"cannot read {SOURCE.name}: {exc}")
    doc = parse(source)
    args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="board-pdf-", dir="/var/tmp") as tmp:
        work = Path(tmp)
        page = args.out / "founding-board-member.html"
        page.write_text(page_html(doc, wordmark_png(work)), encoding="utf-8")
        pdf = args.out / PDF_NAME
        chrome(["--no-pdf-header-footer", f"--print-to-pdf={pdf}", page.as_uri()], work)
    verify(pdf, source)
    print(pdf)
    return 0


if __name__ == "__main__":
    sys.exit(main())
