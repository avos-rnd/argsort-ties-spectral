# -*- coding: utf-8 -*-
"""Figures of the journal version (manuscript_brm/), rendered from stored tables only.

Reuses the style of ``make_figures.py`` (Wong palette, 300 dpi) and adds the figures of the revision
runs R37-R39:

* ``fig5_platforms`` -- the platform registry, re-rendered with all nine rows;
* ``fig8_power``     -- power after recalibration by loading pattern (R37, R38);
* ``fig9_pa``        -- parallel analysis of simulated items (R39, part A);
* ``fig10_real``     -- parallel analysis of the two questionnaires (R39, part B).

The workshop figures (fig1-fig7) are re-rendered from ``make_figures.py`` into ``manuscript_brm/``
with neutral in-image titles and the journal's terminology (Type I error rate, categories,
positional trend).  The relabelling happens in a wrapper around ``make_figures.save`` so that the
workshop script, which produced the figures of the submitted version, stays unchanged.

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
#: Text replacements applied to every text artist of a workshop figure before it is saved.
#: Figure-specific rules run first, then the common ones; an empty replacement removes the text.
RELABEL_COMMON = [
    ('realized level at w = 257 (binary data, K = 10, nominal 0.01)',
     'Type I error rate at w = 257 (binary items, K = 10, nominal 0.01)'),
    ('realized level at nominal 0.01', 'Type I error rate (nominal 0.01)'),
    ('realized level (nominal 0.01)', 'Type I error rate (nominal 0.01)'),
    ('ordinal, realized level', 'ordinal ranks'),
    ('realized level', 'Type I error rate'),
    ('number of discrete levels L', 'number of categories L'),
    ('number of levels L', 'number of categories L'),
    ('window length w', 'number of respondents w'),
    ('random-\nised', 'random-\nized'),
    ('vectorised', 'vectorized'),
]
RELABEL = {
    'fig1_levels': [
        ('argsort idiom, linux x86', 'idiom, x86 (AVX2)'),
        ('argsort idiom, macOS ARM', 'idiom, ARM'),
        ("ordinal (= pandas 'first') \u2014 identical rejection counts on both",
         "ordinal (pandas 'first'), both machines"),
        ('midranks (standard Spearman) \u2014 identical counts on both', 'midranks, both machines'),
    ],
    'fig2_mechanism': [
        ('which sort kernel runs', ''),
        ('ARM: never order-preserving,\nand still fails (Fig. 1)', ''),
        ('hard-coded 256\nin x86-simd-sort', 'constant 256\nin x86-simd-sort'),
        ('tie-break stability', 'share of positions kept'),
        ('linux x86 (vendored SIMD sort)', 'x86 (vectorized sort)'),
        ('macOS ARM (scalar sort)', 'ARM (scalar sort)'),
    ],
    'fig3_map': [
        ('(a) realized level', '(a) Type I error rate'),
        ('(b) signal strength', '(b) mean largest eigenvalue'),
        ('w <= 256:\nvectorised sort', 'w <= 256:\nsorting networks'),
        ('w > 256:\nother regime', 'w > 256:\npartition'),
        ('midranks, all 16 cells', 'midranks, all 16 designs'),
        ('critical value', 'threshold'),
    ],
    'fig4_spike': [
        ('(a) the injected common component', '(a) positional trend'),
        ('(b) where the spike sinks into the bulk', '(b) ordinal ranks'),
        ('correlation of ranks with the time index', 'correlation of ranks with row index'),
        ('argsort idiom, measured (x86)', 'idiom, measured (x86)'),
        ('1/L (model)', '1/L (prediction)'),
        ('BBP boundary', 'detectability boundary'),
    ],
    'fig6_likert': [
        ('(a) under the null: injection inflates', '(a) permuted subsamples'),
        ('permutation-null false alarms', 'Type I error rate'),
        ('(b) under real dependence: attenuation wins', '(b) unpermuted subsamples'),
        ('mean $\\lambda_{\\max}$, unpermuted windows', 'mean $\\lambda_{\\max}$'),
        (r'(c) the deficit, split exactly; attenuation $\approx -\,T/V\,(\lambda_{\mathrm{mid}}-1)$',
         "(c) decomposition of the idiom's deficit"),
        ('injection\n+ cross', 'positional\n+ cross'),
    ],
    'fig7_intervention': [
        ('one host, one switch: a platform difference reproduced on demand', ''),
        ('injected trend', 'positional trend'),
        ('tie-break stability', 'share of positions kept'),
        ('vector sort path on (host default)', 'as installed'),
        ('vector sort path off (NPY_DISABLE_CPU_FEATURES)', 'AVX2 disabled (NPY_DISABLE_CPU_FEATURES)'),
        ('land on the ARM value exactly.', 'equal the ARM value.'),
        ('The placebo arm -- disable AVX-512 on a host\nthat has none -- moves 0 of the 11.',
         'Disabling AVX-512, which this machine lacks,\nchanges 0 of the 11.'),
        ('\u2020 the fully-tied probe is a diagnostic of which kernel ran, not an invariant of\n'
         'the method: its baseline moved with NumPy 2.5.2 (0.0 -> 1.0 at w = 257,\n'
         'against the numpy 2.0.2 x86 runs). The intervention still lands on ARM.',
         '\u2020 fully tied probe: as installed, its value on NumPy 2.5.2 differs from the\n'
         'NumPy 2.0.2 x86 runs (1.0 against 0.0 at w = 257); after the intervention\n'
         'it equals the ARM value.'),
    ],
}


def _relabel_text(text, rules):
    for old, new in rules:
        if old in text:
            text = text.replace(old, new)
    return text


def _relabel(fig, name):
    """Apply RELABEL[name] and RELABEL_COMMON to titles, labels, legends, annotations and ticks."""
    from matplotlib.text import Text
    rules = RELABEL.get(name, []) + RELABEL_COMMON
    fig.canvas.draw()                      # materialize tick labels
    seen = set()
    for ax in fig.axes:
        for axis, get, setl, getticks, setticks in (
                ('x', ax.get_xticklabels, ax.set_xticklabels, ax.get_xticks, ax.set_xticks),
                ('y', ax.get_yticklabels, ax.set_yticklabels, ax.get_yticks, ax.set_yticks)):
            labels = get()
            old = [t.get_text() for t in labels]
            new = [_relabel_text(t, rules) for t in old]
            if new != old:
                size = labels[0].get_fontsize()
                ticks = getticks()
                setticks(ticks)
                setl(new, fontsize=size)
            seen.update(id(t) for t in get())
    for t in fig.findobj(Text):
        if id(t) in seen:
            continue
        txt = t.get_text()
        new = _relabel_text(txt, rules)
        if new != txt:
            t.set_text(new)


_save_workshop = mf.save


def _save_brm(fig, name):
    _relabel(fig, name)
    _save_workshop(fig, name)


mf.save = _save_brm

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
    # The only free column at full height is the gap between the second and third groups.
    ax.legend(handles, ['midranks', 'idiom', 'ordinal'], fontsize=7, frameon=False, loc='upper center',
              bbox_to_anchor=(0.5, 1.0))
    cells = [(1, 0.4), (1, 0.6), (2, 0.4), (2, 0.6)]
    for ci, (L, w) in enumerate(conds):
        axb = fig.add_subplot(gs[1, ci])
        for v in ('midranks', 'idiom', 'ordinal'):
            ys = [a[(a['k'] == k) & (a['lam'] == lam) & (a['sign'] == 'mixed') & (a['L'] == L)
                    & (a['w'] == w) & (a['method'] == 'B')].iloc[0][f'acc_{v}'] for k, lam in cells]
            axb.plot(range(4), ys, color=VSTYLE[v]['color'], marker=VSTYLE[v]['marker'], ls='none', ms=4.5)
        axb.set_xticks(range(4))
        axb.set_xticklabels([f'q = {k}\n{lam:.2f}' for k, lam in cells], fontsize=6.5)
        axb.set_ylim(-0.04, 1.04)
        axb.set_title(f'{"binary" if L == 2 else "5 cat."}, $w = {w}$', fontsize=7.5)
        if ci == 0:
            axb.set_ylabel('share correct (PA-B)', fontsize=8)
        else:
            axb.set_yticklabels([])
    fig.text(0.01, 0.46, '(b) alternating signs: number of factors $q$ and loading magnitude', fontsize=8.5)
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
    a1.set_ylabel('subsamples (of 500)')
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
    mf.fig_levels()
    mf.fig_mechanism()
    mf.fig_map()
    mf.fig_spike()
    mf.fig_platforms()
    mf.fig_likert()
    mf.fig_intervention()
    fig_power()
    fig_pa()
    fig_real()


if __name__ == '__main__':
    main()
