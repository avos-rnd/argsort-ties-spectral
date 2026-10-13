# -*- coding: utf-8 -*-
"""The spectral threshold that the tie-breaking failure is measured against.

The paper examines how positional tie-breaking changes the correlation matrix
used for representation construction and component selection. This threshold
expresses the original scans as false-positive rates at a stated nominal level;
the exact rank decomposition and invariance checks do not require it.

The threshold used here is the calibrated one from the companion paper,

.. math:: n_{\\mathrm{eff}} = w\\left(1 + \\frac{c}{K}\\right), \\quad c = 3.581,

substituted into Johnstone's centering and scaling. Its scope is explicit:

* The original scans use adjacent midrank controls to check the realized level
  on each tested design. Rates depend on the chosen threshold; the measured
  control does not establish calibration for every discrete margin.
* Recalibrating each ranking on its own null can restore Type I error control,
  but does not restore the intended midrank statistic or its invariances.
  The later experiments measure sign-dependent power gains and losses, and
  component-selection failures, after this recalibration.
* The empirical and permutation recalibration experiments and parallel analysis
  use their own references, independently of the companion constant.
* The constant is recorded locally as a number, not re-fitted here; this
  repository does not import the companion package.

References
----------
Johnstone, I. M. (2001). On the distribution of the largest eigenvalue in
principal components analysis. *Annals of Statistics*, 29(2), 295--327.
"""

from __future__ import annotations

import numpy as np

__all__ = ["C_CALIBRATED", "mu_johnstone", "sigma_johnstone", "neff_threshold"]

#: Frozen empirical constant of the companion calibration, checked by midrank
#: controls in the original scans. Own-null recalibration and parallel-analysis
#: references do not use it. Recorded value, not re-fitted here.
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
