"""Figs. 2-4 of the AAMLAD-2026 paper, redrawn for print readability (revision, Dec 2026).

Reviewer 2 asked for a more readable Fig. 2; Figs. 3 and 4 are redrawn the same way so that
each ranking keeps one colour across the paper. The data are unchanged: the stored summaries
used by figures/make_figures_brm.py (fig_power, fig_pa, fig_real). Changes are presentational:
  * drawn at the LNCS text width (4.8 in), so a point here is a point in print, no text
    below 8 pt;
  * ordinal ranks in reddish purple in every figure, so they no longer share a hue with the
    idiom (vermillion);
  * Fig. 2: one shared legend, column titles in words with the alignment A, row labels left.

Run from the repository root:  python manuscript_aamlad/figures/build_revision_figures.py
Writes manuscript_aamlad/figures/fig8_power.pdf, fig9_pa.pdf and fig10_real.pdf.
"""
import json
import os

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ALPHA = 0.01
OUT = os.path.join('manuscript_aamlad', 'figures')
# Wong colour-blind-safe palette, as in figures/make_figures.py
C = {'blue': '#0072B2', 'green': '#009E73', 'red': '#D55E00', 'purple': '#CC79A7'}
STYLE = {'midranks': dict(color=C['blue'], marker='o', ls='-', label='midranks'),
         'randomized': dict(color=C['green'], marker='^', ls=':', label='randomized'),
         'ordinal': dict(color=C['purple'], marker='D', ls='--', label='ordinal'),
         'idiom': dict(color=C['red'], marker='s', ls='-', label='idiom')}

plt.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Helvetica', 'Arial', 'DejaVu Sans'],
    'font.size': 8, 'axes.labelsize': 8, 'axes.titlesize': 8, 'xtick.labelsize': 8,
    'ytick.labelsize': 8, 'legend.fontsize': 8, 'axes.linewidth': 0.6,
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.alpha': 0.25,
    'savefig.dpi': 300, 'pdf.fonttype': 42,
})


def save(fig, name):
    path = os.path.join(OUT, f'{name}.pdf')
    fig.savefig(path, metadata={'CreationDate': None})
    plt.close(fig)
    print('written', path)


def fig2_power():
    r37 = pd.read_csv('data/R37_RECAL/r37_summary_alpha001.csv')
    r38 = pd.read_csv('data/R38_ALIGN/r38_summary_alpha001.csv')
    cols = [('all 10 positive\n($A = 10$)', r37),
            ('7 positive, 3 negative\n($A = 1.6$)', r38[r38['pattern'] == 'bigfive']),
            ('5 positive, 5 negative\n($A = 0$)', r38[r38['pattern'] == 'balanced'])]
    rows = [(2, 200, 'binary, $w = 200$'), (5, 200, 'five categories, $w = 200$'),
            (2, 400, 'binary, $w = 400$')]
    fig, axes = plt.subplots(3, 3, figsize=(4.8, 4.45), sharex=True, sharey=True)
    for j, (ctitle, d) in enumerate(cols):
        for i, (L, w, rtitle) in enumerate(rows):
            ax = axes[i, j]
            s = d[(d['L'] == L) & (d['w'] == w)].sort_values('rho')
            for v in ('midranks', 'randomized', 'ordinal', 'idiom'):
                st = STYLE[v]
                ax.plot(s['rho'], s[f'pow_rec_{v}'], color=st['color'], marker=st['marker'],
                        ls=st['ls'], lw=1.1, ms=3.0, label=st['label'])
            ax.axhline(ALPHA, color='k', lw=0.6, ls=':')
            ax.set_ylim(-0.02, 1.02)
            ax.set_xticks([0, 0.05, 0.10, 0.15])
            ax.set_xticklabels(['0', '.05', '.10', '.15'])
            ax.set_yticks([0, 0.5, 1.0])
            if i == 0:
                ax.set_title(ctitle)
            if j == 0:
                ax.set_ylabel(f'{rtitle}\npower')
            if i == 2:
                ax.set_xlabel(r'latent correlation $\rho$')
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='upper center', ncol=4, frameon=False,
               bbox_to_anchor=(0.5, 1.0), handlelength=2.4, columnspacing=1.2)
    fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=0.6, w_pad=0.4)
    save(fig, 'fig8_power')


def fig3_pa():
    a = pd.read_csv('data/R39_PA/r39A_points.csv')
    variants = ('midranks', 'idiom', 'ordinal')
    fig = plt.figure(figsize=(4.8, 4.2))
    gs = fig.add_gridspec(2, 4, height_ratios=[1.15, 1.0], hspace=0.95, wspace=0.18,
                          left=0.12, right=0.99, top=0.88, bottom=0.12)
    ax = fig.add_subplot(gs[0, :])
    conds = [(2, 200), (2, 400), (5, 200), (5, 400)]
    width = 0.12
    for ci, (L, w) in enumerate(conds):
        for vi, v in enumerate(variants):
            for mi, m in enumerate(('A', 'B')):
                r = a[(a['k'] == 0) & (a['L'] == L) & (a['w'] == w) & (a['method'] == m)].iloc[0]
                x = ci + (vi * 2 + mi - 2.5) * width
                ax.bar(x, r[f'over_{v}'], width=width * 0.92, color=STYLE[v]['color'],
                       alpha=1.0 if m == 'A' else 0.45, hatch=None if m == 'A' else '///',
                       edgecolor='white' if m == 'A' else STYLE[v]['color'], lw=0.4)
    ax.axhspan(5 / 101, 6 / 101, color='k', alpha=0.12, lw=0)
    ax.set_xticks(range(len(conds)))
    ax.set_xticklabels([f'{"binary" if L == 2 else "5 categories"}\n$w = {w}$' for L, w in conds])
    ax.set_ylabel('share retaining\n$\\geq 1$ component')
    ax.set_ylim(0, 1.05)
    ax.set_yticks([0, 0.5, 1.0])
    ax.set_title('(a) no factor: solid, normal reference (PA-A); hatched, permutation (PA-B)',
                 loc='left')
    handles = [plt.Rectangle((0, 0), 1, 1, color=STYLE[v]['color']) for v in variants]
    fig.legend(handles, list(variants), loc='upper center', ncol=3, frameon=False,
               bbox_to_anchor=(0.55, 1.0))
    cells = [(1, 0.4), (1, 0.6), (2, 0.4), (2, 0.6)]
    for ci, (L, w) in enumerate(conds):
        axb = fig.add_subplot(gs[1, ci])
        for v in variants:
            ys = [a[(a['k'] == k) & (a['lam'] == lam) & (a['sign'] == 'mixed') & (a['L'] == L)
                    & (a['w'] == w) & (a['method'] == 'B')].iloc[0][f'acc_{v}'] for k, lam in cells]
            axb.plot(range(4), ys, color=STYLE[v]['color'], marker=STYLE[v]['marker'], ls='none',
                     ms=3.8)
        axb.set_xticks(range(4))
        axb.set_xticklabels([f'{k}\n{lam:.1f}' for k, lam in cells])
        axb.set_xlim(-0.5, 3.5)
        axb.set_ylim(-0.04, 1.04)
        axb.set_yticks([0, 0.5, 1.0])
        axb.set_title(f'{"binary" if L == 2 else "5 cat."}, $w = {w}$')
        if ci == 0:
            axb.set_ylabel('share correct\n(PA-B)')
        else:
            axb.set_yticklabels([])
    fig.text(0.01, 0.455, '(b) alternating signs: factors $q$ (top) and loading (bottom)')
    save(fig, 'fig9_pa')


def _hist(ax, counts, offset, width, color, label, hatch=None, alpha=1.0):
    k = np.arange(len(counts))
    ax.bar(k + offset, counts, width=width, color=color, label=label, hatch=hatch, alpha=alpha,
           edgecolor='white' if hatch is None else color, lw=0.4)


def fig4_real():
    b2 = pd.read_csv('data/R39_PA/r39B2_wss_real.csv')
    bg = pd.read_csv('data/R39_PA/r39B_big5.csv')
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(4.8, 2.25), gridspec_kw={'width_ratios': [1.45, 1]})
    get = lambda coding, col: json.loads(
        b2[(b2['sample'] == 'main') & (b2['w'] == 200) & (b2['coding'] == coding)].iloc[0][col])
    mid_k, mid_r = get('keyed', 'dist_k_A_midranks'), get('raw', 'dist_k_A_midranks')
    assert mid_k == mid_r, 'midrank counts must not depend on the coding'
    n = max(len(mid_k), len(get('keyed', 'dist_k_A_idiom')), len(get('raw', 'dist_k_A_idiom')))
    pad = lambda x: np.pad(np.array(x, float), (0, n - len(x)))
    _hist(a1, pad(mid_k), -0.27, 0.26, STYLE['midranks']['color'], 'midranks (both)')
    _hist(a1, pad(get('keyed', 'dist_k_A_idiom')), 0.0, 0.26, STYLE['idiom']['color'], 'idiom, keyed')
    _hist(a1, pad(get('raw', 'dist_k_A_idiom')), 0.27, 0.26, STYLE['idiom']['color'], 'idiom, raw',
          hatch='///', alpha=0.45)
    a1.set_xticks(range(n))
    a1.set_xlabel('components retained')
    a1.set_ylabel('samples (of 500)')
    a1.set_title('(a) schizotypy, 60 binary items', loc='left')
    a1.legend(frameon=False, handlelength=1.2)
    r = bg[(bg['w'] == 200) & (bg['method'] == 'A')].iloc[0]
    dm, di = json.loads(r['dist_k_midranks']), json.loads(r['dist_k_idiom'])
    n2 = max(len(dm), len(di))
    pad2 = lambda x: np.pad(np.array(x, float), (0, n2 - len(x)))
    _hist(a2, pad2(dm), -0.18, 0.34, STYLE['midranks']['color'], 'midranks')
    _hist(a2, pad2(di), 0.18, 0.34, STYLE['idiom']['color'], 'idiom')
    a2.set_xticks(range(n2))
    a2.set_xlim(3.4, n2 - 0.4)
    a2.set_xlabel('components retained')
    a2.set_title('(b) Big Five, 50 items', loc='left')
    a2.legend(frameon=False, handlelength=1.2)
    fig.tight_layout(w_pad=0.8)
    save(fig, 'fig10_real')


if __name__ == '__main__':
    fig2_power()
    fig3_pa()
    fig4_real()
