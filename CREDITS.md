# Credits

The files in `tests/fixtures/` are recorded Europe PMC REST responses (record JSON + full-text XML) for two papers that
Europe PMC reports as **CC BY** (`license: "cc by"` in the record). They are used unmodified as offline test data.
The copyright of the papers stays with their authors; CC BY requires attribution, given here.

| PMID | PMCID | Paper | Authors | Journal, year | License |
|---|---|---|---|---|---|
| 36341456 | PMC9631817 | Antibody production in mice requires neither vitamin D, nor the vitamin D receptor | Plum LA, Blaser W, Peter L, Prahl J, Seeman J, DeLuca HF | Frontiers in Immunology, 2022 | CC BY |
| 36142636 | PMC9503777 | The Role of Vitamin D and Vitamin D Binding Protein in Chronic Liver Diseases | Pop TL, Sîrbe C, Benţa G, Mititelu A, Grama A | International Journal of Molecular Sciences, 2022 | CC BY |

Source: Europe PMC REST API, https://europepmc.org/RestfulWebService (queried 2026-12-14).
Images in `assets/` that show paper text (`example.png`, `example-zoom.png`) are re-typeset from these two CC BY papers and carry the attribution line.

The test PDF is generated at test time by `tests/pdfgen.py` from the same text; no PDF is committed.
