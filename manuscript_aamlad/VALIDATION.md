# Local validation, 13 October 2026

- Both anonymous builds completed with pdflatex/BibTeX. Each PDF contains 14 pages,
  including the references, using the supplied Springer LNCS class and bibliography style.
- No undefined citations/references or overfull boxes remain in either final log.
  One underfull vertical box and an amsmath warning about the class's vector accent remain;
  they do not indicate missing content or clipped text in the inspected pages.
- All 14 pages of the candidate PDF were rendered and inspected by the independent QA
  agent. Detailed inspection included pages 1, 6, 8, 9, and 11; the authoring agent also
  inspected final pages 1, 9, and 11 after correcting the parallel-analysis figure caption.
- Principal null, R37/R38 power, Big Five decomposition, and WSS claims were checked against
  existing stored CSV summaries. The new paper distinguishes observational registry data
  from dispatch interventions, finite-permutation error control from power, and real-data
  component differences from unknown ground-truth factor counts.
- The 44 copied summary/provenance files passed SHA-256 verification. No summaries were
  edited. Complete raw spectra and executed notebooks are retained in the umbrella project
  but are not included in this evidence subset.
- Previous manuscript-author names and affiliation are absent from the new TeX and PDF.
  Both builds show Anonymous Authors, as requested after the author-group change.
- This validation used file reading, static inspection, copying/hashing, and document
  compilation/rendering only. No scientific simulation, pytest run, or new local numerical
  experiment was performed.

Before submission, the final author group must review and approve the manuscript,
confirm its interests statement, and supply any required names/contact/funding metadata
to the submission system. The archive link, complete raw-run deposit, and final venue
metadata remain packaging tasks; the paper states the current evidence limitation.
