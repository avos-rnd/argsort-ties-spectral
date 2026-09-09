# What is claimed, at what strength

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
* Both fixes: midranks and randomised tie-breaking hold the nominal level, and their numbers
  agree bitwise across architectures and library versions.
* The entire deterministic `ordinal` curve — including the values 0.838 at L = 4 and 0.0243 at
  L = 8 — identical across platforms *and* across NumPy/SciPy versions.

## Reproducible with a platform label

* The magnitude of the residual failure above w = 256: 0.23110 on AVX2 hosts and 0.73910 on ARM,
  each identical to the last digit across three separate sessions (NumPy 2.0.2, 2.1.3 and 2.5.2 on AVX2); 0.13545 on the one flagged
  AVX-512 host shipped here, reproduced by an earlier partial session whose four probe tables are
  shipped as `data/TIES_AVX512_PRIOR/` and whose CPU flags were not recorded.
* The 16-cell failure map at w = 400, which differs between kernels cell by cell and matches
  bitwise within a kernel.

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
  *sufficient*, having been observed within one library version. Note also that the AVX2 argsort
  path exists only from NumPy 2.0, so the intermediate regime is a property of 2.x.
* That the AVX2 group is an Intel artefact: the revision run on an AMD EPYC 7B12 (Zen 2, NumPy
  2.1.3) agrees with the Intel AVX2 rows on every shared column of every table. An ARM server part
  remains untested.
* A calibration for tied data. Neither this paper nor the companion one offers one; the
  recommendation is to not create the artefact in the first place.

## A retired formulation

An earlier version of this work said the magnitude of the unstable regime was "not reproducible".
That was wrong in an interesting direction: after the platform registry recorded CPU flags, the
same quantity turned out to be bitwise reproducible *within* a SIMD kernel. The claim was
therefore strengthened rather than weakened, and the earlier wording is retired.
