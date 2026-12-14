from paper_quote_shot import match

TEXT = ("Vitamin D deficiency was con-\nfirmed in the ﬁrst cohort. The patients\nshowed a “clear” response, "
        "although only 12 of 40 completed the study.")


def span(quote, **kw):
    hit = match.find([TEXT], quote, **kw)
    return hit and (hit[3], TEXT[hit[1]:hit[2]])


def test_exact_ignores_case_and_whitespace():
    assert span("the patients showed a")[0] == "exact"
    assert span("THE PATIENTS SHOWED A")[0] == "exact"


def test_line_end_hyphenation_in_text():
    mode, got = span("deficiency was confirmed in the first cohort")
    assert mode == "exact" and got.startswith("deficiency") and got.endswith("cohort")


def test_ligature_in_text():
    assert span("in the first cohort")[0] == "exact"


def test_hyphen_break_inside_the_quote():
    assert span("Vitamin D deficiency was con-\nfirmed")[0] == "exact"


def test_loose_punctuation_style():
    assert span('showed a "clear" response')[0] == "loose"


def test_fuzzy_small_typo_and_span():
    mode, got = span("although only 12 of 40 completd the study")
    assert mode == "fuzzy" and got.endswith("study.") is False and "although only 12" in got


def test_no_fuzzy_flag():
    assert span("although only 12 of 40 completd the study", fuzzy=False) is None


def test_unrelated_sentence_is_not_matched():
    assert span("Mice were housed in a specific pathogen free facility with a twelve hour cycle") is None


def test_exact_beats_earlier_fuzzy():
    hit = match.find(["although only 12 of 40 completd the study", TEXT], "although only 12 of 40 completed the study")
    assert hit[0] == 1 and hit[3] == "exact"


def test_too_short():
    assert match.find([TEXT], "a b") is None
