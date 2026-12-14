"""Measure sentence location on a planted set. Run: python analysis/bench.py  (offline, uses tests/fixtures).
Writes analysis/results.json. Sentences are taken from the two bundled CC BY papers; each is perturbed the
way real quotes get damaged (copy from a PDF, retyped, etc.). Seeded, so rerunning gives the same set."""
import json
from difflib import SequenceMatcher
import platform
import random
import re
import statistics as st
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
from paper_quote_shot import epmc, match, shot  # noqa: E402
from pdfgen import to_pdf  # noqa: E402

FIX, N_PER_PAPER = ROOT / "tests" / "fixtures", 60
rng = random.Random(7)


def sentences(paras, n):
    """Sentences of 60-300 chars with their paragraph number."""
    pool = []
    for i, (_, t) in enumerate(paras):
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", t):
            if 60 <= len(s) <= 300:
                pool.append((i, s))
    return rng.sample(pool, min(n, len(pool)))


def words(s):
    return s.split(" ")


def v_plain(s): return s
def v_linebreaks(s): return " ".join(w + ("\n" if rng.random() < .2 else "") for w in words(s))


def v_hyphen(s):
    long_ = [w for w in words(s) if len(w) >= 8 and w.isalpha()]
    if not long_:
        return s
    w = rng.choice(long_)
    k = rng.randint(3, len(w) - 3)
    return s.replace(w, w[:k] + "-\n" + w[k:], 1)


def v_ligature(s): return s.replace("fi", "ﬁ").replace("fl", "ﬂ").replace("ff", "ﬀ")
def v_punct(s): return s.upper().replace("-", "–").replace("'", "’").replace('"', "“")


def v_typo(s):
    ws = words(s)
    for k in rng.sample(range(len(ws)), 2):
        w = ws[k]
        if len(w) > 3:
            j = rng.randrange(1, len(w) - 1)
            ws[k] = w[:j] + w[j + 1:]
    return " ".join(ws)


def v_dropword(s):
    ws = words(s)
    del ws[rng.randrange(2, len(ws) - 2)]
    return " ".join(ws)


def v_shuffle(s):
    ws = words(s)
    rng.shuffle(ws)
    return " ".join(ws)


def v_every3(s):
    return " ".join("foo" if k % 3 == 2 else w for k, w in enumerate(words(s)))


POSITIVE = dict(plain=v_plain, linebreaks=v_linebreaks, hyphen_break=v_hyphen, ligature=v_ligature, upper_and_dashes=v_punct,
                two_typos=v_typo, one_word_dropped=v_dropword)
NEGATIVE = dict(other_paper=None, shuffled_words=v_shuffle, every_3rd_word_replaced=v_every3)


def iou(a, b, c, d):
    return max(0, min(b, d) - max(a, c)) / (max(b, d) - min(a, c))


def flat(t): return re.sub(r"[^a-z0-9]", "", t.casefold())


def main():
    data = {}
    for pmid in ("36341456", "36142636"):
        rec = epmc.fetch_record(pmid, FIX)
        data[pmid] = epmc.abstract_paras(rec) + epmc.fulltext_paras(rec, FIX)
    sents = {p: sentences(data[p], N_PER_PAPER) for p in data}
    texts = {p: [t for _, t in data[p]] for p in data}
    res = {"machine": f"{platform.processor()} / {platform.platform()}", "python": platform.python_version(),
           "sentences_per_paper": N_PER_PAPER, "papers": list(data), "positive": {}, "negative": {}}
    times = []
    for name, fn in POSITIVE.items():
        row = dict(n=0, hit=0, hit_nofuzzy=0, right_paragraph=0, right_span=0, modes={"exact": 0, "loose": 0, "fuzzy": 0})
        for p in data:
            for para, s in sents[p]:
                q = fn(s)
                row["n"] += 1
                t0 = time.perf_counter()
                h = match.find(texts[p], q)
                times.append(time.perf_counter() - t0)
                if match.find(texts[p], q, fuzzy=False):
                    row["hit_nofuzzy"] += 1
                if h:
                    n, a, b, mode = h
                    row["hit"] += 1
                    row["modes"][mode] += 1
                    row["right_paragraph"] += n == para
                    row["right_span"] += n == para and flat(texts[p][n][a:b]) == flat(s)
        res["positive"][name] = row
    for name, fn in NEGATIVE.items():
        row = dict(n=0, false_match=0, false_match_nofuzzy=0)
        for p, other in (("36341456", "36142636"), ("36142636", "36341456")):
            for _, s in sents[p]:
                q = s if fn is None else fn(s)
                target = texts[other] if fn is None else texts[p]
                row["n"] += 1
                row["false_match"] += bool(match.find(target, q))
                row["false_match_nofuzzy"] += bool(match.find(target, q, fuzzy=False))
        res["negative"][name] = row
    res["match_ms_per_quote"] = {"mean": round(st.mean(times) * 1e3, 2), "p95": round(sorted(times)[int(len(times) * .95)] * 1e3, 2),
                                 "paragraphs_searched": {p: len(t) for p, t in texts.items()}}

    # end-to-end: Europe PMC fixture -> PNG pair (cached responses, Chromium typeset)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        e2e = []
        for p in data:
            for _, s in sents[p][:5]:
                t0 = time.perf_counter()
                shot.capture_epmc(p, s, Path(tmp), FIX)
                e2e.append(time.perf_counter() - t0)
        res["capture_epmc_cached_s"] = {"n": len(e2e), "mean": round(st.mean(e2e), 2), "max": round(max(e2e), 2)}

        # PDF: typeset the first 40 paragraphs of paper 1 with Chromium (ligature glyphs + real soft-hyphen line breaks)
        pdf = Path(tmp) / "bench.pdf"
        src = [t for _, t in data["36341456"][:40]]
        to_pdf(src, pdf)
        import pypdfium2 as pdfium
        doc = pdfium.PdfDocument(str(pdf))
        pdf_pages = [doc[i].get_textpage().get_text_range() for i in range(len(doc))]
        pages, alltext = len(doc), "".join(pdf_pages)
        doc.close()
        res["pdf"] = {"pages": pages, "line_end_hyphen_breaks_in_text": len(re.findall("[-\u00ad\u2010\ufffe][ \\t]*[\\r\\n]", alltext)),
                      "ligature_glyphs_in_text": len(re.findall("[ﬀ-ﬆ]", alltext)), "variants": {}}
        pool = [s for i, s in sentences(data["36341456"][:40], 40)]
        for name, fn in (("plain", v_plain), ("two_typos", v_typo), ("upper_and_dashes", v_punct), ("linebreaks", v_linebreaks)):
            row, ts, ok, span_ok, split = 0, [], 0, 0, 0
            for s in pool:
                row += 1
                t0 = time.perf_counter()
                try:
                    c = shot.capture_pdf(pdf, fn(s), Path(tmp), fuzzy=True)
                    ok += 1
                    span_ok += SequenceMatcher(None, flat(c.matched), flat(s)).ratio() >= .9
                except ValueError:
                    split += bool(match.find(["".join(pdf_pages)], fn(s)))   # found only when pages are glued together
                ts.append(time.perf_counter() - t0)
            res["pdf"]["variants"][name] = dict(n=row, hit=ok, right_span=span_ok, miss_split_across_pages=split, mean_capture_s=round(st.mean(ts), 2))
    out = ROOT / "analysis" / "results.json"
    out.write_text(json.dumps(res, indent=1), encoding="utf8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
