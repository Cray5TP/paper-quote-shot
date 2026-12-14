import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
FIX = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def fixtures():
    return FIX


@pytest.fixture(scope="session")
def paras(fixtures):
    """Paragraphs of the two bundled CC BY papers: {pmid: [(heading, text)]}."""
    from paper_quote_shot import epmc
    out = {}
    for pmid in ("36341456", "36142636"):
        rec = epmc.fetch_record(pmid, fixtures)
        out[pmid] = epmc.abstract_paras(rec) + epmc.fulltext_paras(rec, fixtures)
    return out


@pytest.fixture(scope="session")
def sample_pdf(tmp_path_factory, paras):
    from pdfgen import to_pdf
    p = tmp_path_factory.mktemp("pdf") / "sample.pdf"
    to_pdf([t for _, t in paras["36341456"][:14]], p)
    return p
