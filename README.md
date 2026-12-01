# Position-based ranking can distort component selection despite null recalibration [PBT]

> **Для команды подачи:** начните с [SUBMISSION_HANDOFF.md](SUBMISSION_HANDOFF.md).
> Там указаны закреплённый приватный релиз, файлы для Meteor, проверка хешей и три
> оставшиеся задачи команды. [Метаданные для формы](submission/METADATA.txt) доступны в репозитории.

> **Current conference draft (13 October 2026):** the separate AAMLAD-2026 LNCS adaptation is
> [`manuscript_aamlad/main.pdf`](manuscript_aamlad/main.pdf), based on the latest `journal-brm`
> results R36–R39. The revised presentation foregrounds rank preprocessing, representation
> construction, sign-dependent power, and component selection on two questionnaires; processor
> dispatch explains differences in magnitude. Its source, anonymous alternate, summary evidence, and remaining submission
> metadata are described in [`manuscript_aamlad/README.md`](manuscript_aamlad/README.md).
> Earlier workshop and BRM manuscripts below are preserved as prior versions.

The repository is private at [avos-rnd/argsort-ties-spectral](https://github.com/avos-rnd/argsort-ties-spectral).
The uploaded private [release `aamlad-2026-review-20261013`](https://github.com/avos-rnd/argsort-ties-spectral/releases/tag/aamlad-2026-review-20261013)
pairs frozen source commit `2d199b73160a939596dec75f59f81f45ec505700` with the current PDF
and a complete reviewer archive; its five assets and checksums are described in
[`docs/GITHUB_RELEASE.md`](docs/GITHUB_RELEASE.md). The reviewer archive includes retained
full run records that are not all stored in Git. It can be supplied separately to reviewers.
No permanent public archive or completed AAMLAD submission is claimed.
`main` can advance for documentation while that release remains pinned to its source snapshot.

The vectorised ranking one-liner taught by tutorials is **exactly correct on continuous data**
and **silently destructive on tied data**: binary flags, Likert scales, rounded measurements.

```python
ranks = np.argsort(np.argsort(x))     # correct on continuous data, dangerous on ties
ranks = scipy.stats.rankdata(x)       # midranks: the one-line fix
```

For a complete, finite observations-by-features matrix with nonconstant columns, use
`scipy.stats.rankdata(X, axis=0, method='average')` before correlation. Handle missing values
and constant columns with an explicit policy. Average ranks compute the intended Spearman
statistic; independent random tie-breaking avoids a shared positional component but attenuates
correlations and does not compute that statistic.

The later R37–R39 experiments establish a separate point: recalibration with the same ranking
rule restores Type I error control, but may leave severe power and component-selection losses.
Same-sign designs can also show power gains. In mixed-sign binary simulations the recalibrated
idiom rejected 0.4–3.3% of samples where midranks reached 99.7%; parallel analysis recovered
the true factor count in at most 1.3% of the corresponding samples. Real-data counts are
pipeline differences, not errors against a known true count. No downstream prediction was evaluated.

| Original null scans, nominal **0.01** | `argsort` idiom | `pandas rank(method='first')` | midranks |
|---|---|---|---|
| binary (*L* = 2) | **1.000** (x86) / 0.645 (ARM) | **1.000** (both architectures) | 0.0100 |
| 4 levels | 0.095 (x86) / 0.015 (ARM) | **0.838** (both architectures) | 0.0097 |
| 8 levels | 0.0105 | **0.0243** (≈ +20 SE) | 0.0099 |
| real 5-point Likert, permutation null | 0.0425 (x86) / 0.0165 (ARM) | 0.985 | 0.0105 |

Synthetic rows use *K* = 10, *w* = 200 and 20 000 replicates per cell; the x86 idiom is
the recorded AVX-512 path. The Likert row uses 2 000 permutation-null windows.

<p align="center">
  <img src="docs/img/fig1_levels.png" width="82%" alt="Realized level against the number of discrete levels, for four tie-breaking variants on two architectures">
</p>

<p align="center"><sub>
The original null scans in one plot. Horizontal axis: how coarse the data are. Vertical: the realized
false-alarm rate against a nominal 0.01. Midranks and independent random tie-breaking (green)
remain near nominal at every tested coarseness and give <b>identical rejection counts across
recorded architectures</b>. The idiom (red / blue) changes the rate differently across recorded
sort paths. The <b>documented</b> ordinal variant (gold) fails
<b>hardest and furthest</b> — and identically everywhere, which is the uncomfortable part.
</sub></p>

> **Current version.** Read [`manuscript_aamlad/main.pdf`](manuscript_aamlad/main.pdf),
> then [`docs/REPRODUCING.md`](docs/REPRODUCING.md) and
> [`docs/AAMLAD_ARTIFACTS.md`](docs/AAMLAD_ARTIFACTS.md). The revised bootstrap was checked
> statically; no scientific rerun was performed during the October preparation.
> [`manuscript/main.pdf`](manuscript/main.pdf) and the executed baseline notebook in
> [`data/TIES_AVX2_i5_12600KF/`](data/TIES_AVX2_i5_12600KF/) are historical versions.

---

## 1. The problem

Ranking by sorting requires an answer to a question the mathematics never asks: **when two
values are equal, which one comes first?**

No API contract fixes the answer. It is decided by whichever sorting algorithm happens to run,
several layers below the analyst's code, and it depends on the length of the array and on the
CPU. On continuous data the question never arises — which is exactly why this failure stays
invisible: every test on clean synthetic data passes.

On tied data it arises constantly, and the answer is the same in every column, **because every
column is indexed by the same axis**. That shared, data-independent pattern is a common factor
the data do not contain. A statistic whose job is to detect common factors — the largest
eigenvalue of the correlation matrix — then fires on pure noise.

```
   column 1 ties → broken in position order  ─┐
   column 2 ties → broken in position order  ─┼─→ every column carries the same
   column 3 ties → broken in position order  ─┘   index trend → a spike in the spectrum
```

**Ranking changes the statistic as well as its null reference.** On binary noise the idiom drives the mean
λ<sub>max</sub> to **9.53** at *K* = 40 against a threshold of 2.15; midranks on the same data
give 1.97. Recalibrating against the idiom's own null controls false alarms, but does not restore
the midrank statistic, its invariances, or its component-selection behavior.

**And order-preservation is not the mechanism, only its extreme case.** On ARM, where no SIMD
`argsort` is dispatched at all and tie-break stability sits at chance level (≈ 3/*w*), the test
still fails at 0.645. What the injected pattern has to be is not *order-preserving* but *the
same in every column*.

## 2. The pipeline

```mermaid
flowchart LR
    A["Tied data<br/>w × K"] --> B{"How are<br/>ties broken?"}
    B -->|"argsort(argsort(x))<br/>unspecified"| C["shared index trend<br/>t ≈ 1/L"]
    B -->|"rank(method='first')<br/>specified, by position"| C2["shared index trend<br/>t ≈ 1/L"]
    B -->|"rankdata — midranks"| D["no trend"]
    B -->|"jitter, then rank"| D
    C --> E["equicorrelation ρ = t²"]
    C2 --> E
    E --> F["spike 1 + (K−1)ρ<br/>in the spectrum"]
    F --> G["λmax > threshold<br/>FALSE ALARM"]
    D --> H["λmax ~ null law<br/>level 0.01 ✓"]

    style G fill:#fdecea,stroke:#c62828,stroke-width:2px
    style H fill:#e8f4ea,stroke:#2e7d32,stroke-width:2px
```

The right-hand branch is not a story told after the fact: the trend *t* ≈ 1/*L* is **measured
directly** on random inputs, and the whole failure curve follows from it with **no fitted
parameter** (§5).

## 3. Datasets

| Data | Role | Size | Where |
|---|---|---|---|
| **Synthetic tied windows** | primary evidence — every rejection is a false alarm by construction | 20 000 windows per cell; *L* ∈ {2,3,4,6,8,16,64}; 4×4 geometry grid | generated |
| **Deterministic probe inputs** | the mechanism, with **no randomness at all** | all-zero array; alternating 1,0,1,0 | generated |
| **Open Psychometrics Big Five** | external validity on real questionnaire data | ~19 000 respondents × 50 five-point items; we use *K* = 20, *w* = 200 | downloaded at run time; not redistributed |
| **GitHub code search** | prevalence, for triage | 10 176 / 3 408 / 2 756 files (three queries, 2026-08-17) | [`data/GITHUB_RG/`](data/GITHUB_RG/) |
| **Platform registry** | recorded sort paths; supplemented by one-host interventions | 9 rows, 3 sort kernels, 2 architectures, 2 x86 vendors | [`data/platforms/`](data/platforms/) |

The Big Five null is built by **permutation**: permuting each column independently destroys the
dependence between items while preserving their real, skewed margins. The null is therefore
exact rather than assumed, and every rejection is a false alarm by construction.

## 4. The method

Four ways to turn a column into ranks, differing **only** in what they do with ties:

| Variant | Code | Ties are broken… |
|---|---|---|
| **idiom** | `np.argsort(np.argsort(x))` | …however the sort kernel happens to: unspecified, and in practice a function of array length and CPU |
| **midranks** | `scipy.stats.rankdata(x)` | …by averaging the tied group. The classical answer (Kendall 1945) |
| **randomized** | jitter, then the idiom | …at random, restoring the exact permutation null (Putter 1955) |
| **ordinal** | `rankdata(x, method='ordinal')` ≡ `pandas.rank(method='first')` ≡ `argsort(kind='stable')` | …strictly by position. Fully specified, fully deterministic |

Midranks compute Spearman correlation. Randomized ranks remove the common positional component
but attenuate correlations. **`ordinal` makes the decision specified rather than
absent — which turns out not to help.**

Each (*L*, variant) cell draws its own stream, so the four variants see statistically identical
data rather than identical draws. Every experiment carries the **midrank control** on the same
design: it is platform-independent by construction and is the paper's single hard gate.

<details>
<summary><b>One methodological trap that cost us a false result</b></summary>

The four variants must traverse *identical numerical paths* apart from the ranking itself. They
did not, at first: `rankdata` returns a non-contiguous array while `argsort` returns a
contiguous one, and `einsum(optimize=True)` contracts the two in different orders — so the
variants disagreed in the last bit for a reason having nothing to do with ties. Forcing
contiguity before the Gram product removes it. Afterwards `kind='stable'` and `ordinal` agree
**exactly**, which is the identity the paper's central twist relies on.
</details>

## 5. Results

### 5.1 The mechanism goes down to a hard-coded constant

On x86, NumPy delegates `argsort` to Intel's vendored `x86-simd-sort`. Both versions used here
(2.0.2 and 2.2.6) vendor the same submodule commit `9a1b616d`, whose
`src/xss-common-argsort.h` tests `right + 1 - left <= 256` at **line 487** and sends shorter
partitions to a bitonic network — while the comment two lines above still says *"arrays
<= 64"*. The constant moved and the prose did not.

That predicts a discontinuity between array lengths **256 and 257** — one element, not a round
number. Confirmed on deterministic inputs with no randomness at all:

| *w* | injected trend (the invariant) | realized level |
|---|---|---|
| 255 | +0.377 | — (not measured) |
| **256** | **+0.369** | **1.0000** |
| **257** | **−0.015** | **0.1354** or **0.2311**, by host |
| 400 | −0.004 | — |

The *trend* — the correlation between the idiom's ranks of an alternating `1,0,1,0…` pattern and
the position index — is what the mechanism runs on, and it collapses at 257 on every x86 run we
have. Tie-break *stability* on a fully tied array is a different quantity: it also collapsed on
NumPy 2.0.2, but on 2.5.2 it stays at 1.000 while the level is unchanged at 0.2311. An all-equal
array is a degenerate input on which a kernel may take an early exit, so we treat it as a
diagnostic of which kernel ran, not as the invariant.

<p align="center">
  <img src="docs/img/fig2_mechanism.png" width="62%" alt="Tie-break stability against array length, with the hard-coded 256 marked">
</p>

<p align="center"><sub>
The prediction and its confirmation on the fully tied probe: the dotted line is the literal found
in the vendored sources, and the collapse happens across <b>one element</b>. ARM (blue) never
preserves order at any length — and still fails, which is why order-preservation is the extreme
case and not the mechanism. This probe is version-dependent, so the paper keeps it in an appendix
and carries the levels either side of the boundary in the intervention figure below.
</sub></p>

<p align="center">
  <img src="docs/img/fig3_map.png" width="94%" alt="Realized level and signal strength over a grid of window geometries, idiom against the midrank control band">
</p>

<p align="center"><sub>
One cell is not a result. Over a 4×4 grid of geometries on binary noise the idiom saturates at
1.000 in 9 of 16 cells, while the midrank control on the <b>same data</b> never leaves the shaded
band, 0.0080–0.0117. <b>(b)</b> is the part a level cannot show: below the kernel threshold the
statistic climbs from 1.1 to <b>4.4 times its own critical value</b>, growing in both <i>K</i>
and <i>w</i>; above the threshold it collapses almost onto the control. The shaded column is
<i>w</i> = 400, which sits in the other sort regime.
</sub></p>

### 5.2 The residual irreproducibility is attributable, not random

Above the threshold length the magnitude did not reproduce between two x86 instances with
identical OS and NumPy. After recording the CPU's SIMD flags:

| Sort path | Runs | FPR at *w* = 257 |
|---|---|---|
| AVX-512 (`avx512f = True`) | 2 flagged hosts; an earlier unflagged probe also agrees | **0.13545** |
| AVX2 (`avx512f = False`) | 4 runs, including AMD EPYC and an i5-12600KF on NumPy 2.5.2 | **0.23110**, to the last reported digit |
| ARM / no SIMD argsort | 3 runs on the same Apple M1 Pro | **0.73910**, to the last reported digit |

Two regimes about **25 standard errors apart**, on identical code, data and seeds, indexed by a
hardware coordinate no conventional environment record captures. The ARM rows are the **negative
control**: no discontinuity at 256/257 at all (0.7388 vs 0.7391), because no vendored SIMD
`argsort` is dispatched there. The jump appears exactly where the kernel switches and nowhere
else.

Cross-machine grouping is observational; the early unflagged AVX-512 probe and one AVX2
label are inferred from matching output. The later R36 intervention switches one AVX-512
host to AVX2 and then scalar dispatch with unchanged inputs, extending the earlier i5
vector-to-scalar comparison. See the current [claim boundaries](docs/CLAIMS.md).

<p align="center">
  <img src="docs/img/fig5_platforms.png" width="84%" alt="The same measured quantity across eight recorded runs, grouped by sort path">
</p>

<p align="center"><sub>
This historical plot contains eight registry rows. The current registry adds the ninth R36
AVX-512 probe. Read it by blocks: within one sort path the number repeats to the
last reported digit; between paths it moves by about 25 standard errors. The grey bar is the run
that predates the platform registry and carries no CPU flags — exactly the gap the registry
closed.
</sub></p>

The early probe in [`data/TIES_AVX512_PRIOR/`](data/TIES_AVX512_PRIOR/) is classified
**by its numbers, not by a flag**. Two later flagged hosts agree on the recorded path;
ARM replication is still limited to repeated runs on one Apple machine.

### 5.3 One host, one switch: the difference reproduced on demand

The registry is observational. This is not. On a **single** Intel Core i5-12600KF, one NumPy
build, one seed, we disabled the vectorised `argsort` path before NumPy was imported — and every
quantity moved onto the value recorded on an Apple M1 Pro. A different machine, a different
architecture, a different library version.

<p align="center">
  <img src="docs/img/fig7_intervention.png" width="94%" alt="Eleven quantities on one host: baseline, the same host with the vector sort path disabled, and the value recorded on Apple silicon">
</p>

<p align="center"><sub>
Filled orange, the host as it comes; filled blue, the same interpreter with the vector sort path
disabled; open ring, the value recorded on Apple silicon. <b>All eleven land on the ring under
exact float equality.</b> The placebo arm is the control: this host has no AVX-512, so requesting
<i>that</i> intervention moves none of the eleven. Ticks on the <i>w</i> = 257 row are the eight
registry runs, so the observational and the interventional evidence sit on one axis. Daggered
rows are the fully tied probe, whose baseline moved with NumPy 2.5.2 — a diagnostic of the
kernel, not an invariant of the method.
</sub></p>

So 0.7391 was never "an ARM number". It is a **scalar-sort** number, and you can produce it on an
Intel chip by refusing to let NumPy use its vector path. What this does **not** settle is AVX-512
against AVX2: the host has no AVX-512, so that half of the claim stays observational.

### 5.4 The deterministic twin is worse — and it is the documented one

NumPy's answer to ties is `kind='stable'`, which is exactly
`scipy.stats.rankdata(method='ordinal')`, i.e. `pandas.rank(method='first')`: ties resolved
strictly by position, no SIMD kernel involved. Its rejection counts are **identical on every
platform and library version tested** — and it fails *harder* and *further*: 0.838 at four levels, still
inflated at eight, returning to nominal only at sixteen.

**Following the documented, reproducible path makes the statistics worse.**

Its whole failure curve is reproduced **parameter-free**: ordinal ranks on *L* levels carry an
index trend *t* ≈ 1/*L* (measured directly, not assumed); a shared trend *t* is an
equicorrelation *t*²; the population spike is 1 + (*K*−1)*t*²; and it separates from the bulk at
the BBP boundary, giving *L*\* = 6.3 for this geometry. The measured level returns to nominal
between *L* = 8 and 16 — just past the boundary, as finite-window smearing predicts.

| *L* | predicted 1/*L* | measured (ordinal) | measured (idiom) |
|---|---|---|---|
| 2 | 0.500 | 0.4924 | 0.4177 |
| 3 | 0.333 | 0.3343 | 0.1509 |
| 4 | 0.250 | 0.2526 | 0.1325 |
| 8 | 0.125 | 0.1262 | 0.0466 |

<p align="center">
  <img src="docs/img/fig4_spike.png" width="94%" alt="Left: the measured index trend against the 1/L prediction. Right: the realized level with the BBP detectability boundary">
</p>

<p align="center"><sub>
<b>Nothing here is fitted.</b> (a) The common component the tie-breaking injects, measured
directly on random inputs, against the parameter-free prediction 1/<i>L</i> — the ordinal curve
tracks it to within a few percent. (b) Feeding that measurement into the BBP condition puts the
detectability boundary at <i>L</i>* = 6.3, and the measured level returns to nominal just past
it, as finite-window smearing predicts.
</sub></p>

### 5.5 On real data, the corruption is two-sided

On the Big Five corpus under a permutation null the idiom rejects **4.25 %** of the time on x86
(nominal 1 %, midranks 1.05 %). On the **unpermuted** windows, where the dependence between
personality items is real, the idiom **deflates** the statistic instead: mean λ<sub>max</sub>
6.01 against 6.28 for midranks.

A ranking rule can inflate the null statistic and attenuate genuine dependence. **An own-null
threshold restores the false-alarm rate, but leaves a different statistic.** R37–R39 measure
the resulting sign-dependent power and component-selection behavior; neither loss nor gain
is universal across designs.

**The reversal is predicted, not just observed (revision, `tiespectra.decomp`).** The ranks of
any full-permutation variant are midranks plus a displacement inside each tied group, and the
correlation matrix splits *exactly* as `R = S + X + I`: the midrank correlations shrunk by
`sqrt(1 − T_j/V)` (attenuation — the displacement is variance that carries no information about
the other columns), a zero-mean cross term, and the Gram matrix of the displacements (the injected
common component). Attenuation removes a fixed **fraction** of the signal, `(T/V)(λ_mid − 1)`;
the injection adds a fixed **amount**. Under the null the amount wins; under real dependence the
fraction wins. Measured on the same 2 000 windows: tie share `T/V = 0.054`, attenuation 0.282
against 0.284 predicted, injection +0.011 (x86) / +0.031 (ARM, a shared pattern with almost no
linear trend), Rayleigh gap 0.006 — the idiom's deficit of 0.266, exactly. One pre-registered
expectation was wrong and is reported as such: the injection is *positive* here (the leading
eigenvector aligns with the all-ones direction, `(Σv)² = 1.59`), so it slightly offsets the
deflation, and `ordinal` sits *above* the idiom on dependent windows (6.054 > 6.015 > randomised
6.005; midranks 6.280). On the same real null, `ordinal` (= `pandas rank(method='first')`)
rejects **98.5 %** of windows.

<p align="center">
  <img src="docs/img/fig6_likert.png" width="98%" alt="Left: permutation-null false alarms of the four variants on real Likert data. Middle: mean statistic of the four variants on unpermuted windows. Right: the idiom's deficit split exactly into attenuation, injection and Rayleigh gap">
</p>

<p align="center"><sub>
Real 5-point questionnaire data, both directions of the corruption. <b>(a)</b> Under a
permutation null — where every rejection is a false alarm by construction — the idiom inflates,
by a machine-dependent amount, and the deterministic <code>ordinal</code> path rejects 98.5 % of
windows. <b>(b)</b> On the unpermuted windows, where the dependence between personality items is
real, every full-permutation variant sits <b>below</b> midranks, in the order fixed by the sign of
the injection. <b>(c)</b> The idiom's deficit split exactly: attenuation, then the signed injection
with the cross term, then the Rayleigh gap. Recalibration does not undo these changes to the statistic.
</sub></p>

*On ARM the Likert inflation (1.65 %) is not resolved at 2 000 permutations — the intervals
overlap. We report that rather than the flattering half.*

## 6. Why it matters practically

**Re-running is not verification.** A checker that re-executes the code on the same machine
reproduces the bug perfectly and certifies it. Same code, same data, same seed, same library
version, same OS — and 0.135 here, 0.231 there. Reproducibility infrastructure that treats
re-execution as verification cannot see this class of defect at all.

**The environment record is missing a column.** Package versions, container digests and seeds
are all recorded and all insufficient. The coordinate that matters here is the CPU's SIMD
dispatch, which nothing in a standard provenance record captures.

**The code pattern is common.** A GitHub code search on 2026-08-17 found **10 176** Python
files containing `np.argsort(np.argsort(`, **3 408** containing `.argsort().argsort()`, and
**2 756** containing `rank(method='first')`. These overlapping pattern counts do not establish
how many uses encounter ties, how many analyses are affected, or the extent of scientific harm.

**The audit is one question, the fix is one line.** *What does this ranking call do on ties?* —
then `scipy.stats.rankdata` with average ranks and the intended column axis. Independent
random tie-breaking avoids a common positional component, but changes the statistic through
attenuation and is not a substitute for the intended Spearman correlation.

**A cheap generic defence for any null-hypothesis pipeline:** run it once on degenerate inputs —
pure noise, then pure noise coarsened to a few levels — and compare the observed false-alarm
rate with the stated nominal rate using enough samples to resolve it. A calibrated null
alone can leave power and representation failures, so also check row-order and recoding invariances.

---

## What is in here

| Path | What it is |
|---|---|
| [`manuscript_aamlad/`](manuscript_aamlad/) | Current anonymous AAMLAD PDF, LNCS source, summary evidence and validation |
| [`manuscript/`](manuscript/) | Historical NeurIPS workshop source and PDF |
| [`manuscript_brm/`](manuscript_brm/) | Preserved longer BRM draft with the revision experiments |
| [`src/tiespectra/`](src/tiespectra/) | The package: the four variants, the sort probe, the experiments, the spiked model — numpy-style docstrings throughout |
| [`notebooks/`](notebooks/) | Full reproduction as a regression test; also a 2-minute `PROBE` mode for adding a machine |
| [`data/`](data/) | Nine registry runs, baseline/R28 tables, R36 dispatch interventions and R37–R39 revision summaries; complete retained runs are supplied in release artifacts |
| [`figures/make_figures.py`](figures/make_figures.py) | Renders historical workshop figures from stored CSVs |
| [`figures/make_figures_brm.py`](figures/make_figures_brm.py) | Renders the existing R37–R39 figures reused by AAMLAD, from stored summaries |
| [`tests/`](tests/) | `pytest` suite: contracts and directions, **never magnitudes** — those are platform-dependent |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How to send a platform row, which is the ask |

### Documentation

| Document | What it answers |
|---|---|
| [`docs/AAMLAD_ARTIFACTS.md`](docs/AAMLAD_ARTIFACTS.md) | Current complete reviewer archive, accepted run records and sanitization |
| [`docs/GITHUB_RELEASE.md`](docs/GITHUB_RELEASE.md) | Private snapshot release, assets and verification |
| [`docs/RUNNING_EXPERIMENTS.md`](docs/RUNNING_EXPERIMENTS.md) | Historical baseline run operations, the SIMD intervention and delivery traps |
| [`docs/REPRODUCING.md`](docs/REPRODUCING.md) | What can be reproduced independently, and at what cost |
| [`docs/DATA.md`](docs/DATA.md) | Every artifact: which file, what its columns mean, which kernel produced it |
| [`docs/CLAIMS.md`](docs/CLAIMS.md) | What is claimed bitwise, what only with a platform label, what is not claimed |
| [`docs/FIGURES.md`](docs/FIGURES.md) | Which figure is built from which CSV |

## Quick start

```bash
git clone <this repository>
cd argsort-ties-spectral
pip install -e ".[dev]"
pytest                                # seconds — do this before anything expensive
```

Reproduce the mechanism in five lines, on any machine:

```python
from tiespectra import stability_probe

for row in stability_probe([255, 256, 257]):
    print(row['w'], row['stability'])
```

The output is version- and kernel-dependent: the recorded NumPy 2.0.2 x86 runs give
`1.0, 1.0, 0.0`, while the AVX2 i5-12600KF run on NumPy 2.5.2 gives `1.0, 1.0, 1.0`.
Compare with the matching row in `data/platforms/`; this probe is a diagnostic, not evidence by
itself.

Check your own pipeline for the defect:

```python
import numpy as np
from tiespectra import lmax_idiom, lmax_midranks, neff_threshold, TracyWidom1, C_CALIBRATED

tw  = TracyWidom1()
rng = np.random.default_rng(0)
X   = rng.integers(0, 2, size=(2000, 200, 10)).astype(float)   # pure binary noise
thr = neff_threshold(10, 200, C_CALIBRATED, tw.ppf(0.99))      # nominal 1 % threshold

print((lmax_idiom(X)    > thr).mean())   # x86 ~1.00 | ARM ~0.62 — depends on the sort kernel
print((lmax_midranks(X) > thr).mean())   # ~0.01 on every platform — as promised
```

## Send us a platform row

The claim *"the magnitude is determined by the SIMD kernel"* is only as strong as the set of
kernels tested: nine runs, three sort paths, two architectures. Adding a machine is cheap — set
`MODE = 'PROBE'`, run all (about two minutes), and one registry row is written with
architecture, CPU model, the SIMD dispatch flags that actually took effect, library versions and
the key numbers. Figure 5 reads every row in `data/platforms/`, so a new row appears without
touching any code.

[`CONTRIBUTING.md`](CONTRIBUTING.md) describes useful extensions: independent ARM server
hosts, further CPU generations or builds where the vendored sort is absent.

## What is claimed, and what is not

**Recorded agreement:** midrank and ordinal rejection counts agree across the recorded
architectures and versions. Randomized-rank counts agree in the original null scans,
with the real-data jitter collision qualified below. Null failures and the 256/257
behavior are measurements on the named geometries, versions and sort paths; they are
not assertions about every array length or future NumPy release.

**Controlled interventions:** on an AVX-512 host, switching NumPy dispatch to AVX2 reproduces
the three distinguishing quantities; switching to scalar reproduces all eleven. The earlier
i5 intervention supplies a vector-to-scalar comparison and a placebo arm. The switch changes
NumPy dispatch as a whole; attribution within it to sorting rests on deterministic probes.

**Cross-machine limits:** the registry is observational, an early AVX2 label and the earlier
AVX-512 probe lack recorded flags, and all three ARM runs use the same Apple host.

**Version-dependent, and labelled as such:** tie-break stability on a fully tied array. It
collapsed at *w* = 257 on NumPy 2.0.2 and does not on 2.5.2, while the realized level is
unchanged. We treat it as a diagnostic of which kernel ran, not as the invariant.

**Explained, not merely observed (revision):** the sign reversal on real data, by the exact split
`R = S + X + I` above, with the deficit predicted to within 0.002 and checked on the same windows
with pre-registered expectations (one failed and is reported).

**A known limitation of the jitter implementation of randomised tie-breaking:** two jitter draws
can land within the float64 resolution of an integer level (probability about 1e-9 per pair). In
the 2 000 Big Five windows this happened once; the two kernels broke that exact tie differently,
moving one window's λ<sub>max</sub> by 1.3e-4 and the mean by 6e-8. Every other randomised quantity
agrees across architectures to 1e-14.

**Not claimed:** any point value of the unstable regime without stating the kernel it was
measured on. As for generality beyond the spectral statistic — a second, non-spectral statistic
(the mean absolute pairwise rank correlation) inherits the defect in the same direction, which
supports the mechanism; the broader claim that *any* statistic sensitive to a common column
component inherits it is argued, not exhaustively measured.

**A note on the word *bitwise*:** what agrees bitwise across hosts are the realized **levels** —
they are counts. The underlying λ<sub>max</sub> values agree to the last unit in the last place,
not bit for bit, because summation order in the Gram product still depends on the BLAS. That is
a different mechanism and it moves no reported rate.

**Confounding we do not hide:** the ARM runs also change NumPy and SciPy versions, so
architecture and library version are confounded there. For the deterministic paths that question
is closed by bitwise invariance across the joint change; for the idiom we claim only that
microarchitecture is *demonstrably sufficient* to produce the variation, since it was observed
within a single library version.

## Companion repository

`correlation-eigenvalue-calibration` contains the empirical correction used for the original
eigenvalue scans. Midrank controls check its realized level on those designs; it is not a
universal calibration for all geometries or tied margins. The later own-null recalibration
and parallel analysis use independent references. The two packages are independent; their
complete reviewer archives add full run records beyond a Git clone. Shared code is
**copied rather than imported**: the Tracy–Widom
law, the metrics and claim-registry helpers, Johnstone's constants, and the constant 3.581
(`C_CALIBRATED` here, `C_PAPER` there — the same number).

## Citing

See [`CITATION.cff`](CITATION.cff) for the current software and AAMLAD manuscript titles.
Author information remains withheld at the owner's request while the revised author
composition is finalized; no active NeurIPS review or completed AAMLAD submission is asserted.

## License

Apache-2.0 for the code ([`LICENSE`](LICENSE)); the run artifacts under `data/` are released
under the same terms. The Big Five corpus is not redistributed — the notebook downloads it from
Open Psychometrics, and only derived per-window statistics are stored.
