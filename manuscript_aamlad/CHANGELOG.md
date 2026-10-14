# Changes from journal-brm @9f291a1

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
