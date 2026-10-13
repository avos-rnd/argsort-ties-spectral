# AAMLAD 2026 reviewer artifacts — tied ranks and PCA

The complete reviewer archive has `manuscript/` and `repository/`. The repository
contains the package, notebooks, designs, historical release data and canonical
`fullruns/`. It supplies the stored records underlying the current AAMLAD PDF;
reviewers do not need access to the private GitHub organization. No permanent
public archive is claimed. `../manuscript/evidence/SOURCES.md` in the extracted archive (`manuscript_aamlad/evidence/SOURCES.md` in the source checkout) maps summary
claims and figures, and its `SHA256SUMS` records the copied summary hashes.

The package-level manifest adds original source paths, original and packaged
SHA-256, byte counts, and any reviewer-only sanitization or alias. Numerical
CSV/NPZ records are copied without modification. Only disclosed personal-path
redaction or removal of redundant embedded download archives may change the
reviewer copy of a log, manifest or executed notebook. Scientific notebook
cells and other measured outputs are retained.

## Canonical run records

All paths below are relative to `repository/` in the reviewer archive.

| Result | Stored source |
|---|---|
| Baseline null-level map, trend ratios and architecture comparisons | Existing `data/TIES_*` tables and `data/platforms/`; the AAMLAD summary map specifies the exact source for each number. |
| Real Big Five null and exact spectral decomposition | `fullruns/R28_TIES_REVISION_X86/` and `fullruns/R28_TIES_REVISION_ARM/`; includes `likert_big5_windows.csv`, ingredients, decomposition and null tables. The main X86 revision run is canonical; duplicate runA control is omitted. |
| Same-host SIMD intervention | `fullruns/R36_SIMD_AVX512_COLAB/results/R36/` with `intervention.csv`, before/after host records, dispatch/runtime details and provenance; corresponding probe records are in `results/R36_probe/TIES_PROBE_20260930_133804/`. |
| Recalibrated level and same-sign power | `fullruns/R37_PAPER_COLAB/R37_all_PAPER_20260930_133645/`, including thresholds, calibration/evaluation lambdas and per-window permutation checks. |
| Mixed-sign power and eigenvector alignment | `fullruns/R38_PAPER_COLAB/R38_PAPER_20260930_142650/`, including per-condition evaluation arrays and calibration/threshold identity diagnostics. |
| Parallel-analysis simulation | `fullruns/R39_PAPER_COLAB/R39_merge_PAPER_20260930_163243/` summaries and raw spectra in parts A200, A400L2, A400L5. |
| WSS-SF, coding comparisons and Big Five retained-component counts | The same R39 merge summaries and raw spectra in parts B200 and B400, including `r39B_big5_w200.npz` and `r39B_big5_w400.npz` required by paired directional comparisons. |

Smoke and failed infrastructure attempts, redundant outer archives, and local
orchestration logs are omitted. Every accepted run's unsuccessful scientific
hypotheses remain visible in its hypotheses/scorecard files. The fullrun
subdirectory names preserve the original provenance names.

## Deduplicated R37/R38 inputs

R38's four `raw/r38_cal_w*_L*.npz` arrays are byte-identical to the four R37
`raw/r37A_cal_w*_L*.npz` arrays. The package may keep one R37 copy and declare the
R38 paths as aliases in its file manifest. R38's source notebook defaults to the
R37 calibration paths directly. No data values are changed by this alias.
The R38 manifest still records its original `/content/extra/` input names and
hashes, which identify the old runtime rather than the required reviewer setup.

## Source inputs, figures and run instructions

Public input URLs and SHA-256 are recorded in the R39 manifests:

- WSS main sample: `https://osf.io/download/xw47t/`.
- WSS second sample: `https://osf.io/download/xg3hs/`.
- Big Five: `https://openpsychometrics.org/_rawdata/BIG5.zip`.

The source notebooks fetch those public participant-level files. The reviewer
archive supplies stored derived spectra and per-window analysis outputs; it does
not imply that those original downloadable questionnaire files are stored in the
private repository or bundled again. The paired comparisons of saved spectra
can be audited from the supplied arrays.

`figures/make_figures_brm.py` creates the three figures copied into the AAMLAD
manuscript: `fig8_power.pdf`, `fig9_pa.pdf`, and `fig10_real.pdf`. It reads the
stored summaries in `data/R37_RECAL`, `data/R38_ALIGN`, and `data/R39_PA`. It writes
to the historical `manuscript_brm/figures/` path; compiling the AAMLAD PDF uses
its separately copied, already generated figures and requires no simulation.

`tools/simd_intervention.py` is the scientific R36 recipe: it launches each
configuration in a fresh interpreter and checks NumPy's realized dispatch state.
Colab provisioning scripts are not needed for that experiment. The primary
notebook contains the baseline/R28 analysis; R37, R38 and R39 have dedicated
source notebooks. See [REPRODUCING.md](REPRODUCING.md) for setup and input path
overrides. Saved execution records include X86 R28, R36 probe, R37, R38 and six
R39 phase/merge records. ARM R28's retained record comprises logs, manifest and
per-window tables; no executed notebook survives for that run.

The revised source bootstrap and artifact packaging were checked by JSON/AST and
file/hash inspection. Scientific experiments and tests were not rerun during
packaging. Future idiom results depend on the sort kernel and library version;
midrank and recoding checks should be interpreted against the documented run
configuration, rather than promising that one host's values apply universally.
