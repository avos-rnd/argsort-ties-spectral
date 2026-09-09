# -*- coding: utf-8 -*-
"""The idiom's ranks are midranks plus a within-tie displacement: an exact decomposition.

Why this module exists
----------------------
Under the permutation null the idiom *inflates* :math:`\\lambda_{\\max}` relative to
midranks; on the same real windows, where the dependence between questionnaire items
is genuine, it *deflates* it (6.01 against 6.28 in the submitted paper).  A reader
asked whether the mechanism predicts that reversal or whether it is an empirical
observation.  It predicts it, and this module measures the prediction instead of
arguing it.

The algebra
-----------
Write the rank vector of column :math:`j` under any full-permutation variant (idiom,
randomised, ordinal) as :math:`r_j = m_j + d_j`, with :math:`m_j` the midranks and
:math:`d_j` the displacement inside each tied group.  Both :math:`r_j` and :math:`m_j`
have mean :math:`(w+1)/2`, so :math:`d_j` is centred; inside every tied group the
displacements sum to zero, so :math:`d_j \\perp m_j`.  Because :math:`r_j` is a full
permutation of :math:`1..w`, its centred squared norm is exactly :math:`wV` with
:math:`V = (w^2-1)/12`, whereas :math:`\\|m_j\\|^2 = w(V - T_j)` with :math:`T_j` the
classical tie correction.  With :math:`G(x, y) = x^\\top y / (wV)` the correlation
matrix of the variant's ranks is therefore, *exactly*,

.. math:: R = G(m, m) + [G(m, d) + G(d, m)] + G(d, d) =: S + X + I .

:math:`S` is the attenuated signal: the midrank correlation matrix with row and column
:math:`j` scaled by :math:`a_j = \\sqrt{1 - T_j/V} < 1`.  :math:`X` is a cross term
whose expectation is zero when the position index is independent of the responses
(bootstrap windows).  :math:`I` is the injected component: the Gram matrix of the
displacements, which the sort assigns from the position index shared by every column.
Projecting on the leading unit eigenvector :math:`v` of the midrank correlation matrix
gives the Rayleigh bound

.. math:: \\lambda_{\\max}(R) \\ge v^\\top S v + v^\\top X v + v^\\top I v ,

and, for equal tie corrections, :math:`v^\\top S v = (1 - T/V)\\,\\lambda_{\\text{mid}}`.

One bookkeeping point decides how the split reads.  :math:`I` is a Gram matrix, hence
positive semidefinite, and its diagonal is exactly :math:`I_{jj} = T_j/V` (the diagonal
of :math:`R` is 1 while that of :math:`S` is :math:`1 - T_j/V`).  So :math:`v^\\top I v \\ge 0`
always, and the part of it that carries a sign is the *off-diagonal* part
:math:`v^\\top I v - \\sum_j v_j^2 T_j/V`, which for a common trend :math:`t` is
:math:`t^2[(\\sum_j v_j)^2 - 1]`.  Netting the diagonal out of the attenuation gives the
first-order statement used in the paper:

.. math:: \\lambda_{\\text{mid}} - \\lambda_{\\max}(R) \\approx
          \\tfrac{T}{V}(\\lambda_{\\text{mid}} - 1) \\;-\\; v^\\top X v
          \\;-\\; \\big[v^\\top I v - \\textstyle\\sum_j v_j^2 T_j/V\\big]
          \\;-\\; \\text{(Rayleigh gap)} ,

exact except for the last term, which is :math:`\\ge 0`.  The attenuation removes a fixed
*fraction* of the signal, so it scales with :math:`\\lambda_{\\text{mid}} - 1`; the
off-diagonal injection is a fixed *amount* that does not.  Under the null the amount wins
(inflation); under a strong real signal the fraction wins (deflation).  Whether the
off-diagonal injection raises or lowers the statistic depends on the alignment
:math:`(\\sum_j v_j)^2` between the leading eigenvector and the all-ones direction along
which the injection points.

Nothing here is fitted.  Every quantity is computed on the same bootstrap windows the
permutation-null experiment uses, from the same random stream.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import scipy.stats as st

from .ranking import (VARIANTS, jitter_break_ties, lmax_idiom, lmax_midranks,
                      lmax_ordinal)

__all__ = ["FULL_PERMUTATION_VARIANTS", "rank_gram_decomposition",
           "decompose_window_block", "dependent_window_decomposition"]

#: Variants whose ranks are a full permutation of ``1..w`` (midranks are not).
FULL_PERMUTATION_VARIANTS = ('idiom', 'randomized', 'ordinal')


def _ranks(X, rng_jitter):
    """Ranks of every variant, 1-based, float64, shape ``(B, w, K)``."""
    Xj = jitter_break_ties(X, rng_jitter)
    return {
        'midranks': st.rankdata(X, axis=1, method='average').astype(np.float64),
        'idiom': np.argsort(np.argsort(X, axis=1), axis=1).astype(np.float64) + 1.0,
        'randomized': np.argsort(np.argsort(Xj, axis=1), axis=1).astype(np.float64) + 1.0,
        'ordinal': st.rankdata(X, axis=1, method='ordinal').astype(np.float64),
    }, Xj


def _gram(A, B, scale):
    """``A^T B / scale`` per window, on one contiguous numerical path."""
    A = np.ascontiguousarray(A)
    B = np.ascontiguousarray(B)
    return np.einsum('bwi,bwj->bij', A, B, optimize=True) / scale


def rank_gram_decomposition(X, rng_jitter):
    """Exact split ``R = S + X + I`` of every full-permutation variant.

    Parameters
    ----------
    X : ndarray of shape (B, w, K)
        Windows of observations, possibly with ties.
    rng_jitter : numpy.random.Generator
        Stream used only to break ties for the randomised variant.

    Returns
    -------
    dict
        ``'S'`` : attenuated signal matrix, shape ``(B, K, K)``, common to all variants;
        ``'X_<variant>'``, ``'I_<variant>'`` : cross and injected matrices;
        ``'ranks_<variant>'`` : the ranks themselves (1-based, float);
        ``'midranks'`` : the midranks; ``'v'`` : leading unit eigenvector of the
        midrank correlation matrix, shape ``(B, K)``; ``'lam_midranks'``;
        ``'X_jittered'`` : the jittered data the randomised variant was ranked on.

    Notes
    -----
    ``S + X_v + I_v`` equals the correlation matrix of variant ``v``'s ranks to
    rounding, because the ranks are a full permutation and their centred squared
    norm is exactly ``w V``.  The midrank correlation matrix is built on the same
    numerical path as :func:`tiespectra.ranking.lmax_midranks`.
    """
    B, w, K = X.shape
    V = (w * w - 1) / 12.0
    ranks, Xj = _ranks(X, rng_jitter)
    m = ranks['midranks']
    mc = m - m.mean(axis=1, keepdims=True)
    Z = np.ascontiguousarray(mc / (np.linalg.norm(mc, axis=1, keepdims=True) + 1e-300))
    C_mid = np.einsum('bwi,bwj->bij', Z, Z, optimize=True)
    evals, evecs = np.linalg.eigh(C_mid)
    out = {'S': _gram(mc, mc, w * V), 'midranks': m, 'v': evecs[:, :, -1],
           'lam_midranks': evals[:, -1], 'X_jittered': Xj}
    for name in FULL_PERMUTATION_VARIANTS:
        d = ranks[name] - m                       # centred: both have mean (w+1)/2
        Xc = _gram(mc, d, w * V)
        out[f'X_{name}'] = Xc + np.swapaxes(Xc, 1, 2)
        out[f'I_{name}'] = _gram(d, d, w * V)
        out[f'ranks_{name}'] = ranks[name]
    return out


def decompose_window_block(X, rng_jitter):
    """Per-window scalars of the decomposition for one block of windows.

    Parameters
    ----------
    X : ndarray of shape (B, w, K)
        Windows of observations.
    rng_jitter : numpy.random.Generator
        Stream used only to break ties for the randomised variant.

    Returns
    -------
    dict of ndarray, each of shape (B,)
        ``lam_<variant>`` for the four variants (computed with the package's own
        statistic functions, so they agree bitwise with the other experiments);
        ``signal_attenuated`` = ``v'Sv``; ``tie_share`` = mean over columns of
        ``T_j / V``; ``alignment`` = ``(sum_j v_j)^2``; and per full-permutation
        variant ``cross_<v>`` = ``v'Xv``, ``inject_<v>`` = ``v'Iv``,
        ``inject_offdiag_<v>`` = ``v'Iv`` minus the v-weighted tie share (the signed
        part of the injection), ``tie_share_v`` = ``sum_j v_j^2 T_j/V``,
        ``attenuation_net`` = ``lam_midranks - v'Sv - tie_share_v``,
        ``rayleigh_<v>`` = their sum with the signal, ``trend_<v>`` = mean over
        columns of the correlation between the ranks and the position index, and
        ``trend2_<v>`` = mean of its square.
    """
    B, w, K = X.shape
    V = (w * w - 1) / 12.0
    dec = rank_gram_decomposition(X, rng_jitter)
    v = dec['v']
    mc = dec['midranks'] - dec['midranks'].mean(axis=1, keepdims=True)

    def quad(M):
        return np.einsum('bi,bij,bj->b', v, M, v)

    out = {
        'lam_midranks': lmax_midranks(X),
        'lam_idiom': lmax_idiom(X),
        'lam_randomized': lmax_idiom(dec['X_jittered']),
        'lam_ordinal': lmax_ordinal(X),
        'signal_attenuated': quad(dec['S']),
        'tie_share': 1.0 - (mc ** 2).sum(axis=1).mean(axis=1) / (w * V),
        'alignment': v.sum(axis=1) ** 2,
    }
    # v-weighted tie share sum_j v_j^2 T_j / V: the diagonal of every I_variant on v.
    out['tie_share_v'] = ((v ** 2) * (1.0 - (mc ** 2).sum(axis=1) / (w * V))).sum(axis=1)
    out['attenuation_net'] = out['lam_midranks'] - out['signal_attenuated'] - out['tie_share_v']
    idx = np.arange(w, dtype=np.float64) - (w - 1) / 2.0
    idx_norm = np.sqrt((idx ** 2).sum())
    for name in FULL_PERMUTATION_VARIANTS:
        out[f'cross_{name}'] = quad(dec[f'X_{name}'])
        out[f'inject_{name}'] = quad(dec[f'I_{name}'])
        out[f'inject_offdiag_{name}'] = out[f'inject_{name}'] - out['tie_share_v']
        out[f'rayleigh_{name}'] = (out['signal_attenuated'] + out[f'cross_{name}']
                                   + out[f'inject_{name}'])
        rc = dec[f'ranks_{name}'] - dec[f'ranks_{name}'].mean(axis=1, keepdims=True)
        t = ((rc * idx[None, :, None]).sum(axis=1)
             / (np.sqrt((rc ** 2).sum(axis=1)) * idx_norm + 1e-300))
        out[f'trend_{name}'] = t.mean(axis=1)
        out[f'trend2_{name}'] = (t ** 2).mean(axis=1)
    return out


def dependent_window_decomposition(data, K, w, n_perm, threshold, rng, rng_jitter,
                                   block: int = 100):
    """Four variants on the same bootstrap windows, dependent and permuted, decomposed.

    Parameters
    ----------
    data : ndarray of shape (n_rows, K)
        Real observations, e.g. Likert responses.
    K, w : int
        Window geometry; ``K`` must match ``data.shape[1]``.
    n_perm : int
        Number of windows (each is used once unpermuted and once permuted).
    threshold : float
        Calibrated critical value for the permutation-null rates.
    rng : numpy.random.Generator
        Main stream.  It is consumed in exactly the order of
        :func:`tiespectra.simulate.permutation_null_fpr` (window rows, then the
        permutation), so seeding it identically reproduces that experiment's
        windows, its idiom and midrank rates and its dependent-window means to
        the last digit.  That agreement is the gate of the experiment.
    rng_jitter : numpy.random.Generator
        Separate stream for the randomised variant, so that adding a variant
        does not move the main stream.
    block : int, default 100
        Windows per block.

    Returns
    -------
    dict
        ``'windows'`` : :class:`pandas.DataFrame`, one row per dependent window with
        every scalar of :func:`decompose_window_block`;
        ``'summary'`` : one row per variant (means, paired standard errors, the
        deficit against midranks, the Rayleigh gap, the fraction of windows on
        which the bound holds, and the permutation-null rate and mean);
        ``'ingredients'`` : one row with the window-level ingredients of the
        first-order prediction (tie share, alignment, predicted attenuation);
        ``'null'`` : dict with ``fpr_<variant>``, ``hits_<variant>``,
        ``mean_lmax_null_<variant>``.
    """
    assert data.shape[1] == K, 'K must match the number of columns of data'
    per_window = []
    hits = {name: 0 for name in VARIANTS}
    null_lam = {name: [] for name in VARIANTS}
    for done in range(0, n_perm, block):
        b = min(block, n_perm - done)
        blk = data[rng.integers(0, data.shape[0], size=(b, w))]
        per_window.append(pd.DataFrame(decompose_window_block(blk, rng_jitter)))
        perm = np.take_along_axis(
            blk, np.argsort(rng.random((b, w, K)), axis=1), axis=1)
        lam = {'idiom': lmax_idiom(perm), 'midranks': lmax_midranks(perm),
               'randomized': lmax_idiom(jitter_break_ties(perm, rng_jitter)),
               'ordinal': lmax_ordinal(perm)}
        for name in VARIANTS:
            hits[name] += int((lam[name] > threshold).sum())
            null_lam[name].append(lam[name])
    WIN = pd.concat(per_window, ignore_index=True)
    assert len(WIN) == n_perm, f'expected {n_perm} windows, produced {len(WIN)}'
    n = len(WIN)
    se = lambda x: float(np.std(x, ddof=1) / np.sqrt(n))     # noqa: E731
    null = {}
    for name in VARIANTS:
        null[f'fpr_{name}'] = hits[name] / n_perm
        null[f'hits_{name}'] = hits[name]
        null[f'mean_lmax_null_{name}'] = float(np.concatenate(null_lam[name]).mean())
    rows = []
    for name in VARIANTS:
        lam_v = WIN[f'lam_{name}']
        deficit = WIN['lam_midranks'] - lam_v
        row = {'variant': name,
               'mean lmax (dependent windows)': float(lam_v.mean()),
               'SE': se(lam_v),
               'deficit vs midranks': float(deficit.mean()),
               'SE deficit (paired)': se(deficit),
               'null FPR': null[f'fpr_{name}'],
               'null mean lmax': null[f'mean_lmax_null_{name}']}
        if name in FULL_PERMUTATION_VARIANTS:
            gap = lam_v - WIN[f'rayleigh_{name}']
            row.update({
                'signal attenuated (v\'Sv)': float(WIN['signal_attenuated'].mean()),
                'cross (v\'Xv)': float(WIN[f'cross_{name}'].mean()),
                'injected (v\'Iv)': float(WIN[f'inject_{name}'].mean()),
                'injected off-diagonal (v\'Iv - v-weighted T/V)':
                    float(WIN[f'inject_offdiag_{name}'].mean()),
                'Rayleigh bound': float(WIN[f'rayleigh_{name}'].mean()),
                'Rayleigh gap (lmax - bound)': float(gap.mean()),
                'fraction of windows with lmax >= bound': float((gap >= -1e-9).mean()),
                'fraction of windows below midranks': float((deficit > 0).mean()),
                'index trend (mean over columns)': float(WIN[f'trend_{name}'].mean()),
                'index trend squared (mean over columns)':
                    float(WIN[f'trend2_{name}'].mean()),
            })
        rows.append(row)
    SUMMARY = pd.DataFrame(rows)
    ING = pd.DataFrame([{
        'K': K, 'w': w, 'windows': n,
        'mean lmax midranks': float(WIN['lam_midranks'].mean()),
        'tie share T/V (mean over columns and windows)': float(WIN['tie_share'].mean()),
        'tie share T/V (min over windows)': float(WIN['tie_share'].min()),
        'tie share T/V (max over windows)': float(WIN['tie_share'].max()),
        'predicted attenuation T/V*(lmax_mid-1)':
            float((WIN['tie_share'] * (WIN['lam_midranks'] - 1)).mean()),
        'measured attenuation gross (lmax_mid - v\'Sv)':
            float((WIN['lam_midranks'] - WIN['signal_attenuated']).mean()),
        'v-weighted tie share (sum v_j^2 T_j/V)': float(WIN['tie_share_v'].mean()),
        'measured attenuation net of diagonal (lmax_mid - v\'Sv - v-weighted T/V)':
            float(WIN['attenuation_net'].mean()),
        'alignment (sum v)^2 (mean)': float(WIN['alignment'].mean()),
        'alignment (sum v)^2 (median)': float(WIN['alignment'].median()),
        'fraction of windows with alignment < 1': float((WIN['alignment'] < 1).mean()),
        'null mean lmax midranks': null['mean_lmax_null_midranks'],
    }])
    return {'windows': WIN, 'summary': SUMMARY, 'ingredients': ING, 'null': null}
