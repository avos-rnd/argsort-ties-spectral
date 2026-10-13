# Reproducing the AAMLAD paper

For this version, use the self-contained reviewer archive and the current map in
[AAMLAD_ARTIFACTS.md](AAMLAD_ARTIFACTS.md). Start from the extracted `repository/`
directory; reviewers do not need access to the private GitHub repository.
The archive adds the full R28/R36–R39 run records to the historical release.
`../manuscript/evidence/SOURCES.md` in the extracted archive (`manuscript_aamlad/evidence/SOURCES.md` in the source checkout) maps the summaries used by the paper.
The adaptation did not rerun these experiments.

The source notebook bootstrap finds the nearest parent with `src/tiespectra`,
uses that local source, and changes into the repository root so relative data
paths work when Jupyter starts in `notebooks/`. From another runtime directory,
set `RCCADS_REPO_ROOT` to the extracted `repository/` directory. Optional
`RCCADS_REPO_URL` and `RCCADS_REPO_REF` settings request an explicit accessible
clone; there is no default owner or private-clone assumption.

`notebooks/REPRODUCE_TIES.ipynb` covers the baseline experiments and R28
questionnaire decomposition. The same-host R36 intervention recipe is
`tools/simd_intervention.py`; it creates fresh subprocesses and records live
dispatch flags. `notebooks/RUN_R37_PAPER.ipynb`, `RUN_R38_PAPER.ipynb`, and
`RUN_R39_PAPER.ipynb` cover recalibration, mixed-sign loadings, and parallel
analysis. R38 defaults to saved R37 thresholds, summary and calibration arrays
under `fullruns/R37_PAPER_COLAB/R37_all_PAPER_20260930_133645/`; override them
with `R38_REF_R37_THR`, `R38_REF_R37_SUM`, and `R38_REF_R37_CAL` (the latter is a
format string with `{w}` and `{L}`). These file paths change setup only; they do
not change seeds, models, grids or statistical calculations.

Compile the AAMLAD PDF with `make -C ../manuscript` from the extracted archive's `repository/`
directory, or `make -C manuscript_aamlad` from a source checkout, using stored figure PDFs.
The three AAMLAD figure sources are documented in AAMLAD_ARTIFACTS.md;
`figures/make_figures.py` below redraws the earlier manuscript instead.

The private GitHub snapshot and asset plan are described in [GITHUB_RELEASE.md](GITHUB_RELEASE.md).
The complete reviewer archive adds retained run records beyond a Git clone; private GitHub
credentials are not a prerequisite for a reviewer who receives the archive.

Saved executed notebooks are records of the earlier experiments. A package
manifest discloses any removal of embedded download archives or personal paths.
No claim is made that the revised bootstrap has been executed. ARM R28 has
stored logs and per-window outputs but no surviving executed notebook in the
project's archive. Public questionnaire inputs are fetched from the source URLs
recorded in the manifests; the supplied raw spectra support the reported
per-sample comparisons without fetching those inputs again.


The local archive takes priority over optional clone settings. `RCCADS_REPO_REF`
is a branch or tag passed to `git clone --branch` only when a fresh clone is
needed. An invalid explicit `RCCADS_REPO_ROOT` fails clearly; an existing clone
destination is not silently reused for a requested URL/ref. To reuse a reviewed
checkout, point `RCCADS_REPO_ROOT` to it explicitly.


The notebooks preserve the original Colab output configuration (`/content/results`).
On another runtime, choose a writable `OUTPUT_DIR_OVERRIDE` or `RESULTS_ROOT` in
the configuration cell before running. This setup change does not alter the
scientific parameters; a staged merge must point to the stored part directories.

## Historical baseline reproduction instructions

The following commands and comparisons describe the earlier release. Use the
AAMLAD paths and additional notebooks above for the current submission.

## 1. The figures and the PDF (seconds)

```bash
pip install -r requirements.txt
python figures/make_figures.py                 # -> manuscript/figures/*.pdf
make -C manuscript                             # -> manuscript/main.pdf
```

Both steps are byte-deterministic: the figure script suppresses the PDF creation
timestamp and the Makefile pins `SOURCE_DATE_EPOCH`, so rebuilding from the same sources
reproduces the same bytes rather than a file that differs on every run.

Every figure is a view of a CSV already in `data/`. Nothing is re-simulated at figure time,
which matters here: the figures compare machines, and they must not be redrawn from whichever
machine happens to typeset the paper.

## 2. The mechanism, on your machine (seconds)

```python
from tiespectra import stability_probe
for row in stability_probe([200, 255, 256, 257, 400]):
    print(row['w'], row['stability'], round(row['rank_index_correlation'], 3))
```

The stability probe is version- and kernel-dependent. The recorded AVX2/AVX-512 runs on NumPy
2.0.2 show 1.0 up to 256 and 0.0 at 257, whereas the recorded AVX2 i5-12600KF run on NumPy 2.5.2
shows 1.0 at both lengths. Compare a new result with a registry row using the same NumPy and sort
kernel; treat this probe as a diagnostic, not as the paper's evidence. On ARM it is near zero at
both lengths — and the test still fails there, because what matters is that the injected pattern
is *common to all columns*, not that it preserves order.

## 3. The full run

Open `notebooks/REPRODUCE_TIES.ipynb` from the extracted repository, choose `MODE`,
and run all on the intended experimental platform. For a fresh Colab session,
extract the reviewer archive first and set `RCCADS_REPO_ROOT` if needed.

| MODE | Time | What it does |
|---|---|---|
| `SMOKE` | ~1–2 min | executes everything at low volume; do not trust the numbers |
| `PAPER` | 4–8 min | the note's numbers, 20 000 replicates per cell (measured: 225 s on ARM, 335 s on the AVX-512 host, 417 s on an AVX2 host) |
| `PROBE` | ~2 min | platform-dependent quantities only, at **full** volume: R11 at L = 2,3,4, the sort probe, the dtype/sort-kind sweep, the second statistic, and the registry row |

Everything is CPU-only by design. No GPU is needed and none is used.

### The SIMD intervention (three runs on ONE machine)

Comparing two machines shows that the failure magnitude differs; disabling a CPU feature on a
single machine shows that the magnitude is *caused* by it. The first cell of the notebook
carries the switch:

```python
SIMD_INTERVENTION = 'none'      # 'none' | 'avx512' | 'avx2'
```

`'avx512'` sets `NPY_DISABLE_CPU_FEATURES` to the whole AVX-512 family, `'avx2'` additionally
disables AVX2 and FMA3. Three mechanical points matter:

1. NumPy reads the variable **at import time**, so each configuration needs a **fresh kernel** —
   three separate `MODE='PROBE'` runs, about two minutes each.

For the full operational procedure -- the five runs, the SIMD intervention, artifact handling
and acceptance -- see [`RUNNING_EXPERIMENTS.md`](RUNNING_EXPERIMENTS.md).
2. NumPy does **not** raise when a non-baseline feature is disabled — it emits an
   `ImportWarning`, which Python hides by default. So the request is not self-verifying: the
   notebook checks NumPy's dispatch table directly (`__cpu_features__`) after the import and
   asserts that the feature really is gone. Only disabling a *baseline* feature raises.
3. The registry row records the requested `simd_intervention`, the `npy_disabled_features`
   string, the **effective** dispatch flags and a derived `kernel_group`, so the three rows are
   self-describing afterwards. Note that the `avx512f` column comes from `/proc/cpuinfo` and is
   a property of the hardware, unchanged by the intervention.
4. The variable disables every dispatched NumPy loop, not only `argsort`, and it does not touch
   OpenBLAS — so `eigvalsh` and `einsum` dispatch identically across the three runs, which is
   what makes them comparable.

On an AVX-512 host the expected sequence of realized levels at `w = 257` is
0.13545 → 0.23110 → a third, scalar value. On an AVX2 host the first two collapse into one and
only the scalar step is visible, which is a weaker but still valid version of the experiment.

### Adding a machine to the registry (the useful contribution)

Run `MODE = 'PROBE'`, then file the resulting `platform_registry.csv` under
`data/platforms/<arch>_<stamp>.csv`. One row records architecture, CPU model, the AVX-512 flag,
OS, NumPy/Python versions, tie-break stability at 256 and 257, the realized level at both
lengths, and the level at L = 2, 3, 4.

Rows from kernels not yet covered are the most valuable thing an outside reader can send.

### Reading the scorecard

Most rows are `REFERENCE` **by design**. The recorded values are x86 measurements, and on
another architecture a mismatch on the idiom rows is the *expected* result — it is the finding,
not a failure. Verdicts are therefore not issued on platform-dependent quantities.

The single hard gate is `R13.2`, the midrank control: midranks must hold the nominal level over
the whole map, on any platform. If that one fails, something is broken in the code or the
environment and no other number should be interpreted.

`RG` (the code search) is disabled by default and its row stays `not checked` unless a GitHub
token is supplied; the count has already been obtained externally and is quoted in the paper.

### If something does not match

1. Identify your sort kernel first: `tiespectra.sortprobe.cpu_model()` and `has_avx512()`.
2. Compare against a registry row with the *same* kernel, not against the paper's headline
   number.
3. If your kernel is new, that is a result — please send the row.
