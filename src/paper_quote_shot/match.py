"""Find a quoted sentence inside page/paragraph text, tolerant of whitespace, line breaks,
end-of-line hyphenation, ligatures (fi -> fi), case, punctuation style and small typos.
Returns character offsets in the ORIGINAL text so callers can draw on the exact glyphs."""
import re
import unicodedata
from collections import Counter
from difflib import SequenceMatcher

HYPHENS = "-­‐‑"
SKIP = "￾­​"   # pdfium puts U+FFFE where a line-end hyphen was
_LINE_END = re.compile(r"[ \t]*[\r\n]")
FUZZY_MIN = 0.9   # share of the quote's characters that must line up


def _fold(text: str) -> tuple[str, list[int]]:
    """Lower-cased, NFKC-folded text without spaces / line-end hyphens, plus index into `text`."""
    flat, idx = [], []
    for i, ch in enumerate(text):
        if ch.isspace() or ch in SKIP:
            continue
        if ch in HYPHENS and _LINE_END.match(text, i + 1):
            continue
        for c in unicodedata.normalize("NFKC", ch).casefold():
            if not c.isspace():
                flat.append(c)
                idx.append(i)
    return "".join(flat), idx


def _loose(flat: str, idx: list[int]) -> tuple[str, list[int]]:
    """Letters and digits only — ignores quote/dash/punctuation style."""
    keep = [k for k, c in enumerate(flat) if c.isalnum()]
    return "".join(flat[k] for k in keep), [idx[k] for k in keep]


def _fuzzy(flat: str, want: str) -> tuple[int, int] | None:
    """Seed with short pieces of the quote, vote on where they line up, then verify with difflib."""
    n = len(want)
    k = min(10, n // 3)
    if k < 4:
        return None
    votes = Counter()
    for q in range(0, n - k + 1, 3):
        p = flat.find(want[q:q + k])
        for _ in range(20):   # cap repeats of common pieces
            if p < 0:
                break
            votes[p - q] += 1
            p = flat.find(want[q:q + k], p + 1)
    if not votes or votes.most_common(1)[0][1] < 2:
        return None
    off = votes.most_common(1)[0][0]
    lo, hi = max(0, off - 8), min(len(flat), off + n + 8)
    blocks = [b for b in SequenceMatcher(None, want, flat[lo:hi], autojunk=False).get_matching_blocks() if b.size]
    blocks = [b for b in blocks if b.size >= 4]   # scattered 1-3 char coincidences must not add up
    if not blocks or sum(b.size for b in blocks) / n < FUZZY_MIN:
        return None
    return lo + blocks[0].b, lo + blocks[-1].b + blocks[-1].size


def find(texts: list[str], quote: str, fuzzy: bool = True):
    """Search every text; prefer exact over loose over fuzzy across ALL texts.
    Returns (text_number, start, end, mode) with mode in exact|loose|fuzzy, or None."""
    want, _ = _fold(quote)
    if len(want) < 8:
        return None
    wl, _ = _loose(want, list(range(len(want))))
    folded = [_fold(t) for t in texts]
    for mode in ("exact", "loose", "fuzzy"):
        if mode == "fuzzy" and not fuzzy:
            break
        for n, (flat, idx) in enumerate(folded):
            if mode != "exact":
                flat, idx = _loose(flat, idx)
            q = want if mode == "exact" else wl
            if mode == "fuzzy":
                span = _fuzzy(flat, q)
                if not span:
                    continue
                a, b = span
            else:
                a = flat.find(q)
                if a < 0:
                    continue
                b = a + len(q)
            return n, idx[a], idx[b - 1] + 1, mode
    return None
