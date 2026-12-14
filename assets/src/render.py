"""Renders the README stills. python render.py [hero results] — reads ../../analysis/results.json into data.js first."""
import json, pathlib, sys
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent
SIZES = {"hero": (1280, 640), "results": (1280, 720)}

def data():
    r = json.loads((HERE.parent.parent / "analysis" / "results.json").read_text(encoding="utf8"))
    (HERE / "data.js").write_text("window.D = " + json.dumps(r) + ";", encoding="utf8")

def shoot(page, name, w, h):
    page.set_viewport_size({"width": w, "height": h})
    page.goto((HERE / f"{name}.html").as_uri())
    page.wait_for_load_state("networkidle")
    page.evaluate("document.fonts.ready")
    page.screenshot(path=str(OUT / f"{name}.png"), clip={"x": 0, "y": 0, "width": w, "height": h})

def figs(page):
    page.set_viewport_size({"width": 1400, "height": 900})
    page.goto((HERE / "figs.html").as_uri())
    page.wait_for_load_state("networkidle")
    page.evaluate("document.fonts.ready")
    for i in range(1, 5):
        page.locator(f"#f{i}").screenshot(path=str(OUT / f"fig{i}.png"))
        print("wrote", OUT / f"fig{i}.png")


if __name__ == "__main__":
    data()
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(device_scale_factor=2)
        if "figs" in sys.argv[1:]:
            figs(page)
        for n in [a for a in sys.argv[1:] if a in SIZES] or ([] if "figs" in sys.argv[1:] else list(SIZES)):
            shoot(page, n, *SIZES[n])
            print("wrote", OUT / f"{n}.png")
        b.close()
