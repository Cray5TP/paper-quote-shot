"""Regenerate assets/before-after.png by running the tool on its own synthetic input.

    python analysis/before_after.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

BG, PANEL, FG, DIM = (22, 24, 29), (13, 17, 23), (201, 209, 217), (125, 133, 144)
RED, GREEN, AMBER = (255, 123, 114), (126, 231, 135), (240, 190, 90)
W, M, PW = 1600, 20, 770  # image width, margin, panel width


def font(size, mono=True, extra=None):
    names = extra or (["consola.ttf", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf", "Menlo.ttc"] if mono
             else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf", "Helvetica.ttc"])
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            pass
    return ImageFont.load_default()


def _fit(t, f, w):
    """Hard-wrap one line to pixel width w; continuation lines are indented."""
    out = []
    while f.getlength(t) > w and len(t) > 4:
        k = len(t)
        while k > 1 and f.getlength(t[:k]) > w:
            k -= 1
        cut = t.rfind(" ", 0, k)
        k = cut if cut > k // 2 else k
        out.append(t[:k])
        t = "  " + t[k:].lstrip()
    return out + [t]


def term(lines, size=14, title="terminal", width=PW, min_h=0):
    """Render text lines (str or (str, color)) as a terminal-style panel image."""
    f, lh = font(size), int(size * 1.45)
    kf = font(size, False, ["malgun.ttf", "NanumGothic.ttf", "NotoSansCJK-Regular.ttc"])  # Hangul fallback
    rows = []
    for ln in lines:
        t, c = (ln, FG) if isinstance(ln, str) else ln
        ff = kf if any(ord(ch) > 127 for ch in t) else f
        rows += [(x, c, ff) for x in _fit(t, ff, width - 24)]
    h = max(34 + len(rows) * lh + 18, min_h)
    im = Image.new("RGB", (width, h), PANEL)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, width, 26], fill=(33, 38, 45))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([10 + i * 18, 8, 20 + i * 18, 18], fill=c)
    d.text((80, 5), title, font=font(13, False), fill=DIM)
    y = 34
    for t, c, ff in rows:
        d.text((12, y), t, font=ff, fill=c)
        y += lh
    return im


def _wrap(text, f, w):
    out, cur = [], ""
    for word in text.split():
        if f.getlength((cur + " " + word).strip()) > w:
            out.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    return out + [cur]


def compose(before, after, cap_b, cap_a, out):
    """Two labelled panels on a dark background, one caption under each, 1600 px wide."""
    panels = []
    for im in (before, after):
        if im.width != PW:
            im = im.resize((PW, round(im.height * PW / im.width)), Image.LANCZOS)
        panels.append(im)
    ph = max(p.height for p in panels)
    cf, lf = font(17, False), font(26, False)
    caps = [_wrap(c, cf, PW) for c in (cap_b, cap_a)]
    H = M + 44 + ph + 14 + 24 * max(len(c) for c in caps) + M
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for i, (p, label, col, cap) in enumerate(zip(panels, ("Before", "After"), (RED, GREEN), caps)):
        x = M + i * (PW + M)
        d.text((x, M), label, font=lf, fill=col)
        img.paste(p, (x, M + 44))
        for j, ln in enumerate(cap):
            d.text((x, M + 44 + ph + 14 + j * 24), ln, font=cf, fill=(170, 177, 187))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out)
    print("wrote", out, img.size)


import os, pathlib, subprocess, sys, tempfile

import fitz  # PyMuPDF, only used to draw the "before" page
from PIL import Image, ImageChops


def trim(im, pad=24):
    """Cut the white margin around the page."""
    x0, y0, x1, y1 = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    return im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "tests"))
from paper_quote_shot import epmc  # noqa: E402
from pdfgen import to_pdf  # noqa: E402  (needs Playwright's Chromium, like the tests)

FIX = ROOT / "tests" / "fixtures"  # bundled CC BY paper, Europe PMC 36341456
rec = epmc.fetch_record("36341456", FIX)
paras = [t for _, t in (epmc.abstract_paras(rec) + epmc.fulltext_paras(rec, FIX))[:14]]
tmp = pathlib.Path(tempfile.mkdtemp())
pdf = tmp / "paper.pdf"
to_pdf(paras, pdf)  # a PDF with end-of-line hyphens and fi/fl ligatures, like a journal PDF
quote = paras[3][:160]

page = fitz.open(pdf)[0].get_pixmap(dpi=110)
before = trim(Image.frombytes("RGB", (page.width, page.height), page.samples))

env = {**os.environ, "PYTHONUTF8": "1", "PYTHONPATH": str(ROOT / "src")}
r = subprocess.run([sys.executable, "-m", "paper_quote_shot", "pdf", str(pdf), quote, "-o", str(tmp / "out")], capture_output=True, text=True, encoding="utf-8", env=env, cwd=ROOT)
said = [l for l in r.stdout.strip().splitlines() if l.startswith("found")]
png = next(p for p in sorted((tmp / "out").glob("*.png")) if "zoom" not in p.name)
after = trim(Image.open(png).convert("RGB"))
head = term([("$ paper-quote-shot pdf paper.pdf \"It is now well-accepted that 1,25(OH)2D3, ...\"", DIM)] + [(s, GREEN) for s in said], 13, "paper-quote-shot")
after = after.resize((PW, round(after.height * PW / after.width)))
stacked = Image.new("RGB", (PW, head.height + 8 + after.height), BG)
stacked.paste(head, (0, 0)); stacked.paste(after, (0, head.height + 8))
compose(before, stacked,
        "Page 1 of a PDF built from a CC BY paper (end-of-line hyphens, fi/fl ligatures). The quote runs over three lines; you scroll and squint.",
        "Real output of paper-quote-shot pdf: the quote found across line breaks in a PDF with hyphens and ligatures, re-typeset with a red underline (a zoomed copy is saved too).",
        str(ROOT / "assets" / "before-after.png"))
