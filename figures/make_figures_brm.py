# -*- coding: utf-8 -*-
"""Figures of the journal version (manuscript_brm/), rendered from stored tables only.

Reuses the style of ``make_figures.py`` (Wong palette, 300 dpi) and adds the figures of the revision
runs R37-R39:

* ``fig5_platforms`` -- the platform registry, re-rendered with all nine rows;
* ``fig8_power``     -- power after recalibration by loading pattern (R37, R38);
* ``fig9_pa``        -- parallel analysis of simulated items (R39, part A);
* ``fig10_real``     -- parallel analysis of the two questionnaires (R39, part B).

Run from the repository root:  ``python figures/make_figures_brm.py``
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import make_figures as mf  # noqa: E402  (style, palette, save(), fig_platforms())

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

C = mf.C
OUT = 'manuscript_brm/figures'
mf.OUT_DIR = OUT
mf.PNG_DIR = os.path.join(OUT, 'png')        # do not touch the README images
ALPHA = 0.01
VSTYLE = {'midranks': dict(color=C['blue'], marker='o', ls='-', label='midranks'),
          'idiom': dict(color=C['red'], marker='s', ls='-', label='idiom'),
          'ordinal': dict(color=C['orange'], marker='D', ls='--', label='ordinal'),
          'randomized': dict(color=C['green'], marker='^', ls=':', label='randomized')}


def fig_power():
    """Figure 8 -- power after recalibration, by loading pattern (R37 aligned; R38 bigfive, balanced)."""
    r37 = pd.read_csv('data/R37_RECAL/r37_summary_alpha001.csv')
    r38 = pd.read_csv('data/R38_ALIGN/r38_summary_alpha001.csv')
    cols = [('one sign, $A = 10$', r37), ('questionnaire signs, $A = 1.6$', r38[r38['pattern'] == 'bigfive']),
            ('balanced signs, $A = 0$', r38[r38['pattern'] == 'balanced'])]
    rows = [(2, 200, 'binary, $w = 200$'), (5, 200, 'five categories, $w = 200$'), (2, 400, 'binary, $w = 400$')]
    fig, axes = plt.subplots(3, 3, figsize=(7.2, 6.6), sharex=True, sharey=True)
    for j, (ctitle, d) in enumerate(cols):
        for i, (L, w, rtitle) in enumerate(rows):
            ax = axes[i, j]
            s = d[(d['L'] == L) & (d['w'] == w)].sort_values('rho')
            for v in ('midranks', 'randomized', 'ordinal', 'idiom'):
                st = VSTYLE[v]
                ax.plot(s['rho'], s[f'pow_rec_{v}'], color=st['color'], marker=st['marker'], ls=st['ls'],
                        lw=1.3, ms=3.2, label=st['label'])
            ax.axhline(ALPHA, color='k', lw=0.6, ls=':')
            ax.set_ylim(-0.02, 1.02)
            if i == 0:
                ax.set_title(ctitle, fontsize=8.5)
            if j == 0:
                ax.set_ylabel(f'power ({rtitle})', fontsize=8)
            if i == 2:
                ax.set_xlabel(r'latent correlation $\rho$')
    axes[0, 0].legend(fontsize=6.5, loc='upper left', frameon=False)
    fig.tight_layout()
    mf.save(fig, 'fig8_power')


def fig_pa():
    """Figure 9 -- parallel analysis of simulated items (R39 part A)."""
    a = pd.read_csv('data/R39_PA/r39A_points.csv')
    fig = plt.figure(figsize=(7.2, 5.6))
    gs = fig.add_gridspec(2, 4, height_ratios=[1.1, 1.0], hspace=0.55, wspace=0.35)
    ax = fig.add_subplot(gs[0, :])
    conds = [(2, 200), (2, 400), (5, 200), (5, 400)]
    width = 0.12
    for ci, (L, w) in enumerate(conds):
        for vi, v in enumerate(('midranks', 'idiom', 'ordinal')):
            for mi, m in enumerate(('A', 'B')):
                r = a[(a['k'] == 0) & (a['L'] == L) & (a['w'] == w) & (a['method'] == m)].iloc[0]
                x = ci + (vi * 2 + mi - 2.5) * width
                ax.bar(x, r[f'over_{v}'], width=width * 0.92, color=VSTYLE[v]['color'],
                       alpha=1.0 if m == 'A' else 0.45, hatch=None if m == 'A' else '///',
                       edgecolor='white' if m == 'A' else VSTYLE[v]['color'], lw=0.4)
    ax.axhspan(5 / 101, 6 / 101, color='k', alpha=0.12, lw=0)
    ax.set_xticks(range(len(conds)))
    ax.set_xticklabels([f'{"binary" if L == 2 else "five categories"}, $w = {w}$' for L, w in conds], fontsize=8)
    ax.set_ylabel('share retaining $\\geq 1$ component')
    ax.set_ylim(0, 1.05)
    ax.set_title('(a) no factor: solid, normal reference (PA-A); hatched, permutation reference (PA-B)',
                 fontsize=8.5, loc='left')
    handles = [plt.Rectangle((0, 0), 1, 1, color=VSTYLE[v]['color']) for v in ('midranks', 'idiom', 'ordinal')]
    ax.legend(handles, ['midranks', 'idiom', 'ordinal'], fontsize=7, frameon=False, loc='upper right')
    cells = [(1, 0.4), (1, 0.6), (2, 0.4), (2, 0.6)]
    for ci, (L, w) in enumerate(conds):
        axb = fig.add_subplot(gs[1, ci])
        for v in ('midranks', 'idiom', 'ordinal'):
            ys = [a[(a['k'] == k) & (a['lam'] == lam) & (a['sign'] == 'mixed') & (a['L'] == L)
                    & (a['w'] == w) & (a['method'] == 'B')].iloc[0][f'acc_{v}'] for k, lam in cells]
            axb.plot(range(4), ys, color=VSTYLE[v]['color'], marker=VSTYLE[v]['marker'], ls='none', ms=4.5)
        axb.set_xticks(range(4))
        axb.set_xticklabels([f'k{k}\n{lam:.1f}' for k, lam in cells], fontsize=6.5)
        axb.set_ylim(-0.04, 1.04)
        axb.set_title(f'{"binary" if L == 2 else "5 cat."}, $w = {w}$', fontsize=7.5)
        if ci == 0:
            axb.set_ylabel('share correct (PA-B)', fontsize=8)
        else:
            axb.set_yticklabels([])
    fig.text(0.01, 0.46, '(b) mixed signs: number of factors $k$ and loading', fontsize=8.5)
    mf.save(fig, 'fig9_pa')


def _hist(ax, counts, offset, width, color, label, hatch=None, alpha=1.0):
    k = np.arange(len(counts))
    ax.bar(k + offset, counts, width=width, color=color, label=label, hatch=hatch, alpha=alpha,
           edgecolor='white' if hatch is None else color, lw=0.4)


def fig_real():
    """Figure 10 -- parallel analysis (PA-A) on the two questionnaires, w = 200 (R39 part B)."""
    b2 = pd.read_csv('data/R39_PA/r39B2_wss_real.csv')
    bg = pd.read_csv('data/R39_PA/r39B_big5.csv')
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw={'width_ratios': [1.35, 1]})
    get = lambda coding, col: json.loads(
        b2[(b2['sample'] == 'main') & (b2['w'] == 200) & (b2['coding'] == coding)].iloc[0][col])
    mid_k, mid_r = get('keyed', 'dist_k_A_midranks'), get('raw', 'dist_k_A_midranks')
    assert mid_k == mid_r, 'midrank counts must not depend on the coding'
    n = max(len(mid_k), len(get('keyed', 'dist_k_A_idiom')), len(get('raw', 'dist_k_A_idiom')))
    pad = lambda x: np.pad(np.array(x, float), (0, n - len(x)))
    _hist(a1, pad(mid_k), -0.27, 0.26, C['blue'], 'midranks (both codings)')
    _hist(a1, pad(get('keyed', 'dist_k_A_idiom')), 0.0, 0.26, C['red'], 'idiom, keyed')
    _hist(a1, pad(get('raw', 'dist_k_A_idiom')), 0.27, 0.26, C['red'], 'idiom, raw', hatch='///', alpha=0.45)
    a1.set_xticks(range(n))
    a1.set_xlabel('components retained')
    a1.set_ylabel('windows (of 500)')
    a1.set_title('(a) schizotypy scales, 60 binary items', fontsize=8.5, loc='left')
    a1.legend(fontsize=6.5, frameon=False)
    r = bg[(bg['w'] == 200) & (bg['method'] == 'A')].iloc[0]
    dm, di = json.loads(r['dist_k_midranks']), json.loads(r['dist_k_idiom'])
    n2 = max(len(dm), len(di))
    pad2 = lambda x: np.pad(np.array(x, float), (0, n2 - len(x)))
    _hist(a2, pad2(dm), -0.18, 0.34, C['blue'], 'midranks')
    _hist(a2, pad2(di), 0.18, 0.34, C['red'], 'idiom')
    a2.set_xticks(range(n2))
    a2.set_xlim(3.4, n2 - 0.4)
    a2.set_xlabel('components retained')
    a2.set_title('(b) Big Five, 50 five-point items', fontsize=8.5, loc='left')
    a2.legend(fontsize=6.5, frameon=False)
    fig.tight_layout()
    mf.save(fig, 'fig10_real')


def main():
    os.makedirs(OUT, exist_ok=True)
    mf.fig_platforms()
    fig_power()
    fig_pa()
    fig_real()


if __name__ == '__main__':
    main()
