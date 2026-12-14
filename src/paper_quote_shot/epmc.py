"""Europe PMC REST client: record + abstract + open-access full text, with a disk cache
and a polite request rate. The network is touched in http_get() only."""
import html
import json
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from . import REPO_URL, __version__, match

BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"
USER_AGENT = f"paper-quote-shot/{__version__} (+{REPO_URL})"
TIMEOUT, CAP = 20, 10 * 1024 * 1024
MIN_INTERVAL = 1.0   # seconds between requests
_last = [0.0]


class NotFound(ValueError):
    pass


def http_get(url: str) -> bytes:
    wait = _last[0] + MIN_INTERVAL - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:   # noqa: S310 - fixed https host
            data = r.read(CAP + 1)
    except Exception as e:
        raise ConnectionError(f"could not reach Europe PMC: {e}") from e
    finally:
        _last[0] = time.monotonic()
    if len(data) > CAP:
        raise ConnectionError("response too large")
    return data


def _cached(url: str, cache: Path | None) -> bytes:
    if cache and cache.is_file():
        return cache.read_bytes()
    data = http_get(url)
    if cache:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(data)
    return data


def clean(fragment: str) -> str:
    """Drop tags, unescape, collapse spaces. A lone '<' like '<5 mg' is kept (tags start with a letter or /)."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"</?[A-Za-z][^>]*>", "", fragment or ""))).strip()


def fetch_record(pmid: str, cache_dir: Path | None = None) -> dict:
    if not re.fullmatch(r"[0-9]{1,10}", pmid or ""):
        raise ValueError("PMID must be 1-10 digits")
    url = f"{BASE}/search?query=EXT_ID:{pmid}%20AND%20SRC:MED&resultType=core&format=json"
    data = _cached(url, cache_dir / f"epmc-{pmid}.json" if cache_dir else None)
    try:
        rec = ((json.loads(data).get("resultList") or {}).get("result") or [None])[0]
    except (ValueError, AttributeError):
        rec = None
    if not isinstance(rec, dict):
        raise NotFound(f"Europe PMC has no record for PMID {pmid}")
    return rec


def info(rec: dict) -> dict:
    authors = [a.strip() for a in re.split(r",\s*", (rec.get("authorString") or "").rstrip(".")) if a.strip()]
    return {"pmid": str(rec.get("pmid") or ""), "pmcid": rec.get("pmcid") or "", "authors": authors,
            "title": clean(rec.get("title")), "year": str(rec.get("pubYear") or ""),
            "journal": ((rec.get("journalInfo") or {}).get("journal") or {}).get("title") or rec.get("journalTitle") or "",
            "license": rec.get("license") or "", "open_access": rec.get("isOpenAccess") == "Y"}


def abstract_paras(rec: dict) -> list[tuple[str, str]]:
    """abstractText (HTML-ish) -> [(heading, text)]; sub-headings are carried to the next paragraph."""
    raw = re.sub(r"<h\d[^>]*>(.*?)</h\d>", lambda m: f"\n\x00{clean(m.group(1))}\x01\n", rec.get("abstractText") or "", flags=re.S | re.I)
    raw = re.sub(r"</?(p|br|sec|div|li|ul|ol)\b[^>]*>", "\n", raw, flags=re.I)
    out, label = [], ""
    for line in raw.split("\n"):
        if line.startswith("\x00"):
            label = line.strip("\x00\x01")
        elif text := clean(line):
            out.append((label or "Abstract", text))
            label = ""
    return out


_EMPTY = re.compile(r"\s*[\[(][,;\s\u2013-]*[\])]")   # brackets left behind by removed citations


def _ptext(el) -> str:
    """Element text without bibliography markers (the '12' in 'effect.12')."""
    out = [el.text or ""]
    for c in el:
        if not (c.tag == "xref" and c.get("ref-type") == "bibr"):
            out.append(_ptext(c))
        out.append(c.tail or "")
    return "".join(out)


def fulltext_paras(rec: dict, cache_dir: Path | None = None) -> list[tuple[str, str]]:
    """Open-access full text -> [(section title, paragraph)]; empty if there is no open text."""
    pmcid = str(rec.get("pmcid") or "")
    if rec.get("isOpenAccess") != "Y" or not re.fullmatch(r"PMC\d+", pmcid):
        return []
    xml = _cached(f"{BASE}/{pmcid}/fullTextXML", cache_dir / f"epmc-{pmcid}.xml" if cache_dir else None)
    root = ET.fromstring(xml)
    out = []
    for sec in root.iter("sec"):
        t = sec.find("title")
        title = clean("".join(t.itertext())) if t is not None else ""
        out += [(title or "Full text", s) for p in sec.findall("p") if (s := _EMPTY.sub("", clean(_ptext(p))))]
    return out


def locate(pmid: str, quote: str, cache_dir: Path | None = None, fuzzy: bool = True):
    """-> (info, paras, paragraph_number, start, end, mode). Abstract first, then open full text."""
    rec = fetch_record(pmid, cache_dir)
    for paras in (abstract_paras(rec), None):
        if paras is None:
            paras = fulltext_paras(rec, cache_dir)
        if hit := match.find([t for _, t in paras], quote, fuzzy):
            n, a, b, mode = hit
            return info(rec), paras, n, a, b, mode
    raise NotFound("quote not found in the abstract or the open-access full text")
