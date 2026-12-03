# Summary evidence and original-source map

Files below are copies from the original publication repository `data/` directories,
without numeric editing. `SHA256SUMS` records hashes relative to this directory.
All are stored results from earlier experiments; the AAMLAD preparation did not rerun them.
`R40_EXT/` is the one post-review experiment (December 2026).

| Paper result | Evidence files, fields, and original source |
|---|---|
| Table1, null level scan | `TIES_AVX512/tie_levels.csv`, `TIES_ARM_2/tie_levels.csv`: rows L2,3,4,6,8. Original `data/` paths have the same suffix. Russian legacy column names are preserved. |
| Binary16-cell map, 9/16 full rejection, largest statistic9.53 | `TIES_AVX512/tie_map.csv`, columns K,w, observed level, threshold and mean largest eigenvalue; original `data/TIES_AVX512/tie_map.csv`. |
| Trend ratio0.37–0.53 and ordinal1/L | `TIES_AVX512/trend_random.csv`; original same `data/` suffix. Table F1 of the BRM draft provides rounded ratios. |
| Table2, one-host dispatch intervention | `SIMD_INTERVENTION_AVX512/intervention.csv`, columns mode, metric, w, L, value, reference; provenance JSONs identify the run/host. Original `data/SIMD_INTERVENTION_AVX512/`. |
| Nine registry runs | `platforms/*.csv`, copied from original `data/platforms/`; old rows lack some flags and retain their original missing values. |
| Fig1, same-sign recalibrated power and thresholds | `R37_RECAL/r37_summary_alpha001.csv`, `r37A_points.csv`, `thresholds.json`; columns w,L,rho,pow_rec_*,mean_*,se_diff_*,z_total_*. Null calibration spread is in the run summaries/manifest. |
| Fig1, mixed-sign recalibrated power | `R38_ALIGN/r38_summary_alpha001.csv`, `r38_points.csv`: pattern balanced/bigfive, w,L,rho,pow_rec_*,mean_*,alignment columns; original `data/R38_ALIGN/`. |
| Separate199-permutation null/power check | `R37_RECAL/r37B_points.csv`: B199,N1000,alpha0.01, counts rej_perm_*. |
| Fig2, PA-A/PA-B simulation | `R39_PA/r39A_points.csv`, `r39A_summary.csv`: method A/B, w,L,k,sign,lam,accuracy and mean count/bias; no-factor conditions report spurious retention via accuracy0. |
| Fig3, WSS counts and coding disagreements | `R39_PA/r39B2_wss_real.csv`: sample,w,coding,N,mean_k_A_*,mean_k_B_*,mean_l1_*,share_k_differs_across_codings_*. |
| Fig3, BigFive counts | `R39_PA/r39B_big5.csv`: w,method,N,mean_k_*,dist_k_*,disagree_*. The paired directional counts reported in the text came from the prior raw-spectrum audit; complete raw arrays are outside this subset. |
| WSS permutation-null rejection and skew | `R39_PA/r39B1_wss_null.csv`, `wss_item_stats.csv`; original `data/R39_PA/`. |
| BigFive null and exact decomposition | `TIES_X86_3/likert_big5_decomp.csv`, `likert_big5_null.csv`, `likert_big5_ingredients.csv`, plus ARM comparison in `TIES_ARM_3/`; original same `data/` suffixes. |
| Robustness-extension table (`tab:r40`, R40, post-review) | `R40_EXT/r40_points.csv` (all 81 cells × 5 criteria), `r40_summary.csv`, `hypotheses.csv`, `scorecard.json`, `manifest.json`; original `data/R40_all_PAPER_20261202_073646/` (PR #1). Design `R40_DESIGN.md`, committed before the run at 93d4ba8. Table built by `tables/build_r40_table.py`. |
| Design hypotheses, unsuccessful outcomes, gate/provenance information | `R37_RECAL`, `R38_ALIGN`, `R39_PA`: hypotheses.csv, manifest.json, scorecard.json. Designs R36_DESIGN.md–R39_DESIGN.md and code are at the repository root. |

## Figure lineage

The three vector PDFs are copied from `manuscript_brm/figures/fig8_power.pdf`,
`fig9_pa.pdf`, and `fig10_real.pdf`. Their generating script is
`figures/make_figures_brm.py`; it reads the existing R37/R38/R39 summaries listed above.
No new numerical data or figure analysis was generated in this adaptation.

## Scope of this bundle

This is summary evidence, not a complete reproducibility deposit. Merged manifests list
raw spectra, run logs, and other files that are absent here. Full earlier artifacts and
executed notebooks are retained in the umbrella workspace under
`analysis/data/R37_PAPER_COLAB/`, `R38_PAPER_COLAB/`, and `R39_PAPER_COLAB/`.
The package makes this absence explicit; it does not supply a public DOI or claim that
all per-sample post hoc checks can be rerun from these summaries alone.
