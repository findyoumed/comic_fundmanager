"""Build a printable episode HTML; optionally export it with Edge/Chrome.

python scripts/make_print_html.py 05-01 --pdf
python scripts/make_print_html.py 05-01 --open
Uses only the Python standard library. Never changes original comic assets.
"""
from pathlib import Path
from html import escape
import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
import webbrowser

ROOT = Path(__file__).resolve().parents[1]


def browser_path():
    for base, suffix in [
        (os.environ.get("PROGRAMFILES(X86)", ""), "Microsoft/Edge/Application/msedge.exe"),
        (os.environ.get("PROGRAMFILES", ""), "Microsoft/Edge/Application/msedge.exe"),
        (os.environ.get("PROGRAMFILES", ""), "Google/Chrome/Application/chrome.exe"),
        (os.environ.get("LOCALAPPDATA", ""), "Google/Chrome/Application/chrome.exe"),
    ]:
        candidate = Path(base) / suffix
        if base and candidate.is_file():
            return str(candidate)
    for name in ("msedge", "google-chrome", "chromium"):
        if found := shutil.which(name):
            return found
    raise ValueError("Edge / Chrome was not found. Use --open and print to PDF manually.")


def main():
    parser = argparse.ArgumentParser(description="Comic episode -> A4 printable HTML / PDF")
    parser.add_argument("episode", nargs="?", default="05-01", help="Episode ID, e.g. 05-01")
    parser.add_argument("--pdf", action="store_true", help="Also export PDF using Edge / Chrome")
    parser.add_argument("--open", action="store_true", help="Open the printable HTML")
    parser.add_argument("--output", type=Path, help="PDF output path")
    args = parser.parse_args()
    if not re.fullmatch(r"\d{2}-\d{2}", args.episode):
        parser.error("Episode must be NN-TT, e.g. 05-01")
    episode = ROOT / "chapters" / args.episode
    meta = json.loads((episode / "chapter.json").read_text(encoding="utf-8-sig"))
    assets = meta.get("scrollAssets", [])
    if meta.get("status") != "complete" or not assets:
        raise ValueError("This episode is not complete; no printable export was created.")
    images = []
    for name in assets:
        path = (episode / name).resolve()
        if not path.is_relative_to(episode.resolve()) or not path.is_file():
            raise ValueError(f"Invalid or missing image: {name}")
        images.append(path)
    explanation_path = (episode / meta.get("explanation", "explanation.md")).resolve()
    if not explanation_path.is_relative_to(episode.resolve()):
        raise ValueError("Invalid explanation path")
    explanation = explanation_path.read_text(encoding="utf-8-sig")
    # Render the existing text safely, preserving its content and paragraph order.
    paragraphs = []
    for block in re.split(r"\n\s*\n", explanation.strip()):
        if block.strip() in ("# 개념 해설", "## 개념 해설"):
            continue
        paragraphs.append("<p>" + escape(block).replace("\n", "<br>") + "</p>")
    title = escape(meta["title"])
    panels = "\n".join(
        f'<section class="panel"><img src="{escape(p.as_uri(), quote=True)}" alt="{args.episode} cut {i}"></section>'
        for i, p in enumerate(images, 1)
    )
    html = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><title>{title} - 인쇄본</title>
<style>
@page {{ size: A4 portrait; margin: 10mm; }}
* {{ box-sizing: border-box; }}
html,body {{ margin:0; padding:0; color:#24322c; font-family:"Malgun Gothic",sans-serif; }}
body {{ font-size:11pt; line-height:1.7; }}
.intro {{ padding:12mm; break-after:page; }}
h1 {{ font-size:26pt; line-height:1.4; }}
.meta {{ color:#52645a; }}
.panel {{ width:190mm; height:276mm; display:flex; align-items:center; justify-content:center; break-after:page; break-inside:avoid; }}
.panel img {{ display:block; max-width:190mm; max-height:275mm; width:auto; height:auto; object-fit:contain; }}
.explanation {{ padding:5mm; }}
.explanation p {{ overflow-wrap:anywhere; orphans:3; widows:3; }}
@media screen {{ body {{ max-width:210mm; margin:auto; background:#eee; }} section {{ background:white; margin:10px 0; }} }}
</style></head><body>
<section class="intro"><p class="meta">학습만화 · {args.episode}</p><h1>{title}</h1>
<p>{escape(meta.get('episodeGoal', ''))}</p><p class="meta">만화 {len(images)}컷 · 개념 해설</p></section>
{panels}
<section class="explanation"><h2>개념 해설</h2>{''.join(paragraphs)}</section>
</body></html>'''
    work = Path(tempfile.mkdtemp(prefix=f"comic-print-{args.episode}-"))
    html_path = work / "print.html"
    html_path.write_text(html, encoding="utf-8")
    print(f"HTML: {html_path}", flush=True)
    if args.open:
        webbrowser.open(html_path.as_uri())
    if args.pdf:
        target = (args.output or ROOT / "output" / "pdf" / f"{args.episode}_print.pdf").resolve()
        if target.exists():
            raise ValueError(f"Output already exists. Choose another --output path: {target}")
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary_pdf = work / "print.pdf"
        result = subprocess.run([
            browser_path(), "--headless", "--disable-gpu", "--no-pdf-header-footer",
            f"--user-data-dir={work / 'browser-profile'}",
            f"--print-to-pdf={temporary_pdf}", html_path.as_uri(),
        ], capture_output=True, timeout=180)
        if not temporary_pdf.is_file() or temporary_pdf.stat().st_size < 100:
            raise RuntimeError("PDF export failed: " + result.stderr.decode(errors="replace")[-1500:])
        # Exclusive creation protects existing files, including the user's original PDF.
        with temporary_pdf.open("rb") as src, target.open("xb") as dst:
            shutil.copyfileobj(src, dst)
        print(f"PDF: {target}", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f"ERROR: {exc}")
        raise SystemExit(1)
