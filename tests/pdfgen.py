"""Make a test PDF with Chromium (no copyrighted PDF is committed). Soft hyphens are inserted into long words
so that lines really break with a printed end-of-line hyphen, and 'fi'/'fl' become ligature glyphs."""
import html
import re
from pathlib import Path


def to_pdf(paras: list[str], path: Path, ligatures: bool = True) -> None:
    from playwright.sync_api import sync_playwright

    def prep(t):
        t = html.escape(t)
        t = re.sub(r"[A-Za-z]{9,}", lambda m: m.group(0)[:4] + "&shy;" + m.group(0)[4:], t)   # break point after 4 letters
        return t.replace("fi", "ﬁ").replace("fl", "ﬂ") if ligatures else t
    body = "".join(f"<p>{prep(p)}</p>" for p in paras)
    css = "body{font:12pt/1.4 'Times New Roman',serif;text-align:justify;hyphens:manual}@page{size:A5;margin:14mm}"
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page()
        page.set_content(f"<html lang='en'><meta charset='utf-8'><style>{css}</style><body>{body}</body></html>")
        page.pdf(path=str(path))
        b.close()
