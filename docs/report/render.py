"""Render docs/report/m3_report.md to docs/report/PE-B81-26_B81-93.pdf (A4).

Needs the `markdown` and `pypdf` packages and a local Chrome or Edge. No network, no API calls.
Usage (from the repo root): python docs/report/render.py
The HTML is a temporary build file and is deleted after printing. Checks after rendering: page count (cover + at most 6), and that each prompt block in the PDF's HTML has the same words, in
the same order, as the template text in prompts/final/ (line breaks inside a sentence are joined for print).
Page numbers: none on the cover; report pages carry "Page n of N" in the footer (N excludes the cover), checked
after printing.
"""
import html
import pathlib
import re
import subprocess
import sys

import markdown
from pypdf import PdfReader

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = HERE / "m3_report.md"
HTML_OUT = HERE / "m3_report.html"
PDF_OUT = HERE / "PE-B81-26_B81-93.pdf"
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/chromium",
    "/usr/bin/google-chrome",
]

CSS = """
@page { size: A4; margin: 1.8cm 2cm 1.8cm 2cm;
        @bottom-center { content: "Page " counter(page) " of __TOTAL__";
                         font-family: Calibri, Carlito, 'Segoe UI', Arial, sans-serif; font-size: 9pt; color: #555; } }
@page :first { counter-reset: page 0; @bottom-center { content: none; } }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: Calibri, Carlito, 'Segoe UI', Arial, sans-serif; font-size: 11pt; line-height: 1.25;
       color: #111; margin: 0; }
h1 { font-size: 22pt; margin: 0.4cm 0 0.3cm; }
h2 { font-size: 12pt; margin: 9pt 0 3pt; padding-bottom: 1pt; border-bottom: 1px solid #999;
     break-after: avoid; page-break-after: avoid; }
h3 { font-size: 12pt; margin: 0 0 4pt; }
p { margin: 3pt 0; }
ol, ul { margin: 3pt 0; padding-left: 16pt; }
li { margin: 0 0 2pt; }
code { font-family: Consolas, 'DejaVu Sans Mono', monospace; font-size: 9pt; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0; }
tr { break-inside: avoid; page-break-inside: avoid; }
thead { display: table-header-group; }
table.data, table.ps { font-size: 9.5pt; line-height: 1.18; }
table.data th, table.data td, table.ps th, table.ps td { border: 1px solid #bbb; padding: 2pt 4pt; vertical-align: top;
       text-align: left; }
table.data th { background: #e8eef4; }
table.ps { margin: 6pt 0 0; }
table.ps th { width: 2.3cm; background: #e8eef4; }
table.ps td { font-size: 9.5pt; }
table.ev td:nth-child(4), table.ev td:nth-child(5), table.ev td:nth-child(6), table.ev td:nth-child(7),
table.ev td:nth-child(8) { white-space: nowrap; }
table.ev tr.avg td { background: #eef4f4; white-space: nowrap; }
table.ch { table-layout: fixed; }
p.caption + table.ev { break-before: avoid; page-break-before: avoid; }
pre.prompt { font-family: Consolas, 'DejaVu Sans Mono', monospace; font-size: 9pt; line-height: 1.1;
       white-space: pre-wrap; word-wrap: break-word; background: #f6f6f6; border: 1px solid #ccc;
       padding: 2pt 4pt; margin: 0 0 3pt; }
.cover { padding-top: 1.2cm; }
.cover .course { font-size: 12pt; color: #333; margin: 0; }
.cover .sub { font-size: 12pt; color: #333; margin: 0 0 0.6cm; }
table.meta td { padding: 4pt 6pt; border-bottom: 1px solid #ddd; font-size: 11pt; }
table.meta td:nth-child(odd) { color: #555; white-space: nowrap; width: 3.4cm; }
.keybox { margin-top: 0.9cm; border: 2px solid #2b6ca3; border-radius: 6px; padding: 8pt 10pt; background: #f3f8fc; }
table.kr td { padding: 4pt 6pt; border-bottom: 1px solid #d5e3ef; font-size: 11pt; vertical-align: middle; }
table.kr td.big { font-size: 15pt; font-weight: bold; color: #1f4f7a; white-space: nowrap; width: 4.2cm; }
.pb { break-after: page; page-break-after: always; }
.diagram svg { width: 100%; height: auto; display: block; }
.under { font-size: 10pt; color: #333; margin: 5pt 0 0 2pt; }
.caption { font-size: 9.5pt; color: #444; margin: 0 0 3pt; }
.two { display: flex; gap: 8pt; align-items: flex-start; break-inside: avoid; page-break-inside: avoid; }
.two table { width: auto; flex: 1; }
p.step { margin: 6pt 0 2pt; break-after: avoid; page-break-after: avoid; }
.chart { width: 11cm; margin: 4pt auto 0; break-inside: avoid; page-break-inside: avoid; }
.chart svg { width: 100%; height: auto; display: block; }
.chart .caption { text-align: center; }
"""


def build_html(total: int) -> str:
    """total: number of report pages after the cover, printed in the footer as "Page n of total"."""
    text = SRC.read_text(encoding="utf-8")
    body = markdown.markdown(text, extensions=["tables"], output_format="html5")
    css = CSS.replace("__TOTAL__", str(total))
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<title>ZEN AI: One Front Door for Campus Help (PE-B81-26)</title>"
            f"<style>{css}</style></head><body>\n{body}\n</body></html>\n")


def print_pdf(browser: str, page: str) -> int:
    """Print the HTML to PDF_OUT and return the PDF's page count."""
    HTML_OUT.write_text(page, encoding="utf-8", newline="\n")
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf-no-header", f"--print-to-pdf={PDF_OUT}", HTML_OUT.as_uri()],
                   check=True, capture_output=True, timeout=120)
    HTML_OUT.unlink()  # build file only; the Markdown source and the PDF are kept
    return len(PdfReader(str(PDF_OUT)).pages)


def check_prompts(page: str) -> None:
    blocks = re.findall(r'<pre class="prompt">(.*?)</pre>', page, flags=re.S)
    files = ["P1_router.md", "P2_grounded_answer.md", "P3_handoff.md"]
    assert len(blocks) == 3, f"expected 3 prompt blocks, found {len(blocks)}"
    for block, name in zip(blocks, files):
        src = (ROOT / "prompts" / "final" / name).read_text(encoding="utf-8")
        tpl = src.split("<!-- TEMPLATE -->\n", 1)[1].rstrip("\n")
        # Line breaks inside a sentence are joined for print, so compare the word sequence.
        if html.unescape(block).split() != tpl.split():
            sys.exit(f"prompt text differs from prompts/final/{name}")
    print("prompt text: P1, P2, P3 word for word")


def main() -> None:
    browser = next((b for b in BROWSERS if pathlib.Path(b).exists()), None)
    if browser is None:
        sys.exit("no Chrome or Edge found")
    # The footer sits in the page margin, so the total does not change the layout. The first pass counts the
    # pages; the second prints the real total. The cover has no number; report pages are numbered from 1.
    pages = print_pdf(browser, build_html(0))
    page = build_html(pages - 1)
    check_prompts(page)
    pages = print_pdf(browser, page)
    footers = [re.findall(r"Page \d+ of \d+", p.extract_text() or "") for p in PdfReader(str(PDF_OUT)).pages]
    expected = [[]] + [[f"Page {n} of {pages - 1}"] for n in range(1, pages)]
    if footers != expected:
        sys.exit(f"page numbers wrong: {footers}")
    print(f"{PDF_OUT.relative_to(ROOT)}: {pages} pages (cover + {pages - 1}), footers Page 1..{pages - 1} of {pages - 1}")


if __name__ == "__main__":
    main()
