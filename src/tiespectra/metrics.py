# -*- coding: utf-8 -*-
"""Realised level, confidence intervals, and the log-error metric.

.. note::
   Shared with the companion repository ``correlation-eigenvalue-calibration``
   and copied rather than imported, so that this repository reproduces its
   paper from a single clone.  This paper uses :func:`fpr` and :func:`wilson`
   heavily; the log-error functions are carried along because the claim
   registry needs them.

Original notes follow.

Level, confidence intervals and the canonical log-error metric.

Everything in the paper is judged by how far a *realised* false-positive rate
sits from its nominal level.  Two conventions matter enough to be fixed in
code rather than in prose, because both were once ambiguous and the ambiguity
produced contradictory numbers:

1. **Order of operations in the log-error.**  ``median |log(FPR/alpha)|`` (log
   first, median second) is canonical here.  The reverse order,
   ``|log(median FPR / alpha)|``, lets over- and under-shoots in different
   cells cancel, so it measures the bias of the median cell rather than the
   calibration error.  Both are provided, the wrong one clearly marked.
2. **Noise floor.**  Even a perfect method has a positive log-error at finite
   replicate counts.  Comparing raw log-errors obtained at different budgets
   therefore always flatters the larger run.  :func:`denoise` removes each
   value's own floor before comparison.
"""

from __future__ import annotations

import numpy as np

__all__ = ["fpr", "wilson", "log_error", "log_error_median_first_deprecated",
           "logerr_floor", "denoise"]


def fpr(sorted_lm, thr):
    """Realised false-positive rate: fraction of null draws above a threshold.

    Parameters
    ----------
    sorted_lm : ndarray
        Simulated null values of the statistic, **sorted ascending**.  Sorting
        is the caller's responsibility; it is what makes this an
        :math:`O(\\log n)` lookup instead of an :math:`O(n)` scan, which
        matters because the method comparison calls it millions of times.
    thr : float
        Threshold.

    Returns
    -------
    float
        Fraction of values strictly above ``thr``.

    Notes
    -----
    A ``nan`` threshold makes ``searchsorted`` return the array length, so this
    function silently returns 0.0 -- a level of exactly zero, which then reads
    as a spectacularly conservative method.  Callers that can produce ``nan``
    thresholds must assert finiteness first.
    """
    return 1.0 - np.searchsorted(sorted_lm, thr, side='right') / len(sorted_lm)


def wilson(k, n, z: float = 1.96):
    """Wilson score interval for a binomial proportion.

    Parameters
    ----------
    k : int
        Number of successes (alarms).
    n : int
        Number of trials (simulated windows).
    z : float, default 1.96
        Normal quantile; the default gives a 95 % interval.

    Returns
    -------
    lo, hi : float
        Interval endpoints, clipped to ``[0, 1]``.

    Notes
    -----
    Wald intervals are useless here: the measured rates are of order
    :math:`10^{-4}`, where the Wald interval routinely covers negative values.
    """
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def log_error(fprs, alpha):
    """Canonical log-error of the level: ``median_cells |log(FPR/alpha)|``.

    Parameters
    ----------
    fprs : array_like
        Realised false-positive rates, one per grid cell (or per replicate).
    alpha : float
        Nominal level.

    Returns
    -------
    float
        Median absolute log-ratio.  Symmetric by construction: "twice too many
        alarms" and "twice too few" score identically.

    Notes
    -----
    Rates are floored at :math:`10^{-6}` before the logarithm so that a cell
    with zero observed alarms contributes a large but finite penalty instead of
    an infinity that would swallow the median.
    """
    v = np.asarray(fprs, dtype=float)
    return float(np.median(np.abs(np.log(np.maximum(v, 1e-6) / alpha))))


def log_error_median_first_deprecated(fprs, alpha):
    """Superseded log-error: ``|log(median FPR / alpha)|``.

    .. deprecated::
        Kept only to document the transition between the two definitions and
        to reproduce historical numbers.  Do not use it for conclusions: it
        cancels over- and under-shoots across cells and therefore measures the
        bias of the median cell, not calibration error.

    Parameters
    ----------
    fprs : array_like
        Realised false-positive rates.
    alpha : float
        Nominal level.

    Returns
    -------
    float
        The superseded metric.
    """
    v = np.asarray(fprs, dtype=float)
    return float(abs(np.log(max(np.median(v), 1e-6) / alpha)))


def logerr_floor(n, alpha):
    """Noise floor of the log-error at a given replicate count.

    Parameters
    ----------
    n : int
        Number of simulated windows behind each rate.
    alpha : float
        Nominal level.

    Returns
    -------
    float
        Expected log-error of a *perfect* method, ``0.6745 * s`` where
        ``s = sqrt((1-alpha)/(n*alpha))`` is the relative standard error of the
        rate; 0.6745 is the median of a half-normal in units of its scale.

    Examples
    --------
    >>> round(logerr_floor(20000, 0.01), 4)
    0.0475
    """
    return 0.6745 * np.sqrt((1 - alpha) / (n * alpha))


def denoise(v, floor):
    """Remove a value's own noise floor before comparing across budgets.

    Parameters
    ----------
    v : float
        Measured log-error.
    floor : float
        Its noise floor, from :func:`logerr_floor`.

    Returns
    -------
    float
        :math:`\\sqrt{\\max(v^2 - \\mathrm{floor}^2, 0)}` -- a quadrature
        subtraction, since the measured error is the systematic error and the
        noise added in quadrature.

    Notes
    -----
    Without this step a 2000-replicate run always looks worse than a
    20000-replicate one even when both methods are exactly calibrated, which
    would make cross-mode regression testing meaningless.
    """
    return float(np.sqrt(max(v ** 2 - floor ** 2, 0.0)))
