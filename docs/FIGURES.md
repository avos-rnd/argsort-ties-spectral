# Which figure comes from which file

Every figure in the manuscript is rendered by `figures/make_figures.py` from a CSV that is
already in `data/`. Nothing is re-simulated at figure time.

```bash
python figures/make_figures.py        # -> manuscript/figures/*.pdf  and  docs/img/*.png
```

Two outputs, two audiences. The **PDF** goes into the manuscript. The **PNG** goes into
`docs/img/` and is what the README embeds, because GitHub does not render PDFs inline. The PNG is
written at 150 dpi with an *explicit white background* rather than a transparent one — a
transparent figure is unreadable for the many readers who have GitHub in dark mode.

The output is byte-deterministic: `save()` writes with `metadata={'CreationDate': None}`, so a
rebuild from unchanged inputs produces identical bytes.

## Run directories used

| Alias in the script | Directory | Sort kernel |
|---|---|---|
| `RUN_X86` | `data/TIES_X86_2` | AVX2 (`avx512f = False`) |
| `RUN_AVX512` | `data/TIES_AVX512` | AVX-512 (`avx512f = True`) |
| `RUN_ARM` | `data/TIES_ARM_2` | ARM — no SIMD argsort is dispatched |

Which run a panel comes from is not an implementation detail here: the magnitude of the failure
above length 256 is a function of the kernel, so a panel without a kernel label is not
interpretable. Every figure that shows a magnitude names its platform in the caption.

## The map

| Figure | Function | Reads | What it shows |
|---|---|---|---|
| `fig1_levels` | `fig_levels` | `TIES_X86_2/tie_levels.csv`, `TIES_ARM_2/tie_levels.csv` | realised level of each variant against the number of levels L, on two kernels |
| `fig2_mechanism` | `fig_mechanism` | `TIES_X86_2/sort_probe.csv`, `TIES_ARM_2/sort_probe.csv` | tie-break stability against array length — the 256/257 discontinuity in the recorded NumPy 2.0.2 x86 run |
| | | `TIES_X86_2/sort_probe_fpr.csv`, `TIES_AVX512/sort_probe_fpr.csv` | the level either side of the discontinuity, on both x86 kernels |
| `fig3_map` | `fig_map` | `TIES_X86_2/tie_map.csv` | the 4 × 4 failure map over (K, w) on binary data, with the midrank control |
| `fig4_spike` | `fig_spike` | `TIES_X86_2/tie_levels.csv` | the measured ordinal failure curve |
| | | `TIES_AVX512/trend_random.csv` | the directly measured index trend, against the 1/L prediction |
| `fig5_platforms` | `fig_platforms` | `data/platforms/*.csv` via `load_platform_registry` | every registry row, grouped by sort kernel |
| `fig6_likert` | `fig_likert` | `TIES_X86_2/likert_big5.csv`, `TIES_ARM_2/likert_big5.csv`, `TIES_X86_3/likert_big5_decomp.csv`, `TIES_X86_3/likert_big5_ingredients.csv` | the Big Five field test under a permutation null, the four variants on the unpermuted windows, and the exact split of the idiom's deficit (revision) |

## Adding your run to figure 5

Figure 5 reads **every** CSV in `data/platforms/`, so a new registry row appears in it without
touching the script. That is the intended way to extend the evidence — see
[`../CONTRIBUTING.md`](../CONTRIBUTING.md).

## If a figure and the text disagree

The CSV wins, and it is a bug. Report it with the file and the row.
