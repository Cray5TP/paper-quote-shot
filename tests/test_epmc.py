import pytest

from paper_quote_shot import __version__, epmc, shot


def test_user_agent_names_tool_and_repo():
    assert epmc.USER_AGENT.startswith(f"paper-quote-shot/{__version__} (+https://github.com/")


def test_records_are_cc_by(fixtures):
    for pmid in ("36341456", "36142636"):
        assert epmc.info(epmc.fetch_record(pmid, fixtures))["license"] == "cc by"


def test_fulltext_has_no_citation_leftovers(paras):
    assert not any("[]" in t or "[,]" in t for _, t in paras["36142636"])
    assert len(paras["36142636"]) > 40


def test_cache_means_no_network(fixtures, monkeypatch):
    monkeypatch.setattr(epmc, "http_get", lambda url: pytest.fail("network used"))
    inf, plist, n, a, b, mode = epmc.locate("36142636", "Vitamin D is important in cell growth and differentiation", fixtures)
    assert mode == "exact" and plist[n][0].startswith("3.")


def test_cache_miss_downloads_once_and_stores(tmp_path, fixtures, monkeypatch):
    calls = []
    monkeypatch.setattr(epmc, "http_get", lambda url: calls.append(url) or (fixtures / "epmc-36341456.json").read_bytes())
    epmc.fetch_record("36341456", tmp_path)
    epmc.fetch_record("36341456", tmp_path)
    assert len(calls) == 1 and (tmp_path / "epmc-36341456.json").exists()


def test_rate_limit_sleeps(monkeypatch):
    slept = []
    monkeypatch.setattr(epmc.time, "sleep", slept.append)
    monkeypatch.setattr(epmc, "_last", [epmc.time.monotonic()])

    class R:
        def __enter__(self): return self
        def __exit__(self, *a): pass
        def read(self, n): return b"{}"
    monkeypatch.setattr(epmc.urllib.request, "urlopen", lambda req, timeout: R())
    epmc.http_get("https://example.invalid/x")
    assert slept and 0 < slept[0] <= epmc.MIN_INTERVAL


def test_bad_pmid_and_missing_quote(fixtures):
    with pytest.raises(ValueError):
        epmc.fetch_record("12ab")
    with pytest.raises(epmc.NotFound):
        epmc.locate("36142636", "this sentence is not in the paper at all, honestly", fixtures)


def test_quote_length_limits():
    with pytest.raises(ValueError):
        shot.check_quote("short")
    with pytest.raises(ValueError):
        shot.check_mark("circle")


def test_attribution_names_license_and_authors(fixtures):
    inf = epmc.info(epmc.fetch_record("36341456", fixtures))
    a = shot.attribution(inf)
    assert "CC BY" in a and "Plum LA" in a and "PMC9631817" in a
