import pytest
from PIL import Image

from paper_quote_shot import shot


def red(path):
    b = Image.open(path).convert("RGB").tobytes()
    return sum(1 for r, g, bl in zip(b[0::3], b[1::3], b[2::3]) if r > 200 and g < 80 and bl < 80)


def test_epmc_capture_draws_mark_and_zoom(tmp_path, fixtures):
    c = shot.capture_epmc("36142636", "Vitamin D is important in cell growth and differentiation, immune function",
                          tmp_path, fixtures)
    assert c.mode == "exact" and red(c.main) > 500
    assert Image.open(c.zoom).width > 0 and Image.open(c.zoom).size != Image.open(c.main).size
    assert "CC BY" in shot.attribution(c.info)


def test_marks_differ(tmp_path, fixtures):
    q = "Vitamin D is important in cell growth and differentiation, immune function"
    ul = red(shot.capture_epmc("36142636", q, tmp_path / "a", fixtures, "underline").main)
    both = red(shot.capture_epmc("36142636", q, tmp_path / "b", fixtures, "both").main)
    assert both > ul


def test_pdf_capture_with_ligatures_and_hyphenation(tmp_path, sample_pdf, paras):
    quote = paras["36341456"][3][1][:160]   # a real sentence start; the PDF has ligatures + soft-hyphen breaks
    c = shot.capture_pdf(sample_pdf, quote, tmp_path)
    assert c.mode in ("exact", "loose") and red(c.main) > 200 and c.where.startswith("page")


def test_pdf_not_found_and_not_pdf(tmp_path, sample_pdf):
    with pytest.raises(ValueError, match="not found"):
        shot.capture_pdf(sample_pdf, "Completely unrelated sentence about quantum chromodynamics.", tmp_path)
    with pytest.raises(ValueError, match="not a PDF"):
        shot.capture_pdf(b"hello world, definitely text", "some quote that is long enough", tmp_path)


def test_cli_epmc_and_pdf(tmp_path, fixtures, sample_pdf, paras, capsys):
    from paper_quote_shot.cli import main
    q = "Vitamin D is important in cell growth and differentiation, immune function"
    assert main(["epmc", "36142636", q, "-o", str(tmp_path), "--cache-dir", str(fixtures)]) == 0
    out = capsys.readouterr().out
    assert "License: CC BY" in out and "found (exact)" in out
    assert main(["pdf", str(sample_pdf), paras["36341456"][3][1][:160], "-o", str(tmp_path)]) == 0
    assert main(["pdf", str(sample_pdf), "nothing like this is in the file at all", "-o", str(tmp_path)]) == 1
