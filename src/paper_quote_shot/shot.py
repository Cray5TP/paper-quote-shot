"""Draw the red mark and write <stem>.png + <stem>-zoom.png.
Europe PMC text is re-typeset in headless Chromium (no site is scraped); PDFs are rendered with pdfium."""
import html
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw

from . import match

COLOR, MARKS, PAD_X, PAD_Y, BORDER, RADIUS = "#E5322D", ("underline", "box", "both"), 3, 2, 3, 4
UL_THICK, UL_GAP = 2, 1   # CSS px
SCALE = 2
ZOOM_MARGIN, ZOOM_MARGIN_Y, ZOOM_FACTOR, ZOOM_MAX_W, ZOOM_PAD = 40, 12, 2, 1600, 24
PDF_MAX_BYTES, PDF_MAX_PAGES, PDF_TALL, PDF_BAND = 50 * 1024 * 1024, 300, 3000, 600
QUOTE_MIN, QUOTE_MAX = 10, 600

PAGE_CSS = ("body{margin:0;background:#fff}#paper{box-sizing:border-box;max-width:760px;margin:0 auto;padding:28px 32px 18px;"
            "background:#fff;color:#222;font:17px/1.65 Georgia,'Times New Roman',serif}#paper h1{font-size:23px;line-height:1.35;margin:0 0 10px}"
            "#paper .authors{font-size:15px;color:#333;margin:0 0 4px}#paper .meta{font:14px sans-serif;color:#666;margin:0 0 18px}"
            "#paper h2{font:700 15px sans-serif;color:#444;margin:14px 0 8px;border-bottom:1px solid #ddd;padding-bottom:4px}"
            "#paper p{margin:0 0 12px}#paper .foot{font:12px sans-serif;color:#777;margin-top:18px;border-top:1px solid #eee;padding-top:8px}")

LINES_JS = """() => {   // one rect per line of the hit, relative to #paper (CSS px)
  const b = document.getElementById('paper').getBoundingClientRect();
  return [...document.getElementById('hit').getClientRects()].filter(r => r.width > 0 && r.height > 0)
    .map(r => [r.left - b.left, r.top - b.top, r.right - b.left, r.bottom - b.top]);
}"""


@dataclass
class Capture:
    main: Path
    zoom: Path
    mode: str       # exact | loose | fuzzy
    matched: str    # the text that was actually marked
    info: dict
    where: str      # section heading or "page N"


def check_quote(quote) -> str:
    quote = quote.strip() if isinstance(quote, str) else ""
    if not QUOTE_MIN <= len(quote) <= QUOTE_MAX:
        raise ValueError(f"quote must be {QUOTE_MIN}-{QUOTE_MAX} characters")
    return quote


def check_mark(mark) -> str:
    mark = mark or "underline"
    if mark not in MARKS:
        raise ValueError(f"mark must be one of {', '.join(MARKS)}")
    return mark


def draw_marks(img: Image.Image, lines: list, mark: str) -> tuple:
    """lines = (l, t, r, b) in image pixels, one per text line. Returns the extent of text + marks."""
    d, ext = ImageDraw.Draw(img), list(lines)
    px, py, thick, gap = PAD_X * SCALE, PAD_Y * SCALE, UL_THICK * SCALE, UL_GAP * SCALE
    for l, t, r, b in lines:
        if mark != "underline":
            d.rounded_rectangle((l - px, t - py, r + px, b + py), radius=RADIUS, outline=COLOR, width=BORDER)
            ext.append((l - px, t - py, r + px, b + py))
        if mark != "box":
            d.rounded_rectangle((l, b + gap, r, b + gap + thick), radius=thick / 2, fill=COLOR)
            ext.append((l, b + gap, r, b + gap + thick))
    return min(e[0] for e in ext), min(e[1] for e in ext), max(e[2] for e in ext), max(e[3] for e in ext)


def _zoom(img: Image.Image, ext: tuple) -> Image.Image:
    x0, y0 = max(0, int(ext[0]) - ZOOM_MARGIN), max(0, int(ext[1]) - ZOOM_MARGIN_Y)
    crop = img.crop((x0, y0, min(img.width, int(ext[2]) + ZOOM_MARGIN), min(img.height, int(ext[3]) + ZOOM_MARGIN_Y)))
    f = min(ZOOM_FACTOR, ZOOM_MAX_W / crop.width)
    crop = crop.resize((max(1, round(crop.width * f)), max(1, round(crop.height * f))), Image.LANCZOS)
    out = Image.new("RGB", (crop.width + 2 * ZOOM_PAD, crop.height + 2 * ZOOM_PAD), "white")
    out.paste(crop, (ZOOM_PAD, ZOOM_PAD))
    ImageDraw.Draw(out).rectangle((0, 0, out.width - 1, out.height - 1), outline="#BBBBBB", width=1)
    return out


def _save(img: Image.Image, ext: tuple, out_dir: Path, stem: str) -> tuple[Path, Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    main, zoom = out_dir / f"{stem}.png", out_dir / f"{stem}-zoom.png"
    img.save(main)
    _zoom(img, ext).save(zoom)
    return main, zoom


# --- Europe PMC text ----------------------------------------------------------------

def attribution(info: dict) -> str:
    who = ", ".join(info["authors"][:3]) + (", et al." if len(info["authors"]) > 3 else "")
    lic = info["license"].upper().replace("-", " ") if info["license"] else ""
    src = f"Text via Europe PMC ({info['pmcid']})" if info["pmcid"] else "Abstract text via Europe PMC"
    terms = f"License: {lic} (as reported by Europe PMC)" if lic else "License not stated by Europe PMC - check the publisher's terms"
    return f"{src} · {who} · {info['journal']} {info['year']} · {terms} · re-typeset by paper-quote-shot, not the original layout"


def page_html(info: dict, paras: list, n: int, a: int, b: int) -> str:
    esc = html.escape
    head, text = paras[n]
    body = ""
    for i in range(max(0, n - 1), min(len(paras), n + 2)):   # hit paragraph plus one neighbour each side
        if i == n:
            t = f"{esc(text[:a])}<span id='hit'>{esc(text[a:b])}</span>{esc(text[b:])}"
        else:
            t = esc(paras[i][1])
        body += f"<p>{t}</p>"
    who = ", ".join(info["authors"][:3]) + (", et al." if len(info["authors"]) > 3 else "")
    meta = " · ".join(x for x in (info["journal"], info["year"], f"PMID {info['pmid']}") if x)
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{PAGE_CSS}</style></head><body><div id='paper'>"
            f"<h1>{esc(info['title'])}</h1><div class='authors'>{esc(who)}</div><div class='meta'>{esc(meta)}</div>"
            f"<h2>{esc(head)}</h2>{body}<div class='foot'>{esc(attribution(info))}</div></div></body></html>")


def render_page(html_text: str, out_dir: Path, stem: str, mark: str):
    """Typeset in headless Chromium, find the hit lines, screenshot, draw marks. No network."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page(viewport={"width": 800, "height": 900}, device_scale_factor=SCALE, locale="en-US")
            page.set_content(html_text)
            lines = page.evaluate(LINES_JS)
            tmp = Path(out_dir) / f"{stem}.png"
            tmp.parent.mkdir(parents=True, exist_ok=True)
            page.locator("#paper").screenshot(path=str(tmp))
        finally:
            browser.close()
    if not lines:
        raise ValueError("could not lay out the marked text")
    with Image.open(tmp) as im:
        img = im.convert("RGB")
    ext = draw_marks(img, [tuple(v * SCALE for v in ln) for ln in lines], mark)
    return _save(img, ext, out_dir, stem)


def capture_epmc(pmid: str, quote: str, out_dir: Path, cache_dir: Path | None = None, mark: str = "underline", fuzzy: bool = True) -> Capture:
    from . import epmc
    quote, mark = check_quote(quote), check_mark(mark)
    inf, paras, n, a, b, mode = epmc.locate(pmid, quote, cache_dir, fuzzy)
    main, zoom = render_page(page_html(inf, paras, n, a, b), out_dir, f"pmid-{pmid}", mark)
    return Capture(main, zoom, mode, paras[n][1][a:b], inf, paras[n][0])


# --- your own PDF -------------------------------------------------------------------

def _line_groups(boxes: list) -> list[list]:
    """Group char boxes (l, b, r, t) into lines; two columns give separate groups."""
    lines: list[list] = []
    for bx in boxes:
        half = (bx[3] - bx[1]) / 2
        for ln in lines:
            if abs(ln[0][1] - bx[1]) <= half and abs(ln[0][3] - bx[3]) <= half:
                ln.append(bx)
                break
        else:
            lines.append([bx])
    return lines


def capture_pdf(pdf: bytes | Path, quote: str, out_dir: Path, mark: str = "underline", fuzzy: bool = True, stem: str = "pdf") -> Capture:
    import pypdfium2 as pdfium
    quote, mark = check_quote(quote), check_mark(mark)
    if isinstance(pdf, (str, Path)):
        pdf = Path(pdf).read_bytes()
    if not pdf.startswith(b"%PDF-"):
        raise ValueError("not a PDF file")
    if len(pdf) > PDF_MAX_BYTES:
        raise ValueError("PDF is larger than 50 MB")
    try:
        doc = pdfium.PdfDocument(pdf)
    except pdfium.PdfiumError as e:
        raise ValueError("password-protected PDF" if "password" in str(e).lower() else "could not open the PDF") from e
    try:
        if len(doc) > PDF_MAX_PAGES:
            raise ValueError(f"PDF has more than {PDF_MAX_PAGES} pages")
        tps = [doc[i].get_textpage() for i in range(len(doc))]
        texts = [tp.get_text_range() for tp in tps]
        if not any(texts):
            raise ValueError("no text layer (scanned PDF) - this tool needs selectable text")
        hit = match.find(texts, quote, fuzzy)
        if not hit:
            raise ValueError("quote not found in the PDF")
        n, a, b, mode = hit
        tp, text = tps[n], texts[n]
        boxes = [bx for i in range(a, b) if not text[i].isspace() and (bx := tp.get_charbox(i)) and bx[2] > bx[0] and bx[3] > bx[1]]
        page = doc[n]
        img = page.render(scale=SCALE).to_pil().convert("RGB")
        h = page.get_height()
        lines = [(min(bx[0] for bx in ln) * SCALE, (h - max(bx[3] for bx in ln)) * SCALE,
                  max(bx[2] for bx in ln) * SCALE, (h - min(bx[1] for bx in ln)) * SCALE) for ln in _line_groups(boxes)]
        ext = draw_marks(img, lines, mark)
        if img.height > PDF_TALL:   # very tall page: keep a band around the mark
            top = max(0, int(ext[1]) - PDF_BAND)
            img = img.crop((0, top, img.width, min(img.height, int(ext[3]) + PDF_BAND)))
            ext = (ext[0], ext[1] - top, ext[2], ext[3] - top)
        main, zoom = _save(img, ext, out_dir, stem)
        return Capture(main, zoom, mode, text[a:b], {}, f"page {n + 1}")
    finally:
        doc.close()
