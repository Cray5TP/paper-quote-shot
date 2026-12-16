<p align="center"><img src="assets/hero.png" alt="Paste a sentence, get the paper page underlined. 840 of 840 planted quotes found in the right paragraph, measured." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-338ced?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/tests-24_passing_offline-00a888?style=flat-square" alt="24 tests passing, offline">
  <img src="https://img.shields.io/badge/measured-840%2F840_planted_quotes-e76624?style=flat-square" alt="840 of 840 planted quotes">
</p>

<h1 align="center">🔎 840 of 840 damaged quotes found<br>in the right paragraph, then underlined.</h1>

<h3 align="center">A CLI that takes a sentence and a paper (Europe PMC open-access full text, or your own PDF), finds it, and writes a PNG with a red underline plus a zoomed copy.<br>Measured on quotes planted in two CC BY papers, with line-break hyphens, ligatures, typos and a dropped word.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🎯 840/840</h2><b>found in the right paragraph</b><br><sub>7 kinds of damage x 120 quotes</sub></td>
<td align="center" width="33%"><h2>🚫 1 / 360</h2><b>false matches on quotes not in the paper</b><br><sub>0 of 360 with <code>--no-fuzzy</code></sub></td>
<td align="center" width="33%"><h2>⏱️ 10 ms</h2><b>to locate a quote</b><br><sub>mean over 840, 37-53 paragraphs; a full capture takes about 1.4 s</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="#%EF%B8%8F-limits">⚠️ Limits</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Hit rate per kind of damage, false matches, and speed" width="100%"></p>

<p align="center"><img src="assets/flow.gif" alt="A quote copied from a PDF with hyphenated line breaks is folded, found in the paper text, and underlined" width="88%"></p>

## 🙋 New here?

When you cite a sentence from a scientific paper in a report, slide or blog, it looks professional to show the sentence in its place, underlined, with the source. Making that picture by hand takes screenshots and a drawing tool, and a sentence copied out of a PDF often does not match the paper's text exactly (words broken by hyphens at line ends, joined letters like "ﬁ", curly quotes). `paper-quote-shot` takes the sentence and a paper (from the free Europe PMC database, or your own PDF), finds the sentence even if the copy is a bit messy, and saves a picture with a red underline plus a zoomed copy. It is for students, researchers and writers who quote papers. The headline "840 of 840" means: in a test where I damaged 840 quotes on purpose, the tool still found every one in the right paragraph.

### 📖 Words used here

- **CLI**: a program you run by typing a command instead of clicking.
- **Europe PMC / PMID**: a free European database of biomedical papers; a PMID is the number that identifies one paper there.
- **Open access / CC BY**: a paper anyone may read freely; CC BY is a licence that allows reuse if you credit the authors.
- **Full text / abstract**: the whole paper, or only its short summary.
- **PDF text layer**: the hidden, selectable text inside a PDF. A scanned PDF without it cannot be searched.
- **Ligature (`ﬁ`) / soft hyphen**: two letters joined into one symbol, and an invisible hyphen the layout may insert. Both break plain text matching.
- **Fold / NFKC**: making two texts comparable by removing such differences (joining ligatures, lower-casing, dropping spaces and hyphens).
- **Exact / loose / fuzzy match**: exact finds the same text; loose also ignores punctuation and quote style; fuzzy tolerates typos and a missing word (it must still match at least 90% of the characters).
- **Planted quote / mutation / damage kind**: a test sentence I deliberately damaged (a typo, a dropped word, a hyphen at a line end) to see whether the tool still finds it.
- **False match**: the tool underlines something that is not really the quote. Here 1 in 360 happened with fuzzy matching on.
- **`--no-fuzzy`**: a strict mode that turns fuzzy matching off.
- **Headless Chromium / Playwright**: a web browser that runs without a window and is controlled by code; it draws the page picture.
- **pdfium / glyph box**: a library that reads PDFs, and the rectangle around each letter, which is where the underline is drawn.
- **Re-typeset**: the page is laid out again from text, so it does not look exactly like the journal's page.
- **Cache**: saved copies of earlier downloads so they need not be fetched again.
- **Exit code**: the small number a command returns when it ends; here 0 means found, 1 means not found or an error.
- **ms / mean / seed / `difflib`**: a thousandth of a second; the average; a fixed number that makes random sampling repeatable; Python's built-in text comparison tool.
- **pip / pytest**: Python's installer and its automatic test runner.

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: page 1 of a PDF made from a bundled CC BY paper. Right: real `paper-quote-shot pdf` output for a sentence from it, re-typeset with a red underline. Regenerate with `python analysis/before_after.py`.

## 🤔 Why

You quote a sentence from a paper and want a clean picture of it in context: the page, the sentence underlined, a zoomed crop, the source. Doing that by hand means screenshots and a drawing tool. Publisher pages often block automated browsers, and a sentence copied out of a PDF rarely matches the page text (line-end hyphens, `ﬁ` ligatures, curly quotes).

`paper-quote-shot` does it in one command and does not touch publisher sites:

| Source | What it uses | Output |
|---|---|---|
| `epmc <PMID>` | [Europe PMC REST API](https://europepmc.org/RestfulWebService) abstract + open-access full text, cached, at most 1 request/s | The paragraph (with its neighbours) re-typeset in headless Chromium, with title, journal, **the license Europe PMC reports, and an attribution line printed on the image** |
| `pdf <file>` | Text layer of a PDF you are allowed to use (pdfium) | The real page, rendered at 2x, with the mark drawn on the glyph boxes |

Both write `<name>.png` and `<name>-zoom.png`.

<p align="center"><img src="assets/example.png" alt="Example capture of a CC BY paper with the sentence underlined in red" width="62%"> <img src="assets/example-zoom.png" alt="Zoomed copy" width="36%"></p>

<p align="center"><sub>Real output for PMID 36142636 (CC BY, Pop et al. 2022, Int J Mol Sci). The page is re-typeset from Europe PMC text, not the journal's layout.</sub></p>

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="Two captures (exact and fuzzy) and the 24 tests passing" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/paper-quote-shot && cd paper-quote-shot
pip install .                 # pillow, playwright, pypdfium2
playwright install chromium   # used to typeset the page

paper-quote-shot epmc 36142636 "Recently, the association between 25(OH)D deficiency and the progression of fibrosis in CLD was confirmed" -o out
paper-quote-shot pdf my-paper.pdf "the sentence you want" -o out --mark both
```

Options: `--mark underline|box|both` (default underline), `--no-fuzzy` (exact and loose matching only), `--cache-dir` for Europe PMC responses (default `.cache/paper-quote-shot`, or env `PAPER_QUOTE_SHOT_CACHE`). Exit code 0 found, 1 not found or error. The same from Python: `paper_quote_shot.shot.capture_epmc(pmid, quote, out_dir)` and `capture_pdf(path, quote, out_dir)`, both return a `Capture` (paths, match mode, the marked text, paper info).

## 📊 Results

<table align="center">
<tr>
<td align="center" width="50%"><img src="assets/fig1.png" alt="Fig. 1 hit rate by damage kind"><br><sub><b>Fig. 1</b> 120 quotes per kind (60 per paper). All 840 land in the right paragraph: 617 by exact or loose rules, 223 by fuzzy.</sub></td>
<td align="center" width="50%"><img src="assets/fig2.png" alt="Fig. 2 false matches"><br><sub><b>Fig. 2</b> 360 quotes that are not in the paper: 1 false match with fuzzy on, 0 with <code>--no-fuzzy</code>.</sub></td>
</tr>
<tr>
<td align="center"><img src="assets/fig3.png" alt="Fig. 3 PDF hit rate"><br><sub><b>Fig. 3</b> A 13-page PDF typeset from paper text: 39/40 per damage kind; the miss is a sentence split across a page break.</sub></td>
<td align="center"><img src="assets/fig4.png" alt="Fig. 4 time"><br><sub><b>Fig. 4</b> Locating a quote takes 10.4 ms on average; a full capture takes 1.4 s (Europe PMC, cached) or 0.1 s (PDF).</sub></td>
</tr>
</table>

How it was measured: `python analysis/bench.py` (raw numbers in `analysis/results.json`), Windows 11, AMD64 Family 25 (Zen 4) CPU, Python 3.12.8, Playwright 1.64.1, Pillow 13.0.0, pypdfium2 5.15.1, 2026-12-14. Sentences of 60-300 characters are sampled with a fixed seed from the two bundled CC BY papers ([CREDITS.md](CREDITS.md)); "right paragraph" means the match is in the paragraph the sentence came from. The marked span itself is weaker for fuzzy hits: with two typos 111 of 120 spans overlap the true sentence by at least 90%, with a dropped word 93 of 120. These are quotes I damaged myself, so they show the rules work, not how real users will paste.

**How to read the numbers.** Found in the right paragraph: the goal is as close to 840 / 840 as possible; a miss means the tool underlined nothing or the wrong place. False matches on quotes that are not in the paper: the good value is 0, because underlining a sentence that is not there would be misleading; that is why a warning is printed on fuzzy hits and `--no-fuzzy` exists. Span overlap (111 of 120 with typos, 93 of 120 with a dropped word): this says how exactly the underline covers the true sentence; lower than the paragraph rate is expected for fuzzy hits, so glance at the picture. Time: about 10 ms to find the quote is instant; the 1.4 s of a full capture is mostly drawing the picture.

## ⚙️ How it works

1. **Fold** both the quote and the text: NFKC (`ﬁ` becomes `fi`), lower-case, drop spaces, drop soft hyphens and hyphen+newline.
2. **exact**: substring search on the folded text. **loose**: again with only letters and digits (quote style, dashes, punctuation). **fuzzy**: short pieces of the quote vote for an alignment, then `difflib` must line up at least 90% of the characters in runs of 4 or more. Exact beats loose beats fuzzy across *all* paragraphs, so a fuzzy hit never hides an exact one.
3. The match is mapped back to offsets in the original text, so the mark covers only the quoted words, line by line.
4. Europe PMC: abstract first, then open-access full text (citation numbers removed). Responses are cached on disk; requests are at least 1 s apart and carry the user agent `paper-quote-shot/<version> (+repo url)`. PDF: pdfium char boxes of the match, drawn on the rendered page.

Tests (`python -m pytest`, 24, offline) use recorded Europe PMC responses from two CC BY papers in `tests/fixtures/` and a PDF that the tests generate themselves. No network, no copyrighted PDF.

## ⚠️ Limits

- The quote has to sit in **one paragraph** (Europe PMC) or **one page** (PDF). Sentences that cross a paragraph or page break are not found (1 of 40 in my PDF set).
- Europe PMC only has full text for **open-access** papers; otherwise only the abstract is searched. Scanned PDFs (no text layer) are rejected.
- The Europe PMC image is a re-typeset page, **not the journal's layout**. Check the license printed on it before you republish: it is only what Europe PMC reports, and a warning is printed when no Creative Commons license is reported. A PDF capture shows the PDF you give it, so its rights are yours to check.
- Fuzzy matching can be wrong: 1 false match in 360 near-miss quotes here, and a fuzzy hit prints a warning so you can check the underline. Use `--no-fuzzy` for strict mode.
- Small test set: 2 papers, English, biomedical text, damage I generated. Tables, figures and equations are not searched. Two captures of the same PMID into one folder overwrite each other.
- Timing is one machine. One earlier run, while another job was using the CPU, averaged 5.0 s per cached capture instead of 1.4 s. A first uncached capture is network-bound: 29.6 s once here (two requests).
- Mixed-script or right-to-left text and non-Latin PDFs were not tested.

## ⭐ If this helped

A star helps others find it. Issues with a paper that does not match are welcome (send the PMID and the quote, not the PDF).

## 📄 License

[MIT](LICENSE) © Cray5TP. Bundled test data: two CC BY papers, see [CREDITS.md](CREDITS.md).
