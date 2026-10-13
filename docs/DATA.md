# Data dictionary and provenance

For the AAMLAD manuscript, use [`AAMLAD_ARTIFACTS.md`](AAMLAD_ARTIFACTS.md) and
`../manuscript/evidence/SOURCES.md` in the extracted archive (`manuscript_aamlad/evidence/SOURCES.md` in the source checkout) as the current source map. Stored summary
evidence is in `../manuscript/evidence/` in the extracted archive; the complete reviewer archive also
contains raw spectra, per-window tables, and executed records under `fullruns/`.
The original private repository alone does not contain all those run records.
The run each number comes from matters as much as the number, because several
claims concern reproducibility across machines.

The current version includes the R36 same-host SIMD intervention, R37
recalibration, R38 mixed-sign loadings, and R39 parallel analysis on simulated
and real data. The registry has nine stored runs, including the R36 AVX-512
probe. R39's paired Big Five component-count comparisons require its raw
`r39B_big5_w200.npz` and `r39B_big5_w400.npz`, rather than summary means alone.

The R38 calibration arrays are byte-identical to R37 calibration arrays. A
reviewer archive may store the R37 copies once and record R38 aliases in its
source manifest. Such deduplication changes no numbers. Public questionnaire
inputs are fetched by the source notebooks; manifests record their source URLs
and SHA-256. The archive supplies saved derived spectra and tables, not a new
redistribution of participant-level questionnaire files.

## Historical release below

The remaining dictionary describes the earlier release and keeps its original
cross-platform comparisons. Where it says eight registry rows or one flagged
AVX-512 session, that describes the earlier release; the current AAMLAD map
above additionally includes R36–R39.

## Runs

| Directory | Platform | Sort kernel | Notes |
|---|---|---|---|
| `TIES_X86/` | linux x86, Colab | AVX2 (inferred: predates the flag columns; its w = 257 level matches the flagged AVX2 host exactly) | first full run, 2026-08-16 |
| `TIES_X86_2/` | linux x86, Colab | AVX2 | replication; bitwise identical to `TIES_X86` on shared columns |
| `TIES_AVX512/` | linux x86, Colab GPU host | **AVX-512** | the row that closed the kernel hypothesis; also carries `trend_random.csv` |
| `TIES_ARM/` | macOS ARM (Apple M1 Pro) | scalar (no SIMD dispatch) | numpy 2.2.6 / scipy 1.18.0 |
| `TIES_ARM_2/` | macOS ARM | scalar | replication; identical to `TIES_ARM` on shared columns (this run added the `ordinal` and threshold columns) |
| `TIES_AVX512_PRIOR/` | linux x86, Colab A100 host | **AVX-512**, by its numbers only | not a run of this notebook: the four tie/sort probe tables of an earlier calibration session, before the two papers were split and before the platform registry existed. Carries `provenance.json` |
| `TIES_X86_3/` | linux x86, Colab (**AMD EPYC 7B12**, the first AMD host) | AVX2 (`avx512f=False`, recorded) | the revision run, 2026-09-09: numpy 2.1.3 / scipy 1.16.3, executed through the Colab CLI; adds the RL2 decomposition tables (`likert_big5_decomp.csv`, `likert_big5_ingredients.csv`, `likert_big5_null.csv`, `likert_big5_windows.csv`) and the x86 `pytest.txt` |
| `TIES_ARM_3/` | macOS ARM (Apple M1 Pro) | scalar | the revision run on ARM, 2026-09-09: numpy 2.2.6 / scipy 1.18.0; registry tables identical to `TIES_ARM_2` (map means to one ULP); adds the RL2 decomposition on the scalar kernel and the ARM `pytest.txt` |
| `platforms/` | — | — | one registry row per run, eight in total |
| `GITHUB_RG/` | — | — | the code-search counts and a sample of matches |

The GPU host was used **only** for its CPU: no computation in this repository runs on a GPU.

## What agrees bitwise with what

* `midranks`, `randomized` and `ordinal` columns of `tie_levels.csv` are identical across x86 and
  ARM, i.e. across different architectures *and* different NumPy/SciPy versions.
* Within a SIMD kernel the idiom's numbers are identical: 0.23110 on both AVX2 runs and 0.73910
  on both ARM runs, with the 16-cell map matching on the columns those runs share (later runs
  added a threshold column, and `tie_levels.csv` gained the `ordinal` column). The AVX-512 value
  0.13545 rests on the single flagged run shipped here; it is reproduced by an earlier,
  unflagged session whose four probe tables are shipped here as `TIES_AVX512_PRIOR/`.
* Across kernels they differ by about 25 standard errors. That difference is the paper's point.

### The earlier AVX-512 session

The AVX-512 claim rests on two sessions, and only one of them recorded CPU flags. The other is
`TIES_AVX512_PRIOR/`, a partial extract of four tables from an earlier calibration session run
from a different notebook, moved here so that the comparison can be audited from inside this
repository instead of across two. It is not one of the eight registry runs and has no registry row.

It is classified as AVX-512 **by its numbers, not by a flag** — which is weaker evidence, and is
labelled as such wherever it is used. What the numbers say: every column the two sessions share,
across all four tables, is exactly equal, including the discriminating value FPR(w = 257) =
0.13545, which the AVX2 kernel puts at 0.23110 — about 25 standard errors away. The later run
adds two columns (`ordinal` in `tie_levels.csv`, the threshold in `tie_map.csv`) that the earlier
one did not compute.

`tests/test_simulate_artifacts.py` asserts the shared-column equality, so the claim cannot rot
silently.

## A note on language

The run artifacts are kept **byte-for-byte** in the pre-release schema, which uses Russian column
names, and are translated on load by `tiespectra.artifacts`. Two consequences worth knowing
before you open a file by hand:

* **Column names and factor levels are covered.** Loading through `tiespectra.load` gives one
  English vocabulary regardless of which schema a file uses, and the test suite checks that no
  shipped table has an untranslated column.
* **Free text is not.** `run_log.txt` and the `what` column of `scorecard.csv` are the run's own
  prose and are left as they were written. Rewriting them after the fact would break the
  provenance chain this project is built on. `docs/CLAIMS.md` states every claim in English.

A fresh run of the current notebook writes the English schema directly.

## Schema

The shipped artifacts carry Russian column names from the pre-release pipeline and are kept
byte-for-byte. `tiespectra.artifacts` normalises them on load:

```python
from tiespectra import load, load_platform_registry
tie = load('data/TIES_X86_2', 'tie_levels')       # columns: levels, idiom, midranks, randomized, ordinal
reg = load_platform_registry('data/platforms')    # all eight rows, sorted by run stamp
```

Numbers were never touched; only labels.

## Tables

| File | Section | Contents |
|---|---|---|
| `tie_levels.csv` | R11 | realized level per number of discrete levels, one column per tie-breaking variant |
| `tie_map.csv` | R13 | `K`, `w`, `threshold`, `FPR idiom`, `FPR midranks`, and the mean λ_max of each |
| `sort_probe.csv` | R15 | `w`, `stability` (fraction of positions a fully tied array keeps), `rank_index_correlation` |
| `sort_probe_fpr.csv` | R15 | realized level of the idiom at w = 256 and w = 257 |
| `trend_random.csv` | R15 | measured index trend of the idiom and of ordinal ranks on random L-level inputs |
| `platform_registry.csv` | PLAT | one row: architecture, CPU model, `avx512f`, OS, library versions, key numbers — and, from the current notebook onward, `simd_intervention`, `npy_disabled_features`, the effective dispatch flags and a `kernel_group`. Only the three latest shipped rows (the i5-12600KF run, `x86_64_20260827_184645.csv`, and the revision runs `TIES_X86_3` and `TIES_ARM_3`) carry those columns; the two earliest also predate `cpu` and `avx512f`, and their kernel is inferred from the level matching an AVX2 host exactly |
| `sort_kind_dtype.csv` | R22 | `dtype`, `kind`, `w`, `FPR`, `mean lmax` — the documented `kind='stable'` path against the default, over float64/float32/int64/int32/int16/int8 at w = 257 |
| `second_statistic.csv` | R23 | `levels`, `mean |r| idiom`, `mean |r| midranks`, `ratio` |
| `run_log.txt`, `raw/pip_freeze.txt` | — | console log and full environment (AVX-512 run only) |
| `figures/ties_summary.png` | — | the run's own summary figure; manuscript figures are built separately |
| `GITHUB_RG/provenance.md` | RG | how the code-search counts were obtained; no token is stored |
| `likert_big5.csv` | RL | permutation-null level of both variants on real 5-point data, plus mean λ_max on unpermuted windows |
| `likert_big5_decomp.csv` | RL2 | one row per variant: mean λ_max on the unpermuted windows, deficit against midranks with its paired SE, the exact split on the leading midrank eigenvector (`signal attenuated (v'Sv)`, `cross (v'Xv)`, `injected (v'Iv)`, `Rayleigh bound`, `Rayleigh gap`), the index trend, and the permutation-null rate and mean of all four variants |
| `likert_big5_ingredients.csv` | RL2 | the window-level ingredients of the first-order prediction: tie share T/V (mean, min, max), predicted vs measured attenuation, alignment (Σv)² |
| `likert_big5_null.csv` | RL2 | permutation-null hits, rates and mean λ_max of the four variants |
| `likert_big5_windows.csv` | RL2 | one row per unpermuted window (2 000): every scalar of `tiespectra.decomp.decompose_window_block` |
| `github_idiom.csv` | RG | code-search counts with the query date and HTTP status |
| `github_idiom_samples.csv` | RG | up to 30 matching files per query, for manual inspection |
| `scorecard.csv` / `.json` | all | claim-by-claim verdicts of that run |
| `manifest.json` | all | parameters, seeds, library versions, timings |

## Two honest notes on the code-search counts

1. One of the four queries (`"argsort(argsort("`, the broadest) returned **HTTP 503** and is not
   counted. The three that succeeded returned 10 176, 3 408 and 2 756 files.
2. The counts depend on GitHub's indexing and on query semantics, so they are approximate. The
   sample file exists so that a reader can check that the matches are ranking code rather than
   another use of the same token.

## Registry rows without CPU flags

The two earliest registry rows predate the introduction of the `cpu` and `avx512f` columns and
have those fields missing. They are kept: dropping them would hide exactly the two runs whose
disagreement motivated adding the columns.
