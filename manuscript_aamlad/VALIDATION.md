# Local validation after the presentation revision, 13 October 2026

The current camera-ready submission is the named `main.pdf` with revisions highlighted in blue.
Set `\highlightfalse` in the preamble of `main.tex` for a clean version; the validation below is historical.

- Both anonymous builds completed with pdflatex/BibTeX. Each PDF contains 15 pages,
  including references, using the supplied Springer LNCS class and bibliography style.
  No font size or page geometry was changed to meet the page target.
- Neither final log contains undefined citations/references or overfull boxes. Two
  underfull vertical boxes, one underfull table-text box, and the existing amsmath vector
  accent warning remain. Visual inspection shows no clipped, overlapping, or missing content.
- All 15 pages of the final candidate PDF were rendered at a 1200-pixel page height and
  inspected. The code, practical table, mathematical displays, figure labels, bibliography,
  headers and page numbers are legible and contained within the LNCS text area.
- A read-only cross-review by the authoring agent for the companion paper found no new
  scientific overclaim. Its precision suggestions were applied: PCA directions come from
  the eigendecomposition; the version-specific bound is a sorting partition bound; unstable
  tie displacement need not be monotone in row index.
- Static comparison with the previous AAMLAD source at `6ff8c1c` preserved all seven exact
  equation/align blocks, the multiset of 500 numeric tokens in the scientific body from
  Ranking Rules through the dispatch results, and all 18 citation occurrences. Only the
  order and explanatory presentation changed. The two figure captions now state their
  central findings while preserving experimental sizes and design qualifiers.
- The earlier principal null, R37/R38 power, Big Five decomposition, and WSS source checks
  remain applicable. Own-null calibration, positive same-sign power cases, mixed-sign
  losses, unknown real-data factor counts, and causal-dispatch limits remain explicit.
- All 44 copied summary/provenance files passed SHA-256 verification after editing.
  No evidence values or figures were changed. The small `evidence/` directory remains a
  summary subset; a separate supplemental archive adds retained full revision run records,
  raw spectra and executed notebooks. No permanent public archive is claimed.
- Previous manuscript-author names and affiliation are absent from the new TeX and PDF.
  Both builds show Anonymous Authors, as requested after the author-group change.
- This validation used file reading, static text comparison, hashing and document
  compilation/rendering only. No scientific simulation, pytest run, or new local numerical
  experiment was performed.

Before submission, the final author group must review and approve the manuscript,
and supply any required names/contact/funding metadata
to the submission system. The owner confirmed no competing interests on 13 October; the
manuscript contains the declaration. Exact submission-system requirements remain to be checked.

## 14 October 2026 handoff check

The current anonymous PDF was rebuilt after the visual abstract was kept as a standalone
asset. Both build aliases contain the same extracted text and 15 pages. The first page
starts with the abstract after the title block; the hero figure is absent from the
manuscript. Three scientific figures remain, citations resolve, and the current PDF has
SHA-256 cac40e2b2e637418f8d1393707ca87b46d021fe964f872f0a9ec89314fda18c5.
The first, representative figure, and last pages were visually checked. Tectonic was
used for this local rebuild because the system pdflatex lacks newtxtext.sty.

## Graphical abstract integration, 14 October 2026

The compact vector graphical abstract was added as Fig. 1 after the abstract. Tectonic
rebuilt `main.pdf` and the former anonymous build alias; both had 15 pages and identical extracted
text. The new figure appears at the top of page 2, with its caption legible at LNCS
text width. The earlier wide outreach figure remains outside the paper. That graphical-abstract build
had SHA-256 77c2eabe849f12c7208809df5c2d97930ef6c11ac868732c22ec3f4e04380ff9.

## Narrative revision, 14 October 2026

The edited TeX and the former equivalent anonymous source alias compiled to 15-page
anonymous PDFs with identical extracted text. The opening, graphical abstract, moved
mechanism section and WSS recoding result were visually inspected after rendering.
The source claims and numerical evidence were checked against the previous text; no
simulations or evidence files changed. That editorial build SHA-256: 1fa4695301691fcac82371a0740a05c6dd217fa6afee6ac600ee8775ad992988.

## Layout repair, 14 October 2026

Rendered and visually inspected all 14 pages after placing large figures and tables
with their completed explanatory blocks. The power and PA figures no longer occupy
intervening float-only pages, and the questionnaire and processor displays follow
the text that introduces them. Both anonymous builds have identical extracted text;
no experimental numbers or plotted assets changed. Current main PDF SHA-256: 2f92e9e9ccaabf716bea0646fc8fe4ad1e1a80017804e1bd82dcadb62229b3f7.
