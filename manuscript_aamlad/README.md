# AAMLAD-2026 manuscript package

For the submission team, start with [`../SUBMISSION_HANDOFF.md`](../SUBMISSION_HANDOFF.md)
and [`../submission/METADATA.txt`](../submission/METADATA.txt). The uploaded private release
`aamlad-2026-review-20261013` is frozen at `2d199b73160a939596dec75f59f81f45ec505700`;
the release tag remains frozen, while the current submission PDF is `main-anonymous.pdf` in this directory. Do not use the older PDF from that release for the current submission.

This is a separate conference adaptation of `journal-brm` at `9f291a1`, prepared on
13 October 2026 and revised the same day after a venue-fit assessment. The title and
opening now foreground representation construction and component selection despite null
recalibration; processor dispatch supports the mechanism after the applied results.
The older NeurIPS manuscript, submitted-plus-addendum line, and BRM
draft are preserved unchanged. No new scientific experiment, simulation, or local
test execution was used to prepare this version.

- `main.pdf`: anonymous LNCS draft, the default candidate for author review.
- `main-anonymous.pdf`: equivalent anonymous build alias.
- `main.tex`: source; `main-anonymous.tex` supplies an anonymous build alias.
- `llncs.cls`, `splncs04.bst`: actual Springer package supplied for this preparation,
  class v2.25 dated 3 September 2026; the LNCS geometry and font sizes are unchanged.
- `figures/`: existing vector figures copied from the BRM draft, without scientific edits.
- `figures/fig_visual_abstract.pdf` and `.svg`: standalone visual abstract for outreach;
  it is excluded from the submission PDF because its lettering is too small at LNCS width.
- `evidence/`: byte-identical summary CSV/JSON files, original-source map, and SHA-256 hashes.
- `CHANGELOG.md`: scientific and editorial changes relative to the source draft.

Build both variants from this directory with `make`. Only LaTeX/BibTeX runs are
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
