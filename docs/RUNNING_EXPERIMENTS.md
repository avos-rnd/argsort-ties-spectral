# Running the experiments

This document retains the historical baseline operations. For the current AAMLAD archive,
R28/R36–R39 source inputs and notebook setup, start with [REPRODUCING.md](REPRODUCING.md)
and [AAMLAD_ARTIFACTS.md](AAMLAD_ARTIFACTS.md). The October bootstrap edits were checked
statically; the old execution record is not evidence that the revised setup was rerun.

Operational instructions for whoever executes the runs. [`REPRODUCING.md`](REPRODUCING.md) says
*what* can be reproduced; this document says *how*, in order, with the traps that have actually
bitten us.

> **Historical reference execution.** The baseline notebook was executed end-to-end in `PAPER` mode on
> an AVX2 host. Its executed copy, manifest, logs and generated tables are stored in
> `data/TIES_AVX2_i5_12600KF/`. A new platform is still a new experimental condition: keep the
> real seeds and retain its platform registry row.

**The platform is part of the experiment.** This is not a portability caveat, it is the subject
of the paper. Everything runs on the **CPU by design**: the tie-breaking semantics of
`np.argsort` are what is being studied, and a GPU sort would substitute different ones.

---

## The ladder

| Step | Cost | What it buys |
|---|---|---|
| 0. `pytest` | seconds | the package imports and its contracts hold |
| 1. the five-line probe | seconds | the mechanism, on your machine, with no simulation |
| 2. figures + PDF | seconds | the paper rebuilds from the stored CSVs |
| 3. `MODE='PROBE'` | ~2 min | one platform-registry row at full volume |
| 4. `MODE='PAPER'` | 4–8 min | a complete run |

## Step 0 — the test suite

```bash
pip install -e ".[dev]"
pytest
```

The suite checks **contracts and directions, never magnitudes**. That distinction is the paper's
own: the measured inflation at the test geometry runs from about 1.25× on ARM to 2.7× on an
AVX-512 x86 host, so a test that pinned a factor would be a platform detector. What it does pin
is what is platform-independent: that `kind='stable'` equals `ordinal` **exactly**, that all four
variants agree on untied data, that the midrank control holds the level, and that the two
AVX-512 runs in `data/` agree on every shared column.

## Step 1 — the probe, on any machine, in five lines

```python
from tiespectra import stability_probe
for row in stability_probe([255, 256, 257]):
    print(row['w'], row['stability'])
```

No randomness is involved: both probe inputs are deterministic, which is what makes the 256/257
comparison a surgical observation rather than a statistical one. Its value is version- and
kernel-dependent: recorded x86 runs on NumPy 2.0.2 give 1.0, 1.0, 0.0, while the AVX2
i5-12600KF run on NumPy 2.5.2 gives 1.0, 1.0, 1.0. Compare against a registry row with the same
NumPy and sort kernel; the paper's boundary claim is based on the injected trend, not on this
stability diagnostic.

## Step 2 — figures and the PDF

```bash
python figures/make_figures.py      # -> manuscript/figures/*.pdf, from data/ only
make -C manuscript                  # -> manuscript/main.pdf
```

See [`FIGURES.md`](FIGURES.md) for the figure↔CSV map.

---

## Steps 3–4 — the runs

### The five runs that make the experiment

| # | Host | `SIMD_INTERVENTION` | `MODE` | Suggested output name |
|---|---|---|---|---|
| 1 | x86 **with AVX-512** | `'none'` | `PAPER` | `TIES_AVX512_NONE` |
| 2 | the same VM, **fresh kernel** | `'avx512'` | `PAPER` | `TIES_AVX512_OFF` |
| 3 | the same VM, **fresh kernel** | `'avx2'` | `PAPER` | `TIES_AVX2_OFF` |
| 4 | ARM (Apple silicon or Graviton) | `'none'` | `PAPER` | `TIES_ARM_3` |
| 5 | anything else you have | `'none'` | `PROBE` | `TIES_<arch>_<cpu>` |

Runs 1–3 back to back **on one machine** are what turns a correlation ("different machines give
different numbers") into an intervention ("we disabled a feature on one machine and the number
moved to the predicted place"). Doing them on three different VMs loses most of the value.

### Finding an AVX-512 host

Not guaranteed — cloud hardware varies. In our runs the AVX-512 host was a **GPU instance**
(Intel Xeon @ 2.20 GHz) while CPU-only instances gave AVX2. So on Colab: **select a GPU runtime
even though the experiment is CPU-only.** The GPU is not used; it is a proxy for the machine
type.

Check before anything else, in a scratch cell:

```python
import numpy as np, platform
from numpy._core._multiarray_umath import __cpu_features__ as C
print(platform.processor())
print('AVX512F', C.get('AVX512F'), '| AVX512_SKX', C.get('AVX512_SKX'), '| AVX2', C.get('AVX2'))
```

If `AVX512F` is `False`, this VM cannot serve runs 1–3. Recycle the runtime and check again.
**Then restart the kernel** — the notebook's first cell asserts that NumPy has not been imported
yet, and your scratch cell just imported it.

### The intervention switch

Cell 1 sets `NPY_DISABLE_CPU_FEATURES` **before** NumPy is imported, because that is the only
moment NumPy reads it.

```
SIMD_INTERVENTION = 'none'      # 'none' | 'avx512' | 'avx2'
```

* `'none'` — the machine as it comes.
* `'avx512'` — disable the AVX-512 family. On an AVX-512 host this should reproduce the AVX2
  regime.
* `'avx2'` — disable AVX-512 and AVX2 both. A third regime; its value is **not known** and this
  is the new measurement.

**Restart the kernel between configurations.** Not "re-run the cell": NumPy reads the variable
once, at import.

Do not expect an exception to protect you. NumPy raises only when asked to disable a *baseline*
feature of its build; naming a feature the CPU does not have merely emits an `ImportWarning`,
which Python hides by default. The cell therefore verifies the intervention against NumPy's
dispatch table and asserts on it:

```
SIMD intervention: avx512 -> disabling AVX512F,AVX512CD,...
effective SIMD dispatch: {'AVX2': True, 'AVX512F': False, ...}
```

The second line is the evidence. It is recorded in the platform registry row along with the
derived kernel group.

### Recorded expectations

| Configuration | `fpr_w257` |
|---|---|
| `'none'` on an AVX-512 host | **0.13545** |
| `'avx512'` (AVX-512 disabled) | **0.23110** — the AVX2 regime |
| `'avx2'` (both disabled) | a third regime, **value unknown** |
| ARM (no SIMD argsort is dispatched at all) | **0.73910** |

The first two agreeing to the last digit would be a strong result: it shows the coordinate is
the *kernel*, not the machine. Disagreement is also a result — send it, do not hide it.

### Settings

```
MODE = 'PAPER'                 # or 'PROBE' for a platform row only
SEED = 20260815                # do not change
OUTPUT_DIR_OVERRIDE, MIRROR_TO_DRIVE, AUTO_DOWNLOAD_ZIP = None, True, False
ASK_GITHUB_TOKEN = False       # an interactive token prompt silently hangs a Run All
```

On ARM this is a local kernel, so `MIRROR_TO_DRIVE = False` and the artifacts are simply written
into `results/`.

### Under the Colab extension for VS Code

The notebook detects Colab with `import google.colab`, and under the VS Code extension the kernel
*is* a Colab runtime — so `IS_COLAB` is `True`, but `google.colab.files.download()` needs the
Colab web frontend's JavaScript bridge, which VS Code does not provide. Best case it raises and
is caught; worst case it hangs in the **last** cell, after the whole run.

Hence `AUTO_DOWNLOAD_ZIP = False` and `MIRROR_TO_DRIVE = True`. Mount Drive **by hand, before
`Run All`** — `drive.mount` prints an interactive authorisation link, and inside a `Run All` that
stalls the run silently.

### Getting the repository onto the VM

The repository is private at
[avos-rnd/argsort-ties-spectral](https://github.com/avos-rnd/argsort-ties-spectral).
For reviewer setup, extract the complete archive and use its local `repository/` directory;
private GitHub access is not required. The current notebook finds that local source, or uses
an explicit `RCCADS_REPO_ROOT`. Optional `RCCADS_REPO_URL` and `RCCADS_REPO_REF` request an
authenticated clone through the user's existing Git setup, without embedding credentials
in a notebook cell or URL. See [REPRODUCING.md](REPRODUCING.md).

Earlier execution records retain the deliberate `OWNER` placeholder and original Colab
bootstrap. Those historical records are preserved; the current source bootstrap has no
default owner or private-clone assumption.

---

## What runs, in order

| Section | What it measures | Written to |
|---|---|---|
| R0 | Tracy–Widom law against two published anchors | manifest |
| R11 | Level of each variant against the number of levels L | `tie_levels.csv` |
| R13 | Failure map over (K, w) on binary data — **contains the hard gate** | `tie_map.csv` |
| R15 | The kernel probe: the 256/257 discontinuity | `sort_probe.csv`, `sort_probe_fpr.csv` |
| R22 | Rank exactness of `kind='stable'` vs ordinal; spread across dtypes at w = 257 | scorecard |
| R23 | The second statistic: mean absolute rank correlation | `second_statistic.csv` |
| RA | The platform registry row for this host | `platforms/*.csv` |
| RG | GitHub code-search replication (skipped without a token) | `github_idiom.csv` |
| RL | Big Five Likert data under a permutation null | `likert_big5.csv` |
| RL2 | The decomposition behind the sign reversal on the Big Five windows (same stream as RL; **contains the second hard gate**, RL2.1) | `likert_big5_decomp.csv`, `likert_big5_ingredients.csv`, `likert_big5_null.csv`, `likert_big5_windows.csv` |
| trend | Direct measurement of the index trend, 1/L | `trend_random.csv` |

`PROBE` mode runs R11 (L = 2, 3, 4), R15 and the registry row only. R13 and RL stay
`not checked` — that is by design for a probe, not a failure.

## Acceptance

**One hard gate: the midrank control (R13.2, max |FPR − α| over the whole map).** It is
platform-independent by construction, so its failure means the code is broken, not that the
machine is unusual.

Almost everything else is `REFERENCE` **on purpose**: the quantities are platform-dependent, and
a `MATCH`/`MISMATCH` verdict on them would only be meaningful together with a platform label.
That is why the platform registry row is itself a claim.

## Sending results back

The **whole run directory**. `manifest.json` and the `platforms/*.csv` row carry the CPU model,
the SIMD flags, the intervention that was requested, the dispatch flags that actually took
effect, and the derived kernel group. A number from this repository without that row is not
interpretable.

## Adding your machine

If you only want to contribute a platform row: `MODE = 'PROBE'`, run all, about two minutes.
See [`../CONTRIBUTING.md`](../CONTRIBUTING.md).

---

## Traps we have already hit

| Symptom | Cause | Fix |
|---|---|---|
| `assert 'numpy' not in sys.modules` | changed `SIMD_INTERVENTION` without restarting, or ran a scratch cell that imported NumPy | restart the kernel |
| `AVX-512 is still dispatched` | kernel not restarted, or the VM has no AVX-512 | check `__cpu_features__`, recycle the runtime |
| Run stalls at the start | `drive.mount` waiting for authorisation | mount by hand before `Run All` |
| Run stalls at the very end | `files.download` without a web frontend | `AUTO_DOWNLOAD_ZIP = False` |
| Run stalls in the GitHub section | interactive token prompt | `ASK_GITHUB_TOKEN = False` |
| Numbers differ from the table above | possibly a new kernel — check the registry row first | send it; that is the experiment |
| ARM stability is not 0 or 1 but ~3/w | correct: ARM dispatches no SIMD argsort, so tie order is at chance | nothing to fix |
