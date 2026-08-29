# -*- coding: utf-8 -*-
"""The spectral threshold that the tie-breaking failure is measured against.

This paper is not about the threshold -- it is about what a ranking idiom does
to the data before the threshold is ever applied.  A threshold is nevertheless
needed to express the damage in the only unit practitioners care about: the
realised false-positive rate at a stated nominal level.

The threshold used here is the calibrated one from the companion paper,

.. math:: n_{\\mathrm{eff}} = w\\left(1 + \\frac{c}{K}\\right), \\quad c = 3.581,

substituted into Johnstone's centering and scaling.  Two remarks keep this
honest:

* Nothing in the tie results depends on which calibrated threshold is used.
  With midranks the level sits at nominal; with the idiom on binary data the
  mean :math:`\\lambda_{\\max}` reaches 9.5 against thresholds near 2.2, so the
  failure is threshold-independent by a factor of four.  The calibrated
  threshold is used because an uncalibrated one would confound this paper's
  effect with the companion paper's defect.
* The constant is imported as a number, not as a dependency: this repository
  does not import the companion package.

References
----------
Johnstone, I. M. (2001). On the distribution of the largest eigenvalue in
principal components analysis. *Annals of Statistics*, 29(2), 295--327.
"""

from __future__ import annotations

import numpy as np

__all__ = ["C_CALIBRATED", "mu_johnstone", "sigma_johnstone", "neff_threshold"]

#: Calibration constant of the companion paper, used here only to place the
#: threshold at its nominal level.  Recorded value, not re-fitted.
C_CALIBRATED = 3.581


def mu_johnstone(n, p):
    """Johnstone centering constant :math:`(\\sqrt{n-1}+\\sqrt{p})^2 / n`.

    Parameters
    ----------
    n : float or array_like
        Effective number of observations.
    p : float or array_like
        Number of variables.

    Returns
    -------
    float or ndarray
        The centering constant.
    """
    return ((np.sqrt(n - 1) + np.sqrt(p)) ** 2) / n


def sigma_johnstone(n, p):
    """Johnstone scaling constant.

    Parameters
    ----------
    n : float or array_like
        Effective number of observations.
    p : float or array_like
        Number of variables.

    Returns
    -------
    float or ndarray
        The scaling constant.
    """
    return ((np.sqrt(n - 1) + np.sqrt(p))
            * (1 / np.sqrt(n - 1) + 1 / np.sqrt(p)) ** (1 / 3)) / n


def neff_threshold(K, w, c, crit):
    """Calibrated critical value for :math:`\\lambda_{\\max}` of a correlation matrix.

    Parameters
    ----------
    K : int
        Number of variables.
    w : int
        Window length.
    c : float
        Calibration constant, normally :data:`C_CALIBRATED`.
    crit : float
        Tracy--Widom quantile at the nominal level, ``tw.ppf(1 - alpha)``.

    Returns
    -------
    float
        The threshold on the scale where the spectrum sums to ``K``.
    """
    n = w * (1.0 + c / K)
    return mu_johnstone(n, K) + sigma_johnstone(n, K) * crit
