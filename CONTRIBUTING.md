# Contributing

The most useful contribution to this repository is **one row of data from a machine we have not
tested.**

## Why a platform row is the ask

The paper's sharpest claim is that the magnitude of the failure above array length 256 is a
deterministic function of the host's SIMD sort kernel — bitwise reproducible within a kernel,
about 25 standard errors apart between kernels. That claim is exactly as strong as the set of
kernels behind it, which is currently three (AVX-512, AVX2, ARM-without-SIMD-argsort) across
eight runs.

Rows we would particularly like:

* a **second flagged AVX-512** host — our AVX-512 evidence is one run with recorded CPU flags
  plus one earlier run classified by its numbers (`data/TIES_AVX512_PRIOR/`);
* **AMD Zen** of any generation — a different AVX2 implementation entirely;
* **ARM server** parts (Graviton, Ampere) as against Apple silicon;
* anything where NumPy's vendored `x86-simd-sort` is **not** used: a conda build, a distribution
  package, an older NumPy, a `NPY_DISABLE_CPU_FEATURES` build.

## How to send one

```bash
git clone <this repository> && cd argsort-ties-spectral
pip install -e ".[dev]"
pytest                                    # seconds; confirms the package works here
```

Then open `notebooks/REPRODUCE_TIES.ipynb`, set `MODE = 'PROBE'`, and run all. That takes about
two minutes and measures at full volume — a probe is a reduced *scope*, not a reduced *sample
size*, so its numbers are directly comparable with ours.

The run writes one row into `platform_registry.csv` with architecture, CPU model, the SIMD
dispatch flags that actually took effect, library versions and the key measurements. Send:

* `platform_registry.csv` — the row itself;
* `manifest.json` — versions, seed, timings;
* `run_log.txt` — everything the run printed.

Do not send only the row. Without the manifest the numbers have no provenance, and by this
project's rules a number that cannot be traced to an artifact does not get used.

## What we do with it

The row goes into `data/platforms/`, and figure 5 picks it up automatically — that figure reads
every CSV in the directory. If your row lands in an existing kernel group and matches it to the
last digit, it strengthens the determinism claim. If it does not match, that is more interesting
and we will say so: a fourth regime, or a within-kernel disagreement, would change what the
paper claims.

## Reporting a problem

Please include the run directory. If a number in the manuscript and a number in a CSV disagree,
the CSV wins and it is a bug on our side.

For the code itself: `pytest` must pass, and new behaviour needs a test that fails without it.
Note the house rule the suite follows — tests assert **contracts and directions, never
magnitudes**. Magnitudes here are platform-dependent, which is the paper's subject, so a test
that pins one is a platform detector rather than a test.

## Anonymity

This work is under double-blind review. Please do not add author names, affiliations, funding
acknowledgements or institutional identifiers to anything in this repository, and avoid
attaching the repository to a public identity until review concludes.

## Licence

Contributions are accepted under Apache-2.0, the licence of this repository.
