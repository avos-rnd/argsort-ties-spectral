"""Build manuscript_aamlad/r40_table.tex (Table 4) from the stored R40 points.

Compact version of the run's own r40_table.tex for the page limit: binary-item rows for the
loading and size blocks (five-category results for those blocks are reported in the text),
one row per condition with unambiguous labels. Numbers are read from the CSV, never typed.

Run from manuscript_aamlad/:  python tables/build_r40_table.py
"""
import numpy as np
import pandas as pd

SRC = 'evidence/R40_EXT/r40_points.csv'
OUT = 'r40_table.tex'
VARS = ('midranks', 'idiom', 'ordinal')

A = pd.read_csv(SRC)
assert len(A) == 81 * 5


def cell(sel, k, method, metric):
    """Percent triplet midranks/idiom/ordinal for one cell; '--' if not in the design."""
    s = sel[(sel['k'] == k) & (sel['method'] == method) & ((sel['sign'] == 'mixed') | (k == 0))]
    if len(s) > 1:
        s = s[np.isclose(s['lam'], 0.6)]
    if len(s) == 0:
        return '--'
    assert len(s) == 1
    r = s.iloc[0]
    return '/'.join(f"{100 * r[f'{metric}_{v}']:.0f}" for v in VARS)


def row(label, null_sel, q1_sel, q2_sel):
    return (f"{label} & {cell(null_sel, 0, 'A', 'over') if null_sel is not None else '--'} & "
            f"{cell(null_sel, 0, 'B', 'over') if null_sel is not None else '--'} & "
            f"{cell(q1_sel, 1, 'B', 'acc') if q1_sel is not None else '--'} & "
            f"{cell(q2_sel, 2, 'B', 'acc') if q2_sel is not None else '--'} \\\\")


new = A[A['block'] > 0]
m = lambda **kw: new[np.logical_and.reduce([np.isclose(new[c], v) if isinstance(v, float) else new[c] == v
                                            for c, v in kw.items()])]
lines = []
# block 1: category probabilities (K = 12, w = 200)
lines.append('\\multicolumn{5}{@{}l}{\\emph{Category probabilities} ($K=12$, $w=200$)}\\\\')
for margin, label in [('bin20', 'binary, 20\\% ones'), ('binhet', 'binary, 5--35\\% ones by item'),
                      ('l5skew', 'five levels, skewed')]:
    s = m(block=1, margin=margin)
    lines.append(row('\\quad ' + label, s, s, s))
# block 2: loadings and factor correlation (binary)
lines.append('\\multicolumn{5}{@{}l}{\\emph{Loadings, factor correlation} (binary, $K=12$, $w=200$)}\\\\')
lines.append(row('\\quad loadings 0.3--0.7', None, m(block=2, cond=0, L=2), m(block=2, cond=1, L=2)))
lines.append(row('\\quad loadings 0.3--0.7, $\\psi=0.3$', None, None, m(block=2, cond=2, L=2)))
lines.append(row('\\quad loadings 0.6, $\\psi=0.3$', None, None, m(block=2, cond=3, L=2)))
lines.append(row('\\quad loadings 0.3--0.7, $\\psi=0.5$', None, None, m(block=2, cond=4, L=2)))
# block 3: size (binary)
lines.append('\\multicolumn{5}{@{}l}{\\emph{Items and rows} (binary)}\\\\')
for K, w in [(6, 200), (24, 200), (12, 100), (12, 1000)]:
    s = m(block=3, K=K, w=w, L=2)
    lines.append(row(f'\\quad $K={K}$, $w={w}$', s, s, s))

table = r"""\begin{table}[!tb]
\ifhighlight\color{blue}\fi
\caption{Post-review robustness extension: percent of 400 samples, midranks/idiom/ordinal.
Null: at least one component retained without factors. Correct: PA-B count equals the number $q$
of alternating-sign factors (loading 0.6 unless stated; $\psi$, factor correlation). --: not in
the design. AVX2 sort path, NumPy 2.1.3; idiom values at $w>256$ are kernel-specific.}
\label{tab:r40}
\centering
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lllll@{}}
\toprule
Condition & Null, PA-A & Null, PA-B & Correct, $q=1$ & Correct, $q=2$ \\
\midrule
""" + '\n'.join(lines) + r"""
\bottomrule
\end{tabular}
\end{table}
"""
open(OUT, 'w').write(table)
print(table)
