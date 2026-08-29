# Reproducing the paper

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

Open `notebooks/REPRODUCE_TIES.ipynb`, set `REPO_URL` if you are on a fresh Colab session,
choose `MODE`, run all.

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
