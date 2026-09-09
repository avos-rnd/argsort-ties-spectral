# -*- coding: utf-8 -*-
"""Render every figure of the manuscript from saved run artifacts.

Nothing here re-runs a simulation or a sort probe: each figure is a view of a CSV
produced by a recorded run under ``data/``.  That matters more than usual in this
paper, because several of its claims are *about* reproducibility across machines,
and the figures are drawn from the artifacts of those machines rather than from
the machine that happens to typeset the paper.

Usage
-----
Run from the repository root::

    python figures/make_figures.py

Output goes to ``manuscript/figures/*.pdf`` at 300 dpi with the Wong
colourblind-safe palette.

Runs used
---------
``TIES_X86_2``   linux x86, AVX2 host (numpy 2.0.2, scipy 1.16.3)
``TIES_AVX512``  linux x86, AVX-512 host (same library versions)
``TIES_ARM_2``   macOS ARM (numpy 2.2.6, scipy 1.18.0)
``SIMD_INTERVENTION``  one x86 host (i5-12600KF, numpy 2.5.2), three dispatch arms
``TIES_X86_3``   linux x86, AVX2 host (numpy 2.1.3), the revision run with the RL2 decomposition
``TIES_ARM_3``   macOS ARM (numpy 2.2.6), the revision run on the scalar kernel
``platforms/``   one registry row per run, eight in total
"""

from __future__ import annotations

import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.transforms import blended_transform_factory  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from tiespectra import load, load_platform_registry  # noqa: E402
from tiespectra.spike import (bbp_threshold_rho, detectability_levels,  # noqa: E402
                              trend_from_levels)

#: Wong colourblind-safe palette.
C = {'blue': '#0072B2', 'orange': '#E69F00', 'green': '#009E73', 'red': '#D55E00',
     'purple': '#CC79A7', 'cyan': '#56B4E9', 'black': '#000000', 'grey': '#888888'}

RUN_X86 = 'data/TIES_X86_2'
RUN_AVX512 = 'data/TIES_AVX512'
RUN_ARM = 'data/TIES_ARM_2'
#: The revision run (AVX2 host, numpy 2.1.3) that carries the RL2 decomposition tables.
RUN_X86_3 = 'data/TIES_X86_3'
OUT_DIR = 'manuscript/figures'
#: README illustrations. GitHub does not render PDFs inline, so the same figures
#: are also written as PNGs, at screen resolution and on an opaque background.
PNG_DIR = 'docs/img'
PNG_DPI = 150
ALPHA = 0.01

plt.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Helvetica', 'Arial', 'DejaVu Sans'],
    'font.size': 9, 'axes.linewidth': 0.8, 'axes.labelsize': 10, 'legend.fontsize': 8,
    'figure.dpi': 300, 'savefig.dpi': 300, 'savefig.bbox': 'tight',
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.alpha': 0.25,
})


def save(fig, name):
    """Write one figure as a PDF for the manuscript and a PNG for the README.

    Notes
    -----
    Two outputs, two audiences.  The PDF goes into the manuscript with its
    creation timestamp suppressed, so re-rendering the same data yields a
    byte-identical file: in a repository whose subject is reproducibility, a
    figure that changes on every run is a bad look and a useless diff.

    The PNG goes into ``docs/img/`` because GitHub does not render PDFs inline in
    a README.  It is written at screen resolution and with an **explicit white
    background** rather than a transparent one -- a transparent figure is
    unreadable when the reader has GitHub in dark mode.
    """
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, f'{name}.pdf')
    fig.savefig(path, metadata={'CreationDate': None})

    os.makedirs(PNG_DIR, exist_ok=True)
    png = os.path.join(PNG_DIR, f'{name}.png')
    fig.savefig(png, dpi=PNG_DPI, facecolor='white', edgecolor='none',
                metadata={'Software': None})
    plt.close(fig)
    print('wrote', path, '+', png)


def fig_levels():
    """Figure 1 -- realized level against discreteness, four variants, two platforms.

    The single most informative plot of the paper: the unstable idiom fails
    *differently* on different architectures, the deterministic ordinal variant fails
    *harder* and identically on both, and midranks hold the nominal level everywhere.
    """
    tx = load(RUN_X86, 'tie_levels')
    ta = load(RUN_ARM, 'tie_levels')
    fig, ax = plt.subplots(figsize=(5.4, 3.1))
    ax.plot(tx['levels'], tx['idiom'], 'o-', color=C['red'], lw=1.5, ms=5,
            label='argsort idiom, linux x86')
    ax.plot(ta['levels'], ta['idiom'], 's-', color=C['cyan'], lw=1.5, ms=5,
            label='argsort idiom, macOS ARM')
    ax.plot(tx['levels'], tx['ordinal'], 'D-', color=C['orange'], lw=1.7, ms=5,
            label="ordinal (= pandas 'first') — identical rejection counts on both")
    ax.plot(tx['levels'], tx['midranks'], '^-', color=C['green'], lw=1.5, ms=5,
            label='midranks (standard Spearman) — identical counts on both')
    ax.axhline(ALPHA, color=C['black'], ls='--', lw=1.1, label='nominal 0.01')
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xticks(tx['levels'])
    ax.set_xticklabels([str(int(v)) for v in tx['levels']])
    ax.minorticks_off()
    ax.set_xlabel('number of discrete levels L')
    ax.set_ylabel('realized level at nominal 0.01')
    ax.legend(frameon=False, fontsize=7)
    save(fig, 'fig1_levels')


def fig_mechanism():
    """Figure 2 -- the mechanism: which sort kernel runs, by array length.

    Notes
    -----
    This used to carry a second panel comparing the realized level across SIMD
    kernels.  That comparison is now the observational layer of Figure 7, where
    it sits on the same axis as the intervention that reproduces it, so keeping a
    bar chart of the same three numbers here would only split the evidence.
    """
    probe_x = load(RUN_X86, 'sort_probe')
    probe_a = load(RUN_ARM, 'sort_probe')

    fig, a1 = plt.subplots(figsize=(3.6, 2.6))
    a1.plot(probe_x['w'], probe_x['stability'], 'o-', color=C['red'], lw=1.5, ms=4,
            label='linux x86 (vendored SIMD sort)')
    a1.plot(probe_a['w'], probe_a['stability'], 's--', color=C['cyan'], lw=1.3, ms=4,
            label='macOS ARM (scalar sort)')
    a1.axvline(256, ymax=0.90, color=C['black'], ls=':', lw=1.2)
    a1.annotate('hard-coded 256\nin x86-simd-sort', (278, 0.62), fontsize=6.4,
                color=C['grey'])
    # ARM never preserves the order of occurrence, yet it fails just as badly (Fig. 1):
    # the injected pattern only has to be the SAME in every column, not order-preserving.
    a1.annotate('ARM: never order-preserving,\nand still fails (Fig. 1)', (2000, 0.26),
                fontsize=6.2, color=C['cyan'], ha='right')
    a1.set_xscale('log')
    a1.set_xlim(42, 2100)
    a1.set_xticks([50, 100, 200, 400, 1600])
    a1.set_xticklabels(['50', '100', '200', '400', '1600'])
    a1.minorticks_off()
    a1.set_xlabel('array length w')
    a1.set_ylabel('tie-break stability')
    a1.set_ylim(-0.08, 1.12)
    # A narrow panel has no interior corner free of either series; below the axis
    # the legend covers nothing.
    a1.legend(frameon=False, fontsize=6.6, loc='upper left',
              bbox_to_anchor=(-0.02, -0.20), handlelength=1.8, borderaxespad=0.0,
              labelspacing=0.3)
    a1.set_title('which sort kernel runs', fontsize=9)
    save(fig, 'fig2_mechanism')


def fig_map():
    """Figure 3 -- the failure map over (K, w): level and signal strength.

    Notes
    -----
    This was a pair of heatmaps on a shared 0--1 scale, which spent half the area
    saying nothing: nine of the sixteen idiom cells are exactly 1.000, and the
    midrank control is a uniform block near the nominal level.  As lines against
    w the same table shows what the heatmap could not -- that the collapse at
    w = 400 is not a smooth decay with window length but a step onto the other
    side of the kernel's 256-element threshold, and that it is a collapse of the
    *signal*, the mean of the leading eigenvalue falling back to its critical
    value, not merely of the realized level.  The control needs no sixteen cells
    of its own: its whole range is one band.
    """
    m = load(RUN_X86, 'tie_map')
    ks = sorted(m['K'].unique())
    style = {5: ('o', C['blue']), 10: ('s', C['orange']),
             20: ('D', C['green']), 40: ('^', C['purple'])}
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.0, 2.8), sharex=True)

    ctl_lo, ctl_hi = m['FPR midranks'].min(), m['FPR midranks'].max()
    a1.axhspan(ctl_lo, ctl_hi, color=C['green'], alpha=0.30, lw=0,
               label='midranks, all 16 cells')
    a1.axhline(ALPHA, color=C['black'], ls='--', lw=1.1, label='nominal 0.01')

    rat = m['mean lmax midranks'] / m['threshold']
    a2.axhspan(rat.min(), rat.max(), color=C['green'], alpha=0.30, lw=0,
               label='midranks, all 16 cells')
    a2.axhline(1.0, color=C['black'], lw=1.8, label='critical value')

    for k in ks:
        g = m[m['K'] == k].sort_values('w')
        mk, col = style[k]
        a1.plot(g['w'], g['FPR idiom'], marker=mk, color=col, lw=1.4, ms=4.5,
                label=f'K = {k}')
        a2.plot(g['w'], g['mean lmax idiom'] / g['threshold'], marker=mk, color=col,
                lw=1.4, ms=4.5, label=f'K = {k}')

    for ax in (a1, a2):
        # w = 400 sits above the kernel's 256-element threshold: it is not "more
        # window", it is a different sort regime, and the break in every curve is
        # there rather than anywhere else.
        ax.axvspan(256, 460, color=C['grey'], alpha=0.07, lw=0)
        ax.axvline(256, color=C['black'], ls=':', lw=1.0)
        ax.set_xscale('log')
        ax.set_xlim(42, 460)
        ax.set_xticks([50, 100, 200, 400])
        ax.set_xticklabels(['50', '100', '200', '400'])
        ax.minorticks_off()
        ax.set_xlabel('window length w')

    a1.set_yscale('log')
    a1.set_ylim(5e-3, 4.5)
    a1.set_ylabel('realized level (nominal 0.01)')
    a1.set_title('(a) realized level', fontsize=9)

    a2.set_ylim(0.55, 5.0)
    a2.set_ylabel(r'mean $\lambda_{\max}$ / critical value')
    a2.set_title('(b) signal strength', fontsize=9)
    # Below the line is the only clear strip, so the label reaches it with an arrow
    # rather than sitting next to the midrank band and appearing to name it.
    a2.annotate('critical value', xy=(78, 1.0), xytext=(45, 0.63), fontsize=6.5,
                color=C['black'], va='center',
                arrowprops=dict(arrowstyle='-', lw=0.7, color=C['black'],
                                shrinkB=1.5))

    # The two regimes, named in both panels: w = 400 is not "more window", it is
    # the other side of the kernel's 256-element length threshold.
    for ax, ylab in ((a1, 2.6), (a2, 4.7)):
        ax.text(45, ylab, 'w <= 256:\nvectorised sort', fontsize=6.2,
                color=C['grey'], va='top')
        ax.text(268, ylab, 'w > 256:\nother regime', fontsize=6.2,
                color=C['grey'], va='top')

    handles, labels = a1.get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=7, ncol=6,
               loc='lower center', bbox_to_anchor=(0.5, -0.10))
    save(fig, 'fig3_map')


def fig_spike():
    """Figure 4 -- the parameter-free spiked model against the ordinal failure curve."""
    tx = load(RUN_X86, 'tie_levels')
    trend = load(RUN_AVX512, 'trend_random')
    K, w = 10, 200

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.0, 2.6))
    a1.plot(trend['L'], trend['trend ordinal'], 'o-', color=C['orange'], lw=1.5, ms=5,
            label='ordinal, measured')
    a1.plot(trend['L'], trend_from_levels(trend['L']), 'k--', lw=1.2, label='1/L (model)')
    a1.plot(trend['L'], trend['trend idiom'], 's-', color=C['red'], lw=1.5, ms=5,
            label='argsort idiom, measured (x86)')
    a1.set_xlabel('number of levels L')
    a1.set_ylabel('correlation of ranks with the time index')
    a1.legend(frameon=False, fontsize=7)
    a1.set_title('(a) the injected common component', fontsize=9)

    a2.plot(tx['levels'], tx['ordinal'], 'D-', color=C['orange'], lw=1.6, ms=5,
            label='ordinal, realized level')
    a2.axhline(ALPHA, color=C['black'], ls='--', lw=1.1, label='nominal 0.01')
    L_star = detectability_levels(K, w)
    a2.axvline(L_star, color=C['blue'], ls=':', lw=1.4)
    a2.annotate(f'BBP boundary\n$L^*$ = {L_star:.1f}', (L_star * 1.08, 0.25), fontsize=7,
                color=C['blue'])
    a2.set_xscale('log')
    a2.set_yscale('log')
    a2.set_xticks(tx['levels'])
    a2.set_xticklabels([str(int(v)) for v in tx['levels']])
    a2.minorticks_off()
    a2.set_xlabel('number of levels L')
    a2.set_ylabel('realized level')
    # 'lower left' puts the legend exactly on the nominal line, which the curve
    # also converges to; upper right is the empty quadrant here.
    a2.legend(frameon=False, fontsize=7, loc='upper right')
    a2.set_title('(b) where the spike sinks into the bulk', fontsize=9)
    save(fig, 'fig4_spike')


def fig_platforms():
    """Figure 5 -- the platform registry: the failure magnitude is a function of the kernel."""
    reg = load_platform_registry('data/platforms')
    fig, ax = plt.subplots(figsize=(5.6, 2.6))

    def group(row):
        """Label a registry row by the sort kernel it exercised."""
        if str(row['arch']).startswith('arm'):
            return 'ARM (scalar sort)'
        flag = row.get('avx512f')
        if pd.isna(flag) or str(flag) == 'nan':
            return 'x86, flags not recorded'
        return 'x86, AVX-512' if str(flag) in ('True', 'true') else 'x86, AVX2'

    reg = reg.copy()
    reg['group'] = reg.apply(group, axis=1)
    colors = {'x86, AVX-512': C['blue'], 'x86, AVX2': C['purple'],
              'ARM (scalar sort)': C['cyan'], 'x86, flags not recorded': C['grey']}
    for i, (_, r) in enumerate(reg.iterrows()):
        ax.barh(i, r['fpr_w257'], color=colors[r['group']], height=0.6)
        ax.text(r['fpr_w257'] + 0.004, i, f"{r['fpr_w257']:.5f}", va='center', fontsize=7)
    ax.set_yticks(range(len(reg)))
    ax.set_yticklabels([f"{r['group']}\n{r['run_stamp']}" for _, r in reg.iterrows()],
                       fontsize=6.5)
    ax.set_xlabel('realized level at w = 257 (binary data, K = 10, nominal 0.01)')
    ax.set_xlim(0, max(reg['fpr_w257']) * 1.25)
    ax.grid(axis='y', alpha=0)
    save(fig, 'fig5_platforms')


def fig_likert():
    """Figure 6 -- the field test on real 5-level Likert data, and the decomposition.

    Panel (a): permutation-null false alarms of the four variants. Panel (b): the
    mean statistic on the unpermuted windows, where the dependence is real, with
    paired standard errors against midranks. Panel (c): the idiom's deficit split
    exactly into attenuation, injection (with the cross term) and the Rayleigh gap,
    on the leading midrank eigenvector -- see ``tiespectra.decomp``.
    """
    lx = load(RUN_X86, 'likert_big5')
    la = load(RUN_ARM, 'likert_big5')
    dsum = load(RUN_X86_3, 'likert_big5_decomp').set_index('variant')
    ding = load(RUN_X86_3, 'likert_big5_ingredients').iloc[0]
    fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(10.5, 2.6),
                                     gridspec_kw={'width_ratios': [1.1, 1.1, 1.0]})

    # (a) under the null
    labels = ['idiom\n(x86)', 'idiom\n(ARM)', 'ordinal', 'random-\nised', 'mid-\nranks']
    values = [float(lx['FPR idiom'].iloc[0]), float(la['FPR idiom'].iloc[0]),
              float(dsum.loc['ordinal', 'null FPR']), float(dsum.loc['randomized', 'null FPR']),
              float(lx['FPR midranks'].iloc[0])]
    colors = [C['red'], C['cyan'], C['orange'], C['blue'], C['green']]
    a1.bar(labels, values, color=colors, width=0.6)
    for i, v in enumerate(values):
        a1.annotate(f'{v:.4f}' if v < 0.1 else f'{v:.3f}', (i, v), ha='center',
                    va='bottom', fontsize=7)
    a1.axhline(ALPHA, color=C['black'], ls='--', lw=1.1, label='nominal 0.01')
    a1.set_yscale('log')
    a1.set_ylim(3e-3, 2.0)
    a1.legend(frameon=False, fontsize=7, loc='upper right')
    a1.tick_params(axis='x', labelsize=7)
    a1.set_ylabel('permutation-null false alarms')
    a1.set_title('(a) under the null: injection inflates', fontsize=9)

    # (b) under real dependence
    names = ['idiom\n(x86)', 'idiom\n(ARM)', 'ordinal', 'random-\nised', 'mid-\nranks']
    means = [float(lx['mean lmax idiom (real windows)'].iloc[0]),
             float(la['mean lmax idiom (real windows)'].iloc[0]),
             float(dsum.loc['ordinal', 'mean lmax (dependent windows)']),
             float(dsum.loc['randomized', 'mean lmax (dependent windows)']),
             float(lx['mean lmax midranks (real windows)'].iloc[0])]
    errs = [float(dsum.loc['idiom', 'SE deficit (paired)']), np.nan,
            float(dsum.loc['ordinal', 'SE deficit (paired)']),
            float(dsum.loc['randomized', 'SE deficit (paired)']), 0.0]
    x = np.arange(len(names))
    a2.axhline(means[-1], color=C['green'], lw=1.0, ls=':')
    a2.errorbar(x, means, yerr=[e if np.isfinite(e) else 0 for e in errs], fmt='none',
                ecolor=C['grey'], elinewidth=1, capsize=2)
    a2.scatter(x, means, c=colors, s=36, zorder=3)
    for i, v in enumerate(means):
        a2.annotate(f'{v:.3f}', (i, v), xytext=(0, 7), textcoords='offset points',
                    ha='center', fontsize=7)
    a2.set_xticks(x)
    a2.set_xticklabels(names, fontsize=7)
    lo, hi = min(means), max(means)
    a2.set_ylim(lo - 0.25 * (hi - lo) - 0.05, hi + 0.35 * (hi - lo) + 0.05)
    a2.set_ylabel(r'mean $\lambda_{\max}$, unpermuted windows')
    a2.set_title('(b) under real dependence: attenuation wins', fontsize=9)

    # (c) waterfall of the idiom's deficit on the leading midrank eigenvector: exact split,
    # attenuation net of the injection's diagonal, then the signed (off-diagonal) injection
    # with the cross term, then the Rayleigh gap
    lam_mid = float(ding['mean lmax midranks'])
    att_net = float(ding["measured attenuation net of diagonal (lmax_mid - v'Sv - v-weighted T/V)"])
    inj = (float(dsum.loc['idiom', "injected off-diagonal (v'Iv - v-weighted T/V)"])
           + float(dsum.loc['idiom', "cross (v'Xv)"]))
    bound = float(dsum.loc['idiom', 'Rayleigh bound'])
    lam_idiom = float(dsum.loc['idiom', 'mean lmax (dependent windows)'])
    after_att = lam_mid - att_net
    assert abs(after_att + inj - bound) < 1e-9, 'the waterfall must close exactly'
    steps = [('midranks', lam_mid, None, C['green']),
             ('attenuation', after_att, lam_mid, C['red']),
             ('injection\n+ cross', bound, after_att, C['orange']),
             ('Rayleigh\ngap', lam_idiom, bound, C['grey'])]
    for i, (lab, val, base, col) in enumerate(steps):
        if base is None:
            a3.bar(i, val, color=col, width=0.6)
        else:
            a3.bar(i, val - base, bottom=base, color=col, width=0.6)
            a3.annotate(f'{val - base:+.3f}', (i, max(val, base)), xytext=(0, 3),
                        textcoords='offset points', ha='center', fontsize=7)
        if i > 0:
            a3.plot([i - 1.3, i + 0.3], [base if base is not None else val] * 2,
                    color=C['black'], lw=0.6, ls=':')
    a3.annotate(f'{lam_mid:.3f}', (0, lam_mid), xytext=(0, 3), textcoords='offset points',
                ha='center', fontsize=7)
    a3.annotate(f'{lam_idiom:.3f}', (3, lam_idiom), xytext=(0, -10),
                textcoords='offset points', ha='center', fontsize=7)
    a3.set_xticks(range(4))
    a3.set_xticklabels([s[0] for s in steps], fontsize=7)
    a3.set_ylim(lam_mid - 2.2 * (lam_mid - lam_idiom), lam_mid + 0.6 * (lam_mid - lam_idiom))
    a3.set_ylabel(r'$\lambda_{\max}$, idiom (x86)')
    a3.set_title(r'(c) the deficit, split exactly; attenuation $\approx -\,T/V\,(\lambda_{\mathrm{mid}}-1)$',
                 fontsize=8.5)
    plt.tight_layout()
    save(fig, 'fig6_likert')


#: Directory of the single-host intervention run (Intel i5-12600KF, numpy 2.5.2).
RUN_INTERVENTION = 'data/SIMD_INTERVENTION'

#: ARM registry row the intervention is compared against.
ARM_REGISTRY_ROW = 'data/platforms/arm64_20260819_073604.csv'

#: The eleven recorded quantities of the intervention, in three blocks.
#: ``(column of intervention.csv, row label, where the ARM value is recorded)``.
INTERVENTION_BLOCKS = [
    ('realized level', [
        ('fpr_L2_idiom', 'L = 2 (binary)', ('reg', 'fpr_L2_argsort')),
        ('fpr_L3_idiom', 'L = 3', ('reg', 'fpr_L3_argsort')),
        ('fpr_L4_idiom', 'L = 4', ('reg', 'fpr_L4_argsort')),
        ('fpr_w256', 'w = 256', ('reg', 'fpr_w256')),
        ('fpr_w257', 'w = 257', ('reg', 'fpr_w257')),
    ]),
    ('injected trend', [
        ('trend_w256', 'w = 256', ('probe', 256, 'rank_index_correlation')),
        ('trend_w257', 'w = 257', ('probe', 257, 'rank_index_correlation')),
        ('trend_w400', 'w = 400', ('probe', 400, 'rank_index_correlation')),
    ]),
    ('tie-break stability', [
        ('stab_w256', 'w = 256', ('reg', 'stab_w256')),
        ('stab_w257', 'w = 257', ('reg', 'stab_w257')),
        ('stab_w400', 'w = 400', ('probe', 400, 'stability')),
    ]),
]

#: Block whose probe value is a diagnostic rather than an invariant (see below).
DIAGNOSTIC_BLOCK = 'tie-break stability'


def _digits(v):
    """Format a recorded value so its stored digits show, rather than rounding away."""
    return f'{v:.12g}'


def fig_intervention():
    """Figure 7 -- one host, one switch: eleven numbers move onto another machine.

    Notes
    -----
    Figures 1--6 are observational: different machines produce different numbers,
    and the association with the SIMD kernel is read off a registry of runs.  This
    one is the experiment.  Same host, same code, same data, same seed; the only
    thing that changes is whether numpy may dispatch to its vectorised sort.
    Turning it off moves all eleven recorded quantities onto the values recorded
    on an Apple M1 Pro -- each to its last stored digit, which the right-hand
    column prints so that the reader can check it rather than take it.

    The middle arm of the run is a placebo: disabling AVX-512 on a host that has
    no AVX-512 leaves all eleven values bit-identical to the baseline.  It is
    drawn nowhere -- it would be eleven invisible zero-length arrows -- but it is
    stated in the note, because a switch that changes everything is evidence only
    if a switch that should change nothing does not.

    The honest exception is marked on the figure.  The three stability rows agree
    with ARM here, but their *baseline* is not the one recorded on the older x86
    hosts (numpy 2.0.2 gives 0.0 at w = 257; this host, on 2.5.2, gives 1.0).  The
    fully-tied probe is a diagnostic of which kernel ran, not one of the paper's
    invariants, and its value moved with the numpy release; the band and the
    dagger say so on the figure rather than in a footnote nobody reads.
    """
    iv = load(RUN_INTERVENTION, 'intervention').set_index('mode')
    reg = pd.read_csv(ARM_REGISTRY_ROW).iloc[0]
    probe = load(RUN_ARM, 'sort_probe').set_index('w')
    src_of = {col: src for _t, items in INTERVENTION_BLOCKS for col, _l, src in items}

    def arm_target(col):
        """The value recorded on the M1 Pro for one of the eleven quantities."""
        src = src_of[col]
        if src[0] == 'reg':
            return float(reg[src[1]])
        return float(probe.loc[src[1], src[2]])

    # Row geometry: three blocks, top to bottom, each with a header and a gap.
    rows, headers = [], []
    y = 15.0
    for title, items in INTERVENTION_BLOCKS:
        headers.append((y, title))
        y -= 1.0
        for col, label, _src in items:
            rows.append((y, col, label, title))
            y -= 1.0
        y -= 0.5
    # Room under the last block for the note that qualifies it.
    ytop, ybot = 15.8, y - 1.4

    fig, ax = plt.subplots(figsize=(5.5, 3.4))
    ax.grid(False)
    ax.axvline(0.0, color=C['grey'], lw=0.7, zorder=0)

    # The diagnostic block gets a band behind it and grey rather than black rings.
    diag_y = [r[0] for r in rows if r[3] == DIAGNOSTIC_BLOCK]
    ax.axhspan(min(diag_y) - 0.55, max(diag_y) + 0.55, color=C['grey'], alpha=0.11,
               lw=0, zorder=0)

    n_exact = 0
    for yy, col, label, block in rows:
        base = float(iv.loc['none', col])
        interv = float(iv.loc['avx2', col])
        target = arm_target(col)
        n_exact += int(interv == target)
        is_diag = block == DIAGNOSTIC_BLOCK
        ax.annotate('', xy=(interv, yy), xytext=(base, yy),
                    arrowprops=dict(arrowstyle='-|>', lw=0.9, color=C['black'],
                                    shrinkA=4.5, shrinkB=5.5, alpha=0.7))
        ax.plot([target], [yy], 'o', mfc='none', ms=11, mew=1.1,
                mec=C['grey'] if is_diag else 'black', zorder=3)
        ax.plot([base], [yy], 'o', color=C['red'], ms=5.0, zorder=4)
        ax.plot([interv], [yy], 'o', color=C['cyan'], ms=5.0, zorder=5)

    # The observational registry on the same axis as the intervention that
    # reproduces it: six recorded runs, three distinct values, no overlap.
    y257 = [r[0] for r in rows if r[1] == 'fpr_w257'][0]
    counts = load_platform_registry('data/platforms')['fpr_w257'].value_counts()
    for v, name, ha, dx in [(0.13545, 'AVX-512', 'right', -0.015),
                            (0.23110, 'AVX2', 'left', 0.015),
                            (0.73910, 'ARM', 'center', 0.0)]:
        n = int(counts[np.isclose(counts.index, v)].sum())
        ax.plot([v], [y257], marker='|', ms=9, color=C['black'], mew=1.2, zorder=3.5)
        ax.text(v + dx, y257 - 0.80, f'x{n} {name}', fontsize=5.8, ha=ha, va='center',
                color='#333333')

    ax.set_yticks([r[0] for r in rows])
    ax.set_yticklabels([r[2] + (' †' if r[3] == DIAGNOSTIC_BLOCK else '') for r in rows],
                       fontsize=7.5)
    ax.set_ylim(ybot, ytop)
    ax.set_xlim(-0.32, 1.10)
    ax.set_xticks([-0.25, 0.0, 0.25, 0.5, 0.75, 1.0])
    ax.set_xlabel('recorded value')

    for yy, title in headers:
        ax.text(-0.305, yy, title, fontsize=7.6, style='italic', color='#333333',
                ha='left', va='center')

    # Right-hand gutter: the claim is in the digits, so print the digits.
    tr = blended_transform_factory(ax.transAxes, ax.transData)
    ax.text(1.03, ytop - 0.3, 'value after\nthe intervention', fontsize=6.2,
            family='monospace', ha='left', va='top', transform=tr, color='#333333')
    for yy, col, label, block in rows:
        ax.text(1.03, yy, _digits(float(iv.loc['avx2', col])), fontsize=6.5,
                family='monospace', ha='left', va='center', transform=tr)

    handles = [
        Line2D([], [], ls='none', marker='o', color=C['red'], ms=5.0,
               label='vector sort path on (host default)'),
        Line2D([], [], ls='none', marker='o', color=C['cyan'], ms=5.0,
               label='vector sort path off (NPY_DISABLE_CPU_FEATURES)'),
        Line2D([], [], ls='none', marker='o', mfc='none', mec='black', ms=9, mew=1.1,
               label='recorded on Apple M1 Pro, NumPy 2.2.6'),
    ]
    # Every free rectangle inside the axes is either too narrow for the longest
    # label or is where the data are, so the legend goes under the axis.
    ax.legend(handles=handles, frameon=False, fontsize=7, loc='upper left',
              bbox_to_anchor=(-0.005, -0.155), handletextpad=0.5, borderaxespad=0.0,
              labelspacing=0.35)

    # The trend block is empty to the right of 0.4; the summary goes in that hole.
    ax.text(0.44, 6.5,
            f'{n_exact}/11 land on the ARM value exactly.\n'
            'The placebo arm -- disable AVX-512 on a host\n'
            'that has none -- moves 0 of the 11.',
            fontsize=6.3, color='#222222', va='center')
    ax.text(-0.30, min(diag_y) - 1.95,
            '† the fully-tied probe is a diagnostic of which kernel ran, not an invariant of\n'
            'the method: its baseline moved with NumPy 2.5.2 (0.0 -> 1.0 at w = 257,\n'
            'against the numpy 2.0.2 x86 runs). The intervention still lands on ARM.',
            fontsize=5.9, color='#444444', va='center', ha='left')
    ax.set_title('one host, one switch: a platform difference reproduced on demand',
                 fontsize=8.5)
    save(fig, 'fig7_intervention')


def main():
    """Render every figure."""
    fig_levels()
    fig_mechanism()
    fig_map()
    fig_spike()
    fig_platforms()
    fig_likert()
    fig_intervention()
    print('all figures done')


if __name__ == '__main__':
    main()
