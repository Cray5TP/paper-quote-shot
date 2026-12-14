import argparse
import os
import sys
from pathlib import Path

from . import __version__, shot


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="paper-quote-shot", description="Screenshot a quoted sentence from a paper with a red mark and a zoomed copy.")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, what in (("epmc", "PMID of an open-access paper on Europe PMC"), ("pdf", "path to a PDF you are allowed to use")):
        p = sub.add_parser(name)
        p.add_argument("source", help=what)
        p.add_argument("quote", help="the sentence to find (10-600 characters)")
        p.add_argument("-o", "--out", default="out", help="output folder (default: out)")
        p.add_argument("--mark", default="underline", choices=shot.MARKS)
        p.add_argument("--no-fuzzy", action="store_true", help="exact/loose matching only")
        if name == "epmc":
            p.add_argument("--cache-dir", default=os.environ.get("PAPER_QUOTE_SHOT_CACHE", ".cache/paper-quote-shot"),
                           help="where Europe PMC responses are cached (default: .cache/paper-quote-shot)")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "epmc":
            c = shot.capture_epmc(a.source, a.quote, Path(a.out), Path(a.cache_dir), a.mark, not a.no_fuzzy)
            print(shot.attribution(c.info))
            if not c.info["license"].lower().startswith("cc"):
                print("warning: no Creative Commons licence reported - do not republish this image without checking the terms", file=sys.stderr)
        else:
            c = shot.capture_pdf(Path(a.source), a.quote, Path(a.out), a.mark, not a.no_fuzzy, Path(a.source).stem)
    except (ValueError, ConnectionError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(f"found ({c.mode}) in {c.where}: {c.matched[:100]}")
    if c.mode == "fuzzy":
        print("warning: fuzzy match - check the marked text against your quote", file=sys.stderr)
    print(c.main)
    print(c.zoom)
    return 0
