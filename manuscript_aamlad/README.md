# AAMLAD-2026 manuscript package

The camera-ready submission is the named `main.pdf` with revisions highlighted in blue.
Set `\highlightfalse` in the preamble of `main.tex` for a clean version; the notes below record earlier revisions.

For the submission team, start with [`../SUBMISSION_HANDOFF.md`](../SUBMISSION_HANDOFF.md)
and [`../submission/METADATA.txt`](../submission/METADATA.txt). The uploaded private release
`aamlad-2026-review-20261013` is frozen at `2d199b73160a939596dec75f59f81f45ec505700`;
the release tag remains frozen, while the current submission PDF is `main.pdf` in this directory. Do not use the older PDF from that release for the current submission.

This is a separate conference adaptation of `journal-brm` at `9f291a1`, prepared on
13 October 2026 and revised the same day after a venue-fit assessment. The title and
opening now foreground representation construction and component selection despite null
recalibration; processor dispatch supports the mechanism after the applied results.
The older NeurIPS manuscript, submitted-plus-addendum line, and BRM
draft are preserved unchanged. No new scientific experiment, simulation, or local
test execution was used to prepare this version.

- `main.pdf`: current camera-ready LNCS PDF for submission, with highlighted revisions.
- `main.tex`: source; `\highlightfalse` disables revision highlighting.
- `llncs.cls`, `splncs04.bst`: actual Springer package supplied for this preparation,
  class v2.25 dated 3 September 2026; the LNCS geometry and font sizes are unchanged.
- `figures/`: existing vector figures copied from the BRM draft, without scientific edits.
- `figures/fig_visual_abstract.pdf` and `.svg`: standalone visual abstract for outreach;
  it is excluded from the submission PDF because its lettering is too small at LNCS width.
- `figures/fig_graphical_abstract.pdf` and `.png`: redesigned compact candidate for the paper;
  `figures/build_graphical_abstract.py` is its editable vector source. It is embedded as Fig. 1 in `main.pdf`.
- `evidence/`: byte-identical summary CSV/JSON files, original-source map, and SHA-256 hashes.
- `CHANGELOG.md`: scientific and editorial changes relative to the source draft.

Build the camera-ready PDF from this directory with `make`. Only LaTeX/BibTeX runs are
needed; figure generation and scientific simulations are not part of the build.
The submitted PDF must be reviewed by the human authors before submission.

The user instructed that author names be omitted because the author group has changed.
This new package therefore omits the former author list and affiliation. Before submission,
the current author group, corresponding author and verified email, ORCIDs if used, any
funding statement must be supplied as the submission system requires. The owner confirmed
on 13 October that the changed author group has no competing interests; that declaration is
included. The AI disclosure describes the earlier Claude contribution
and the current Codex adaptation; it does not claim that authors have already approved
this new PDF.

The public CFP specifies Springer LNCS, describes full papers as 12–15+ pages, and lists
a six-page minimum. It does not state a hard maximum. This package uses a conservative
15-page ceiling including the bibliography, pending confirmation in the submission system.
The draft is anonymous by user instruction; the public
CFP did not establish an anonymity rule, so final metadata must follow the submission system
or the chairs' guidance.
The source bundle and five release assets have been uploaded to the private GitHub release.
The repository does not record a confirmed Meteor submission ID; check the current status in the author account. A permanent public archive remains
outstanding. The private snapshot/release assets are
documented in [`../docs/GITHUB_RELEASE.md`](../docs/GITHUB_RELEASE.md); a private release
requires GitHub access and does not replace providing the reviewer archive separately.

The unchanged `evidence/` subset traces principal tables and figures to stored summaries;
it is not itself the full raw-run archive. The separate supplemental source archive adds
retained full revision records, including raw NPZ spectra and executed Colab notebooks,
under `repository/fullruns/`, with an artifact map and hashes. It does not claim to retain
every pilot or attempted run. Reproducing processor-specific results needs the documented
NumPy version and dispatch path. The release manifest records the exact source commit;
the repository and its release remain private.

## Editorial revision, 14 October 2026

The opening now states the tie-breaking defect directly. The eight-row example precedes
the formal decomposition; real-item recoding is introduced as a testable spectral
invariant. The abstract and Big Five/WSS results were shortened without changing
figures, simulations, or stored evidence. That editorial build had 15 pages;
SHA-256: `1fa4695301691fcac82371a0740a05c6dd217fa6afee6ac600ee8775ad992988`. Copy the updated abstract from
`../submission/METADATA.txt` into the submission form.

## Layout repair, 14 October 2026

The power and parallel-analysis figures now follow completed results instead of
interrupting the next paragraph. Fixed placement keeps the questionnaire figure and
processor table after their explanations. The current anonymous `main.pdf` is 14 pages;
SHA-256: `2f92e9e9ccaabf716bea0646fc8fe4ad1e1a80017804e1bd82dcadb62229b3f7`. The former anonymous build alias had identical extracted text.
