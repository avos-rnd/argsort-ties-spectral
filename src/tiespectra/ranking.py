# -*- coding: utf-8 -*-
"""Four ways to break ties, and what each does to a spectral statistic.

The object of study
-------------------
Ranking by sorting requires an answer to a question the mathematics never asks:
when two values are equal, which one comes first?  No API contract fixes the
answer -- it is decided by whichever sorting algorithm happens to run, several
layers below the user's code.  On continuous data the question never arises,
which is exactly why the failure documented here stayed invisible: every test
on clean synthetic data passes.

The mechanism in three sentences
--------------------------------
When values repeat, a *stable* sort places equal elements in order of
occurrence, so within every group of tied values the rank increases with time.
All :math:`K` columns share the same time axis, so every column acquires the
same slowly rising component -- the pipeline has manufactured a common factor
out of nothing.  A statistic whose entire job is to detect common factors
(:math:`\\lambda_{\\max}`) then fires, not because the data are synchronised but
because the ranking code made them so.

The four variants
-----------------
``idiom``
    ``argsort(argsort(x))`` -- the tutorial one-liner.  Its behaviour on ties
    is delegated to the sort kernel and therefore varies by CPU
    microarchitecture; see :mod:`tiespectra.sortprobe`.
``midranks``
    ``rankdata(..., method='average')`` -- the textbook Spearman convention.
    Tied values get the average of the positions they occupy, so no order of
    occurrence, and hence no time index, can enter.  This is the fix.
``randomized``
    Ties broken uniformly at random (implemented by adding a tiny random
    jitter).  Restores the exact permutation null; the classical remedy of
    Putter (1955).
``ordinal``
    ``rankdata(..., method='ordinal')``, which is what
    ``pandas.rank(method='first')`` computes.  A fully *deterministic* version
    of the idiom: the same error, but reproducible bit-for-bit on every
    platform -- and, as measured here, a worse one.

The design separates a property of the *method* (ranking under ties) from a
property of the *implementation* (which kernel sorted the array).  Without all
four variants on identical data that distinction cannot be made.

References
----------
Kendall, M. G. (1945). The treatment of ties in ranking problems.
*Biometrika*, 33(3), 239--251.

Putter, J. (1955). The treatment of ties in some nonparametric tests.
*Annals of Mathematical Statistics*, 26(3), 368--386.
"""

from __future__ import annotations

import numpy as np
import scipy.stats as st

__all__ = ["lmax_idiom", "lmax_midranks", "lmax_ordinal", "eig_idiom",
           "VARIANTS", "index_trend", "jitter_break_ties", "lmax_idiom_kind",
           "mean_abs_correlation"]


def _spectrum_from_ranks(R):
    """Centre, normalise and return the eigenvalues of the rank Gram matrix.

    Parameters
    ----------
    R : ndarray of shape (B, w, K)
        Rank matrix, float.

    Returns
    -------
    ndarray of shape (B, K)
        Eigenvalues in ascending order; the spectrum sums to ``K``.

    Notes
    -----
    The ``1e-300`` guard on the norm covers a constant column, which occurs in
    practice on binary data with an extreme window.
    """
    R = R - R.mean(axis=1, keepdims=True)
    R = R / (np.linalg.norm(R, axis=1, keepdims=True) + 1e-300)
    # `rankdata` returns a non-contiguous array while `argsort` returns a contiguous one, and
    # `einsum(optimize=True)` contracts them in different orders -- so without this the four
    # variants would run down different numerical paths and differ in the last bit for reasons
    # that have nothing to do with tie-breaking. Forcing one layout costs nothing and removes a
    # machine-dependent path this paper does not intend to measure.
    R = np.ascontiguousarray(R)
    return np.linalg.eigvalsh(np.einsum('bwi,bwj->bij', R, R, optimize=True))


def eig_idiom(X):
    """Full spectrum via the ``argsort(argsort(x))`` idiom.

    Parameters
    ----------
    X : ndarray of shape (B, w, K)
        Windows of observations.

    Returns
    -------
    ndarray of shape (B, K)
        Eigenvalues in ascending order.

    Notes
    -----
    Exactly correct on continuous data.  On tied data the result depends on the
    sort kernel selected at run time for the array length in question -- see
    :func:`tiespectra.sortprobe.stability_probe`.
    """
    R = np.argsort(np.argsort(X, axis=1), axis=1).astype(np.float64)
    return _spectrum_from_ranks(R)


def lmax_idiom(X):
    """Largest eigenvalue via the ``argsort(argsort(x))`` idiom.

    Parameters
    ----------
    X : ndarray of shape (B, w, K)
        Windows of observations.

    Returns
    -------
    ndarray of shape (B,)
        Largest eigenvalue per window.
    """
    return eig_idiom(X)[:, -1]


def lmax_midranks(X):
    """Largest eigenvalue with midranks -- the textbook Spearman convention.

    Parameters
    ----------
    X : ndarray of shape (B, w, K)
        Windows of observations, possibly with ties.

    Returns
    -------
    ndarray of shape (B,)
        Largest eigenvalue per window.

    Notes
    -----
    This is the fix.  Across every platform, sort kernel and library version
    tested, the realised *level* it produces is identical to the last digit, and
    it stays at nominal on data where the idiom reaches 100 % false alarms.  The
    underlying eigenvalues agree to within one unit in the last place rather than
    bitwise: summation order in the Gram product still depends on the BLAS, which
    is a different mechanism from the one this package measures and does not move
    any reported rate.
    """
    R = st.rankdata(X, axis=1, method='average').astype(np.float64)
    return _spectrum_from_ranks(R)[:, -1]


def lmax_ordinal(X):
    """Largest eigenvalue with ordinal ranks -- the deterministic twin of the idiom.

    Parameters
    ----------
    X : ndarray of shape (B, w, K)
        Windows of observations.

    Returns
    -------
    ndarray of shape (B,)
        Largest eigenvalue per window.

    Notes
    -----
    ``rankdata(method='ordinal')`` and ``pandas.rank(method='first')`` compute
    the same thing: ties are ordered strictly by position.  Its code path is a
    stable argsort followed by a deterministic scatter, with no SIMD kernel
    involved, which is why it is bitwise identical across platforms *and*
    library versions -- and why it fails harder than the unstable idiom: the
    injected time component is never partially scrambled.
    """
    R = st.rankdata(X, axis=1, method='ordinal').astype(np.float64)
    return _spectrum_from_ranks(R)[:, -1]


def jitter_break_ties(X, rng, scale: float = 1e-6):
    """Break ties at random by adding negligible jitter.

    Parameters
    ----------
    X : ndarray
        Data, typically integer-valued levels cast to float.
    rng : numpy.random.Generator
        Source of randomness.
    scale : float, default 1e-6
        Jitter amplitude.  It must be far smaller than the spacing between
        distinct levels (1 for integer levels) so that only *ties* are
        affected, and far larger than the float64 resolution of the data
        values so that the jitter is not lost to rounding.

    Returns
    -------
    ndarray
        Data with ties resolved randomly.

    Notes
    -----
    This restores the exact permutation null: with ties broken independently of
    the time index, the induced column permutation is again uniform, and the
    statistic recovers its nominal level.  It is the classical remedy, and it
    costs one line.
    """
    return X + rng.random(X.shape) * scale


#: Canonical variant labels, in the order used by the experiments and figures.
VARIANTS = ('idiom', 'midranks', 'randomized', 'ordinal')


def index_trend(x, ranks):
    """Correlation between ranks and the time index -- the injected component.

    Parameters
    ----------
    x : ndarray of shape (w,)
        The original one-dimensional sample (unused except for length checks;
        kept in the signature so callers pass the pair explicitly).
    ranks : ndarray of shape (w,)
        Ranks produced by one of the variants.

    Returns
    -------
    float
        Pearson correlation of ``ranks`` with ``arange(w)``.  Zero for a
        tie-free or midrank pipeline; positive whenever the tie-breaking rule
        leaks the order of occurrence into the ranks.

    Notes
    -----
    This is the quantity the spiked model consumes: a common trend of size
    :math:`t` in every column is equivalent to an equicorrelation
    :math:`t^2`, whose spike is what :math:`\\lambda_{\\max}` sees.  For ordinal
    ranks on :math:`L` levels the measured trend follows :math:`1/L` closely
    (0.492, 0.334, 0.253, 0.175, 0.126 at :math:`L = 2, 3, 4, 6, 8`), which is
    what makes the explanation parameter-free.
    """
    w = len(ranks)
    assert len(x) == w, 'sample and ranks must have the same length'
    return float(np.corrcoef(np.asarray(ranks, dtype=float),
                             np.arange(w, dtype=float))[0, 1])

def lmax_idiom_kind(X, kind='quicksort'):
    """Largest eigenvalue via the idiom, with the sort algorithm named explicitly.

    Parameters
    ----------
    X : ndarray of shape (B, w, K)
        Windows of observations.
    kind : {'quicksort', 'stable', 'heapsort', 'mergesort'}, default 'quicksort'
        Value passed to :func:`numpy.argsort`. ``'quicksort'`` is NumPy's default and the
        one the idiom gets when nobody thinks about it; ``'stable'`` is what the NumPy
        documentation recommends when ties matter.

    Returns
    -------
    ndarray of shape (B,)
        Largest eigenvalue per window.

    Notes
    -----
    This exists to test the official advice rather than argue with it. Requesting a stable
    sort makes the tie order *specified* -- and specified as the order of occurrence, which
    is exactly the ordinal ranking of :func:`lmax_ordinal`, the variant that fails hardest.
    Reproducibility and correctness come apart here: the documented, reproducible choice is
    the worse one statistically.
    """
    R = np.argsort(np.argsort(X, axis=1, kind=kind), axis=1, kind=kind).astype(np.float64)
    return _spectrum_from_ranks(R)[:, -1]


def mean_abs_correlation(X, rank_fn=None):
    """Mean absolute off-diagonal correlation -- a second, non-spectral statistic.

    Parameters
    ----------
    X : ndarray of shape (B, w, K)
        Windows of observations.
    rank_fn : callable, optional
        Ranking applied before correlating; defaults to the idiom. Pass
        :func:`scipy.stats.rankdata`-based midranks to obtain the control.

    Returns
    -------
    ndarray of shape (B,)
        Mean of :math:`|r_{ij}|` over the :math:`K(K-1)/2` distinct pairs, per window.

    Notes
    -----
    The paper argues that any statistic sensitive to a component shared across columns
    inherits the defect, and this function exists to test that argument on something that is
    not an eigenvalue. Its null distribution is not calibrated here; the comparison of
    interest is the ratio between the idiom and midranks on identical data, which needs no
    threshold.
    """
    if rank_fn is None:
        R = np.argsort(np.argsort(X, axis=1), axis=1).astype(np.float64)
    else:
        R = rank_fn(X).astype(np.float64)
    R = R - R.mean(axis=1, keepdims=True)
    R = R / (np.linalg.norm(R, axis=1, keepdims=True) + 1e-300)
    R = np.ascontiguousarray(R)          # one numerical path for every variant, as above
    C = np.einsum('bwi,bwj->bij', R, R, optimize=True)
    K = C.shape[1]
    iu = np.triu_indices(K, k=1)
    return np.abs(C[:, iu[0], iu[1]]).mean(axis=1)
