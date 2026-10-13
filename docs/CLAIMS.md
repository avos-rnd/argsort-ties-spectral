# What is claimed, at what strength

The current AAMLAD-2026 version is `manuscript_aamlad/main.tex`. It foregrounds representation
construction, calibrated power and component selection, and the two questionnaires, then uses
processor-dispatch interventions to explain differences in magnitude. It evaluates neither
downstream prediction nor a new learning algorithm. The source/evidence package is local;
the manuscript states what is available and what is outside its summary evidence subset.

## Reproducible to the last reported digit on every platform tested

*Scope of the word "bitwise":* what agrees bitwise are the realized **levels**, which are counts.
The λ_max values behind them agree to one unit in the last place, not bit for bit, because
summation order in the Gram product depends on the BLAS — a different mechanism, and one that
moves no reported rate.

* The failure class: a deterministic, column-common tie-breaking pattern injects a spurious
  common factor, and the spectral test fires on pure noise.
* The bitonic regime, w ≤ 256 on x86: realized level 1.0000 on binary data at w = 200–256 for K ≥ 10, and 0.71–0.99 at the smallest geometries (K = 5, w ≤ 100).
* The one-element jump in the recorded NumPy 2.0.2 x86 runs: tie-break stability 1.000 → 0.000
  between w = 256 and w = 257, measured on deterministic inputs with no randomness. This
  diagnostic is version-dependent: the AVX2 i5-12600KF run on NumPy 2.5.2 remains at 1.000,
  while the injected-trend discontinuity underlying the paper's boundary claim remains.
* Midranks and independent randomised tie-breaking hold the nominal level in the original scans,
  and their rejection counts agree bitwise across architectures and library versions. Only
  midranks compute the usual Spearman statistic; randomised ranks attenuate correlations.
* The entire deterministic `ordinal` curve — including the values 0.838 at L = 4 and 0.0243 at
  L = 8 — identical across platforms *and* across NumPy/SciPy versions.

## Reproducible with a platform label

* The magnitude of the residual failure above w = 256: 0.23110 on AVX2 hosts and 0.73910 on ARM,
  each identical to the last digit across three separate sessions (NumPy 2.0.2, 2.1.3 and 2.5.2 on AVX2); 0.13545 on
  two flagged AVX-512 hosts with different processors and NumPy versions (Xeon at 2.20 GHz with
  NumPy 2.0.2; Xeon at 2.00 GHz with NumPy 2.1.3, `data/TIES_AVX512_2/`), and in an earlier partial
  session whose four probe tables are shipped as `data/TIES_AVX512_PRIOR/` and whose CPU flags
  were not recorded.
* The 16-cell failure map at w = 400, which differs between kernels cell by cell and matches
  bitwise within a kernel.

## Causal on a single machine (journal version, R36)

* Switching NumPy's processor dispatch with `NPY_DISABLE_CPU_FEATURES` in a fresh process moves one
  machine between the three groups while processor, OS, library versions, data and seeds stay
  fixed. AVX2 desktop (i5-12600KF, NumPy 2.5.2): disabling AVX2 moves all 11 recorded quantities to
  the ARM values, each to its last stored digit; disabling AVX-512, which it lacks, moves none.
  AVX-512 server (Xeon at 2.00 GHz, NumPy 2.1.3; preregistered as R36, `data/SIMD_INTERVENTION_AVX512/`):
  disabling AVX-512 moves exactly the three quantities that separate the AVX-512 and AVX2 paths to
  the AVX2 values (2,709 → 4,622 rejections of 20,000 at w = 257) and leaves the other eight;
  disabling AVX2 as well moves all 11 to the scalar values (14,782).
* Scope: the switch acts on NumPy's processor dispatch as a whole. The attribution to the sort
  within it rests on the deterministic probe (the injected trend is an exact function of the
  permutation `argsort` returns) and on the data-type scan (8- and 16-bit keys, which never reach
  the vectorized sort, give the scalar rate on both x86 machines).

## Recalibration restores the Type I error rate, not the test (journal version, R37, R38)

* Thresholds recalibrated with the same ranking code hold the nominal rate for all four variants in
  all 32 checks (largest |z| = 1.63); a per-sample permutation test rejects 13 (idiom) and 11
  (midranks) of 1,000 null samples at 1 % (`data/R37_RECAL/`).
* Power of the recalibrated idiom depends on how the loadings align with the all-ones direction.
  One sign, binary, w = 200: more power for weak factors (5.8 % against 3.5 % at ρ = 0.03), much
  less for stronger ones (48 % against 85 % at ρ = 0.10), because the null distribution is more
  than three times wider (SD 0.187 against 0.059). Balanced signs, binary, w = 200: 0.4–0.8 % at
  every ρ from 0.02 to 0.15 while midranks rise to 99.7 %; seven-and-three signs: 1.1–3.3 %
  (`data/R38_ALIGN/`).
* The first-order response Δλ ≈ (1 − T/V)(A − 1)φ was formulated after R37; its sign predictions
  were preregistered and tested in R38, and the closed form was written during the R38 audit
  (agreement about 15 %).

## Parallel analysis and real questionnaires (journal version, R39)

* Normal reference (PA-A), no factor, binary, w = 200: the idiom retains a spurious component in
  all 400 samples, midranks in 5.0 %. The same-code permutation reference (PA-B) restores the
  spurious-retention rate for every variant (4.5–6.8 %), but with alternating signs on binary
  items at w = 200 the idiom recovers the true number of factors in 0–1.3 % of samples against
  78.5–100 % for midranks: the injected spike is the first eigenvalue of both the observed and the
  permuted matrices, and the sequential rule stops there (`data/R39_PA/`).
* Wisconsin Schizotypy Scales (60 true/false items, CC0): under the permutation null the idiom and
  ordinal ranks reject in 100 % of samples; with 200 respondents PA-A retains 5.98 components with
  midranks and 1.75 (keyed) or 1.99 (raw coding) with the idiom, whose count changes with the
  recoding of 18 reverse-keyed items in 32 % of samples (34 % in the independent sample). The
  idiom's leading eigenvalue (36.7 of 60, keyed) follows from the endorsement rates alone
  (predicted 36.5; `data/R39_PA/wss_item_stats.csv`).
* Big Five (50 items), PA-A at w = 200: the idiom retains more components than midranks in 273 of
  500 samples and fewer in 6.

## Explained, not merely observed

* The `ordinal` failure curve is reproduced parameter-free: measured index trend ≈ 1/L →
  equicorrelation 1/L² → spike 1 + (K−1)/L² → BBP detectability boundary L\* = 6.3 for the
  geometry used. Nothing is fitted.
* The difference between the two variants: the bitonic kernel dampens the injected trend to 0.85
  of the ideal at L = 2 but to only 0.37–0.52 at L ≥ 3, which is where the curves separate.
* The sign reversal on real data (inflation under the permutation null, deflation on the
  unpermuted windows) follows from an exact identity, `R = S + X + I` (`tiespectra.decomp`):
  attenuation removes a fixed fraction of the signal, `(T/V)(λ_mid − 1)`, the injection adds a
  fixed amount that does not grow with it. Measured on the same 2 000 Big Five windows (AVX2 x86,
  NumPy 2.1.3): T/V = 0.054, attenuation 0.282 against the predicted 0.284, off-diagonal injection
  +0.011, cross −0.001, Rayleigh gap 0.006 — the idiom's deficit of 0.266, exactly. One
  pre-registered expectation was refuted and is reported as such: the alignment (Σv)² is 1.59, not
  below 1, so the injection *offsets* rather than reinforces the deflation, and `ordinal` sits above
  the idiom on dependent windows (6.054 > 6.015 > randomised 6.005; midranks 6.280). On the scalar
  (ARM) kernel the same windows give 6.035 with an off-diagonal injection of +0.031 and a linear
  trend of −0.043: a displacement pattern shared across columns as strongly as `ordinal`'s without
  being monotone in the index (`TIES_ARM_3`).
* On real five-point questionnaire data under the permutation null, `ordinal` (= `pandas
  rank(method='first')`) rejects 98.5 % of windows at nominal 1 % (idiom 4.25 % on x86, randomised
  1.25 %, midranks 1.05 %).

## Not claimed

* Any point value of the unstable regime without naming the kernel it was measured on.
* That the jitter implementation of randomised tie-breaking is collision-free. With a jitter of
  scale 1e-6 on integer levels, two draws can land within the float64 resolution of the level
  (probability about 1e-9 per pair); one such exact tie occurred in one of the 2 000 Big Five
  windows and was broken differently by the two kernels (that window's λ_max moved by 1.3e-4, the
  mean by 6e-8). Every other randomised quantity agrees across architectures to 1e-14.
* That the effect is confined to spectral statistics. A second statistic — the mean absolute
  pairwise rank correlation — is measured by the current notebook (`second_statistic.csv`); the
  general claim about *any* such statistic is argued, not exhaustively measured.
* That library version is irrelevant for the idiom. Architecture and version are confounded in
  the ARM rows; for the *deterministic* paths the question is closed by invariance across the
  joint change, and for the idiom we claim only that microarchitecture is demonstrably
  *sufficient*, having been observed within one library version (and, in the journal version,
  switched on a single machine by the dispatch interventions of R36). Note also that the AVX2 argsort
  path exists only from NumPy 2.0, so the intermediate regime is a property of 2.x.
* That the AVX2 group is an Intel artefact: the revision run on an AMD EPYC 7B12 (Zen 2, NumPy
  2.1.3) agrees with the Intel AVX2 rows on every shared column of every table. An ARM server part
  remains untested.
* A calibration for tied data. Neither this paper nor the companion one offers one. The journal
  version measures what recalibration with the same ranking code does (it restores the Type I
  error rate and makes power depend on the signs of the loadings); the recommendation remains to
  not create the artefact in the first place.
* That the sixth Big Five component at w = 200 is spurious: midranks themselves are split between
  five and six components there; the claim is only that the ranking code decides it.
* That counting parallel analysis from the second eigenvalue is a remedy. It is a post hoc
  diagnostic showing that the factors are present in the spectrum.
* That the correspondence of the 18 reverse-keyed WSS items to the columns of the published file
  is stated in the sources; it was inferred from item labels.
* Preregistration by an external registry. The designs R36–R39 were committed to version control
  before each run (timestamps from the authors' machine), and the pre-run reviews and post-run
  audits were done by separate instances of the same language model.

## A retired formulation

An earlier version of this work said the magnitude of the unstable regime was "not reproducible".
That was wrong in an interesting direction: after the platform registry recorded CPU flags, the
same quantity turned out to be bitwise reproducible *within* a SIMD kernel. The claim was
therefore strengthened rather than weakened, and the earlier wording is retired.
