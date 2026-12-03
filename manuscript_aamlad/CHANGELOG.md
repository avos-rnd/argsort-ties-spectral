# Changes from journal-brm @9f291a1

## Highlighted submission version and layout fixes, 3 December 2026

- Highlighting switched on for the Meteor submission. Every passage added or reworded
  relative to the submitted version is blue; checked by a token-level comparison with
  the submitted main.tex. Added blue to five reworded passages that were still black
  (Sect. 1 sentence on stable sorting, the n_eff formula, "Power experiments", the
  computing-platform paragraph, the design-history clause) and to the Human
  verification paragraph. Author names are not highlighted.
- The R40 table prints in blue (generator updated); redrawn Figs. 2-4 get a blue frame;
  references with corrected or added details (Baik, Chiani, Johnstone, Kendall, Putter,
  Christensen data set, Dobriban, x86-simd-sort) are blue. None of this moves text.
- Fixed `\rev`, which dropped the space after highlighted text.
- Shortened the notes of the NumPy 2.0 release-notes and x86-simd-sort references,
  bringing the paper to 17 pages.
- Removed an unused, non-embedded Helvetica font resource from
  fig_graphical_abstract.pdf; the rendered figure is unchanged.

## Final author details, disclosure and build project, 2 December 2026

- Added the five supplied authors and e-mail addresses; Nasybullin and Tuzov
  are corresponding authors, with the supplied Innopolis University affiliation.
- Preserved the author-supplied Data, Code, and Generative AI Use passage in full,
  including the original August–September and October disclosures.
- Removed only the December revision-drafting sentence; replaced the human-check
  placeholder with independently re-derived equations, verified results, corrected
  and supplemented analyses, and full manuscript revision and proofreading.
- This archive contains only the clean main.tex and main.pdf; tracked-change
  files and the legacy source alias were removed at the author's request.
- Included the official LNCS class and bibliography style, fonts and required
  companion packages, all article figures, build.sh and latexmkrc.
- Removed one identical duplicate dobriban2020 BibTeX entry that stopped the build;
  gave appendix PDF anchors distinct identifiers. Scientific content is unchanged.
- The included main.pdf is compiled from the included clean LaTeX source.

## Revision for the AAMLAD-2026 reviews (minor revision), December 2026

One post-review experiment, R40 (reviewer 4; `../R40_DESIGN.md`, committed before the run
at 93d4ba8; results from PR #1, `data/R40_all_PAPER_20261202_073646/`). All six gates
matched; block 0 reproduced 150 stored R39 values; 4,860 values recomputed from the raw
arrays matched the CSV.
Revised text prints in blue (`\rev`, `revblock`; `\highlightfalse` gives the clean version);
places needing an author's answer print in red (`\authorcheck`).

- Terminology defined once (tie-breaking, position-based, positional ranks, positional
  component) and used consistently (R3.7). Exact implementation of each ranking (R3.1).
- Introduction: relation to established results on midranks, ordinal and randomized
  tie-breaking (R4.1); three levels of claim, statistical / NumPy / processor (R3.2).
- Section 3: factor generator, latent versus observed correlation, discretization and
  loading matrices made explicit (R3.1); the fixed calibration constant explained, with its
  realized level (R2); interpretation of sequential parallel-analysis error rates, with
  Dobriban (2020) (R3.3).
- Notation (R2): `n_eff` in Eq. (1); midrank and displacement matrices `M`, `Delta` in
  Eq. (3); cross term renamed `Q`; midrank correlation `C^mid`; weak-factor correlation
  `kappa`; alignment `A` defined before Fig. 2.
- Plain-language leads for the decomposition and processor sections (R4.4); processor
  attribution worded as dispatch-level, not mechanism-level (R3.2).
- Appendix A: derivations of Eqs. (3)-(7) with their assumptions (R4.2).
- Big Five 19,718 versus 19,719 explained (R3.6); dataset versus article roles of the WSS
  references; DOIs added for five references; x86-simd-sort commit in its reference (R3.5).
- Figs. 2-4 redrawn at text width with 8 pt text and one colour per ranking
  (`figures/build_revision_figures.py`, same stored data) (R2).
- Disclosure: AI use in this revision; human-verification statement left for the authors (R3.4).
- R40 in Sect. 6: one paragraph and Table `tab:r40` (`tables/build_r40_table.py` builds
  `r40_table.tex` from `evidence/R40_EXT/r40_points.csv`; compact version of the run's table).
  Limitations sentence rewritten. Evidence copies and hashes in `evidence/R40_EXT/`.
- Big Five: the dropped record has all 50 answers missing (checked on a mirror of the
  source file: 19,719 rows, 19,718 complete).
- Constant 3.581: origin stated from the companion repository (5x5 grid, Nelder-Mead,
  mean squared log-ratio of realized to nominal level at 0.01).
- Shortened to fit: redundant sentences in Sects. 3, 5, 6 and 10; Fig. 1 at 0.86 text width
  (smallest label 6.1 pt). Floats placed `[!tbp]` instead of `[H]`. The build is 17 pages.

## Proofreading and visual abstract asset, 14 October 2026

- Proofread the introduction, related work and limitations for flow; numbers, citations and claims
  are unchanged.
- Added a standalone visual abstract (`figures/fig_visual_abstract.pdf`, editable source
  `figures/fig_visual_abstract.svg`) for presentations and outreach. It is not embedded in the
  submission manuscript: at LNCS text width its labels fall below Springer's 6 pt figure-text
  minimum, and placing it before the abstract disrupts the proceedings paper structure.
  The manuscript retains its original figure numbering and stays at 15 pages.

## Presentation revision after the AAMLAD fit assessment, 13 October 2026

- Retitled the paper around rank-based component selection after null recalibration.
  Rewrote the abstract and introduction around ranking, representation construction,
  and component decisions. The absence of downstream predictive evaluation stays explicit.
- Placed the controlled processor-dispatch explanation after power, parallel analysis,
  and both questionnaires. The experimental designs, exact equations, numerical result
  paragraphs, positive power cases, and causal-attribution limitations were preserved.
- Added a complete-data, nonconstant-column example using
  `scipy.stats.rankdata(X, axis=0, method='average')`, and a compact table of null,
  order-reversing item-recoding, and joint-row-reordering checks. Missing-value and
  constant-feature policies, unknown true factor counts, and discrete-data caveats remain.
- Updated availability for the separate supplemental source archive with retained revision
  records, raw spectra, executed cloud notebooks, source mapping and hashes. The small
  `evidence/` directory remains byte-identical; no permanent public archive is claimed.
- Updated the repository README and claims notes, including retiring broad claims that
  no threshold adjustment can restore the level, and distinguishing midranks from the
  attenuated randomized statistic. No scientific computation or test execution was added.

## Initial conference adaptation

- Reorganized the 39-page APA draft into a compact LNCS article about reliable rank
  preprocessing, PCA/component selection, and two real questionnaire applications.
  No downstream classifier or predictive performance claim was added.
- Retained the exact rank-matrix decomposition, R36 one-host intervention, R37–R38
  recalibration and sign-dependent power, R39 parallel analysis, Big Five, and WSS-SF.
  Omitted extensive appendices, secondary criteria plots, full registry table, and raw-only
  post hoc diagnostic counts. Existing vector plots and numerical summaries were reused.
- Replaced the old broad threshold claim: recalibration can control Type I error but
  does not recover the intended statistic or guarantee its power/component-selection behavior.
  Both same-sign power gains and mixed-sign losses are described.
- Distinguished the observational registry from new one-host causal dispatch interventions.
  Sorting attribution remains tied to deterministic probes and the dispatch-wide limitation.
- Corrected `S ≈ I` under the null to `S + diag(P) ≈ I`; stated exact diagonal attenuation,
  corrected terminology for entries of P, and corrected the rounded trend range to 0.37–0.53.
  Formula for unequal tie shares and Rayleigh gap retained; finite-permutation retention
  bands now explicitly assume no equal statistic values, with discreteness conservatism noted.
- Separated binary McNemar comparisons, paired mean errors, and component-count sign tests.
  Kept non-external preregistration, pilot overlap, a changed pipeline check, unsuccessful
  hypotheses, and language-model audit limitations visible.
- Real-data component differences are not called errors against an unknown true count.
  GitHub pattern counts are neither an analysis census nor a harm estimate.
- Omitted all previous author names and affiliation by explicit user instruction because
  the author group has changed. Both PDF builds are anonymous. No new author list,
  corresponding email/ORCID/funding metadata was invented.
- Expanded AI disclosure to include the current Codex/OpenAI contribution. Included the
  interests declaration for the changed author group after the owner's explicit confirmation
  on 13 October that there are no competing interests. Funding and ethics clearance are not invented.
- Added 44 byte-identical summary/provenance evidence files with SHA-256 and source mapping;
  openly identified the absence of full raw-run archives from this local submission subset.
- Independent QA checked principal summary claims and all 14 rendered pages. Its caption
  correction for the four category/sample-size panels of the parallel-analysis figure was applied.

The old main, review-addendum, and journal-brm sources and PDFs were not rewritten.
Changes are on `codex/aamlad-2026`; no push or submission was performed.
