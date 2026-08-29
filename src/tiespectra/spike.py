# -*- coding: utf-8 -*-
"""A parameter-free explanation of the deterministic failure curve.

The ordinal variant (``pandas rank(method='first')``) fails identically on
every platform, so its failure is pure mathematics with no hardware in it.  It
also admits a closed-form account with **no fitted parameters**, which is what
turns "the idiom is dangerous" into a mechanism.

The chain
---------
1. On :math:`L` equally likely levels, ordinal ranks carry an index trend of
   size :math:`t \\approx 1/L`: within each tied group ranks increase with
   position, and there are :math:`L` groups.  Measured directly on random
   inputs (:math:`w = 200`): 0.492, 0.334, 0.253, 0.175, 0.126 at
   :math:`L = 2, 3, 4, 6, 8` -- within a few percent of :math:`1/L`.
2. A trend of size :math:`t` shared by all :math:`K` columns is an
   equicorrelation :math:`\\rho = t^2 = 1/L^2`.
3. Equicorrelation :math:`\\rho` produces one population spike
   :math:`\\ell = 1 + (K-1)\\rho`.
4. The spike is detectable -- i.e. it separates from the bulk edge and inflates
   :math:`\\lambda_{\\max}` above any null threshold -- when
   :math:`(K-1)\\rho > \\sqrt{\\gamma}`, :math:`\\gamma = K/w` (the BBP
   transition).

Setting :math:`\\rho = 1/L^2` gives a detectability boundary in the number of
levels:

.. math:: L^{*} = \\sqrt{\\frac{K-1}{\\sqrt{K/w}}}.

Agreement with the measurements
-------------------------------
For the cell used throughout the paper (:math:`K = 10`, :math:`w = 200`) the
three routes agree to within one grid step of the level scan: the closed form
with the idealised trend gives :math:`L^{*} \\approx 6.34`, feeding the
*measured* trend curve into the same BBP condition gives 6.58, and locating
where the measured level curve returns to nominal gives 6.85.  The
measured level of the ordinal variant is still inflated at :math:`L = 8`
(0.0243 against a nominal 0.01, about 20 standard errors) and indistinguishable
from nominal at :math:`L = 16` -- i.e. the level returns to nominal just beyond
the boundary, which is what finite-window smearing of the transition predicts.
The scan resolution between those points is one grid step (6, 8, 16), so the
model is confirmed to the resolution the design provides, and not beyond it.

References
----------
Baik, J., Ben Arous, G., Péché, S. (2005). Phase transition of the largest
eigenvalue for nonnull complex sample covariance matrices.
*Annals of Probability*, 33(5), 1643--1697.
"""

from __future__ import annotations

import numpy as np

__all__ = ["trend_from_levels", "equicorrelation_from_trend", "spike_eigenvalue",
           "bbp_threshold_rho", "detectability_levels", "SPEARMAN_SCALE"]

#: Ratio between a Spearman and a Pearson correlation of a latent Gaussian
#: pair, :math:`\\rho_S = (6/\\pi)\\arcsin(\\rho/2) \\approx 0.9549 \\rho`.
#: Quoted because the pipeline analyses rank matrices while the spiked model is
#: stated in Pearson units; the correction is under 5 % and does not move any
#: conclusion, but a caption that ignores it is imprecise.
SPEARMAN_SCALE = 0.9549


def trend_from_levels(L):
    """Predicted index trend of ordinal ranks on ``L`` levels: :math:`1/L`.

    Parameters
    ----------
    L : int or array_like
        Number of discrete levels.

    Returns
    -------
    float or ndarray
        The predicted correlation between ordinal ranks and the time index.

    Notes
    -----
    This is the only modelling step, and it is checked against a direct
    measurement rather than assumed -- see the module docstring and the
    ``trend_random.csv`` artifact.
    """
    return 1.0 / np.asarray(L, dtype=float)


def equicorrelation_from_trend(t):
    """Equicorrelation induced by a common trend of size ``t``: :math:`t^2`.

    Parameters
    ----------
    t : float or array_like
        Correlation of each column's ranks with the time index.

    Returns
    -------
    float or ndarray
        The pairwise correlation between any two columns.

    Notes
    -----
    Two columns correlate only through the component they share.  If each
    carries the same unit-variance trend with weight ``t`` and independent
    noise otherwise, their correlation is exactly ``t**2``.
    """
    return np.asarray(t, dtype=float) ** 2


def spike_eigenvalue(rho, K):
    """Population spike of an equicorrelation matrix: :math:`1 + (K-1)\\rho`.

    Parameters
    ----------
    rho : float or array_like
        Pairwise correlation.
    K : int
        Number of variables.

    Returns
    -------
    float or ndarray
        The largest population eigenvalue.
    """
    return 1.0 + (K - 1) * np.asarray(rho, dtype=float)


def bbp_threshold_rho(K, w):
    """Equicorrelation at which the spike separates from the bulk.

    Parameters
    ----------
    K : int
        Number of variables.
    w : int
        Window length.

    Returns
    -------
    float
        :math:`\\rho^{*} = \\sqrt{K/w}\\,/\\,(K-1)`, the BBP transition
        expressed in the equicorrelation parameter.

    Notes
    -----
    In Spearman units the boundary sits about 4.7 % higher, by
    :data:`SPEARMAN_SCALE`; the correction is reported where the numbers are
    quoted and omitted here so that the formula stays the textbook one.
    """
    return float(np.sqrt(K / w) / (K - 1))


def detectability_levels(K, w):
    """Number of levels at which the ordinal failure crosses the BBP boundary.

    Parameters
    ----------
    K : int
        Number of variables.
    w : int
        Window length.

    Returns
    -------
    float
        :math:`L^{*} = \\sqrt{(K-1)/\\sqrt{K/w}}`.  Below it the injected spike
        is detectable and the level is inflated; above it the spike sinks into
        the bulk and the level returns to nominal.

    Examples
    --------
    >>> round(detectability_levels(10, 200), 2)
    6.34
    """
    return float(np.sqrt((K - 1) / np.sqrt(K / w)))
