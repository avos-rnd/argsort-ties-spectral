# -*- coding: utf-8 -*-
"""Experiments: level scan over discreteness, failure map, permutation nulls.

Everything here runs on the CPU on purpose.  The tie-breaking semantics of
``np.argsort`` *are* the object of study; a GPU sort would substitute different
semantics and quietly answer a different question.

Three designs
-------------
:func:`tie_level_scan`
    How the failure decays as data get less coarse.  Discrete uniform data on
    :math:`L` levels, :math:`L = 2 \\ldots 64`, all four tie-breaking variants
    on identical draws.  This is where "binary data are catastrophic" turns
    into a curve with a boundary, and where the Likert zone (:math:`L = 5`)
    can be located.
:func:`failure_map`
    Whether the failure is one accident of geometry.  A grid over
    :math:`(K, w)` on binary data with the midrank control computed in every
    cell.  The control is the paper's only hard gate: midranks must hold the
    nominal level everywhere, and they do, bitwise, on every platform.
:func:`permutation_null_fpr`
    A field test on real data.  Permuting each column of a real window
    independently destroys the dependence between items while preserving their
    real, skewed margins -- so the null is true by construction and any alarm
    is a false alarm.
"""

from __future__ import annotations

import numpy as np

from .ranking import lmax_idiom, lmax_midranks, lmax_ordinal, jitter_break_ties

__all__ = ["DEFAULT_BATCH", "VARIANT_FUNCTIONS", "simulate_discrete_lmax",
           "tie_level_scan", "failure_map", "permutation_null_fpr"]

#: Windows generated per inner block; affects memory only, not results.
DEFAULT_BATCH = 1000

#: Statistic used by each variant.  ``randomized`` reuses the idiom, because
#: after jittering there are no ties left for the kernel to mishandle -- which
#: is precisely the point of that variant.
VARIANT_FUNCTIONS = {
    'idiom': lmax_idiom,
    'midranks': lmax_midranks,
    'randomized': lmax_idiom,
    'ordinal': lmax_ordinal,
}


def simulate_discrete_lmax(K, w, n_levels, n, rng, variant,
                           batch: int = DEFAULT_BATCH):
    """Simulate :math:`\\lambda_{\\max}` on discrete uniform data under the null.

    Parameters
    ----------
    K, w : int
        Window geometry.
    n_levels : int
        Number of discrete levels ``L``; the data are uniform on
        ``0 .. L-1`` and independent across columns, so the null of no
        synchronisation holds exactly.
    n : int
        Number of windows.
    rng : numpy.random.Generator
        Source of randomness.
    variant : {'idiom', 'midranks', 'randomized', 'ordinal'}
        Tie-breaking variant.
    batch : int, default :data:`DEFAULT_BATCH`
        Windows per block.

    Returns
    -------
    ndarray of shape (n,)
        Simulated largest eigenvalues.

    Notes
    -----
    The loop is written as a ``for`` over block offsets rather than a ``while``
    on a counter: an indentation slip in the ``while`` form once produced an
    infinite loop that consumed a full run, and the ``for`` form removes that
    class of error entirely.
    """
    fn = VARIANT_FUNCTIONS[variant]
    out = []
    for done in range(0, n, batch):
        b = min(batch, n - done)
        X = rng.integers(0, n_levels, size=(b, w, K)).astype(np.float64)
        if variant == 'randomized':
            X = jitter_break_ties(X, rng)
        out.append(fn(X))
    values = np.concatenate(out)
    assert values.size == n, f'expected {n} draws, produced {values.size}'
    return values


def tie_level_scan(K, w, levels, n, threshold, seed, variants=None,
                   batch: int = DEFAULT_BATCH, verbose: bool = True):
    """Realised level of each variant as a function of the number of levels.

    Parameters
    ----------
    K, w : int
        Window geometry.
    levels : sequence of int
        Numbers of discrete levels to scan, e.g. ``[2, 3, 4, 6, 8, 16, 64]``.
    n : int
        Windows per cell.
    threshold : float
        Calibrated critical value from :func:`tiespectra.threshold.neff_threshold`.
    seed : int
        Base seed.  Each ``(L, variant)`` cell gets its own stream so that
        adding a variant or a level does not shift the others.
    variants : sequence of str, optional
        Defaults to all four.
    batch : int, default :data:`DEFAULT_BATCH`
        Windows per block.
    verbose : bool, default True
        Print each row as it completes.

    Returns
    -------
    list of dict
        One record per level, with the realised rate under each variant.

    Notes
    -----
    The four variants see *statistically* identical data, not identical draws:
    each has its own stream, so a coincidence in one cell cannot be blamed on a
    shared sample.  What is shared is the design, which is what allows the
    comparison to attribute differences to the tie-breaking rule.
    """
    from .metrics import fpr

    variants = tuple(variants or VARIANT_FUNCTIONS)
    rows = []
    for L in levels:
        rec = {'levels': L}
        for vi, name in enumerate(variants):
            rng = np.random.default_rng([seed, 32, L, vi])
            values = np.sort(simulate_discrete_lmax(K, w, L, n, rng, name, batch))
            rec[name] = fpr(values, threshold)
        rows.append(rec)
        if verbose:
            print('  L={:>3}: '.format(L)
                  + ' | '.join(f'{v} {rec[v]:.5f}' for v in variants), flush=True)
    return rows


def failure_map(K_values, w_values, n, seed, crit, c, alpha,
                batch: int = DEFAULT_BATCH, verbose: bool = True):
    """Grid of realised levels on binary data: idiom against the midrank control.

    Parameters
    ----------
    K_values, w_values : sequence of int
        Grid axes.
    n : int
        Windows per cell.
    seed : int
        Base seed; every ``(K, w, variant)`` cell gets its own stream.
    crit : float
        Tracy--Widom quantile at the nominal level.
    c : float
        Calibration constant for the threshold.
    alpha : float
        Nominal level, kept for reporting.
    batch : int, default :data:`DEFAULT_BATCH`
        Windows per block.
    verbose : bool, default True
        Print each cell as it completes.

    Returns
    -------
    list of dict
        One record per cell: geometry, threshold, realised rate and mean
        :math:`\\lambda_{\\max}` for both variants.

    Notes
    -----
    Recording the mean :math:`\\lambda_{\\max}` alongside the rate is what makes
    the result threshold-independent: on binary data the idiom drives the mean
    to about 9.5 against thresholds near 2.2, so no plausible recalibration of
    the threshold could rescue the test.
    """
    from .metrics import fpr
    from .threshold import neff_threshold

    rows = []
    for K in K_values:
        for w in w_values:
            thr = float(neff_threshold(K, w, c, crit))
            rec = {'K': K, 'w': w, 'threshold': thr, 'alpha': alpha}
            for vi, name in enumerate(('idiom', 'midranks')):
                rng = np.random.default_rng([seed, 33, K, w, vi])
                values = np.sort(simulate_discrete_lmax(K, w, 2, n, rng, name, batch))
                rec[f'FPR {name}'] = fpr(values, thr)
                rec[f'mean lmax {name}'] = float(values.mean())
            rows.append(rec)
            if verbose:
                print(f"  K={K:>3} w={w:>4}: idiom {rec['FPR idiom']:.4f} "
                      f"| midranks {rec['FPR midranks']:.4f}", flush=True)
    return rows


def permutation_null_fpr(data, K, w, n_perm, threshold, rng,
                         block: int = 100):
    """Permutation-null false-alarm rate of each variant on real data.

    Parameters
    ----------
    data : ndarray of shape (n_rows, K)
        Real observations -- e.g. Likert responses.  Rows are sampled with
        replacement to form windows.
    K, w : int
        Window geometry; ``K`` must match ``data.shape[1]``.
    n_perm : int
        Number of permuted windows.
    threshold : float
        Calibrated critical value.
    rng : numpy.random.Generator
        Source of randomness.
    block : int, default 100
        Windows per block.

    Returns
    -------
    dict
        ``fpr_idiom``, ``fpr_midranks`` -- realised rates under the true null;
        ``mean_lmax_idiom``, ``mean_lmax_midranks`` -- mean statistic on the
        *unpermuted* windows, where the dependence is real.

    Notes
    -----
    The two halves answer different questions and both matter.  Under the
    permutation null the idiom **inflates** the statistic, producing false
    alarms.  On unpermuted windows it **deflates** it relative to midranks,
    attenuating a real signal.  A pipeline defect that pushes the statistic in
    opposite directions depending on whether the effect is present is not a
    level shift; it is a corruption of the statistic.

    Window rows are drawn with replacement, so a window contains about one
    duplicated respondent on average.  Duplicates enter both variants
    symmetrically and are destroyed by the permutation in the null, so they
    cannot manufacture the contrast being measured.
    """
    hits = {'idiom': 0, 'midranks': 0}
    dependent = {'idiom': [], 'midranks': []}
    for done in range(0, n_perm, block):
        b = min(block, n_perm - done)
        blk = data[rng.integers(0, data.shape[0], size=(b, w))]
        dependent['idiom'] += list(lmax_idiom(blk))
        dependent['midranks'] += list(lmax_midranks(blk))
        perm = np.take_along_axis(
            blk, np.argsort(rng.random((b, w, K)), axis=1), axis=1)
        hits['idiom'] += int((lmax_idiom(perm) > threshold).sum())
        hits['midranks'] += int((lmax_midranks(perm) > threshold).sum())
    return {
        'fpr_idiom': hits['idiom'] / n_perm,
        'fpr_midranks': hits['midranks'] / n_perm,
        'hits_idiom': hits['idiom'], 'hits_midranks': hits['midranks'],
        'mean_lmax_idiom': float(np.mean(dependent['idiom'])),
        'mean_lmax_midranks': float(np.mean(dependent['midranks'])),
    }
