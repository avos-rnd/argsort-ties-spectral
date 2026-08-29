# -*- coding: utf-8 -*-
"""Tracy--Widom law of order 1 (:math:`F_1`) and its validation anchors.

.. note::
   This module is a deliberate byte-level copy of the same module in the
   companion repository ``correlation-eigenvalue-calibration``.  The two
   repositories are kept independent -- each reproduces its own paper from a
   single clone with no cross-dependency -- and the only mathematics they share
   is this law plus the constant :math:`c = 3.581` that enters the threshold.
   Duplicating ~200 lines is the cheaper price.

The threshold of every test in this package is a quantile of :math:`F_1`, the
Tracy--Widom distribution of orthogonal (real) symmetry class.  No published
implementation is trusted blindly here: the class below integrates the
Painlevé II representation directly and is then checked against *two*
independent published anchors before it may be used.

Why integrate rather than install a package
-------------------------------------------
An early version of this project inherited a fabricated reference table from a
third-party notebook, which silently poisoned every downstream number.  The
project rule that grew out of that incident is: a reference table is validated
against its published source *before* it is applied.  Integrating Painlevé II
here costs about one second and makes the validation possible at all, because
both anchors (percentiles and a moment-matched gamma approximation) can be
evaluated on the same object.

Representation
--------------
With :math:`q(s)` the Hastings--McLeod solution of Painlevé II,

.. math::

    q''(s) = s\\,q(s) + 2 q(s)^3, \\qquad q(s) \\sim \\mathrm{Ai}(s)
    \\;\\; (s \\to +\\infty),

the two distributions are

.. math::

    F_2(s) = \\exp\\Big(-\\int_s^\\infty (x-s) q(x)^2 \\, dx\\Big), \\qquad
    F_1(s) = \\sqrt{F_2(s)} \\, \\exp\\Big(-\\tfrac12 \\int_s^\\infty q(x)\\,dx\\Big).

The integrals are carried as extra ODE states (``I`` and ``J`` below) so that a
single stiff-tolerant integration from :math:`s_{\\max}` down to
:math:`s_{\\min}` yields the whole curve.

References
----------
Johnstone, I. M. (2001). On the distribution of the largest eigenvalue in
principal components analysis. *Annals of Statistics*, 29(2), 295--327.

Chiani, M. (2014). Distribution of the largest eigenvalue for real Wishart and
Gaussian random matrices and a simple approximation for the Tracy--Widom
distribution. *Journal of Multivariate Analysis*, 129, 69--81.
(open preprint: arXiv:1209.3394v5)

Examples
--------
>>> tw = TracyWidom1()                                   # doctest: +SKIP
>>> round(tw.ppf(0.99), 3)                               # doctest: +SKIP
2.023
"""

from __future__ import annotations

import numpy as np
import scipy.stats as st
from scipy.integrate import solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.special import airy

__all__ = [
    "TracyWidom1",
    "JOHNSTONE_PERCENTILES",
    "CHIANI_GAMMA",
    "TW1_MEAN_PUBLISHED",
    "TW1_SD_PUBLISHED",
    "validate_against_johnstone",
    "validate_against_chiani",
    "tw1_moments",
]

#: Percentiles of :math:`F_1` as published in Johnstone (2001), Table 1.
#: Keys are lower-tail probabilities, values are the corresponding quantiles.
#: This is anchor #1: it checks the *curve* at nine points spanning the body
#: and both tails.
JOHNSTONE_PERCENTILES = {
    0.01: -3.90, 0.05: -3.18, 0.10: -2.78, 0.30: -1.91, 0.50: -1.27,
    0.70: -0.59, 0.90: 0.45, 0.95: 0.98, 0.99: 2.02,
}

#: Shifted-gamma approximation of :math:`F_1` from Chiani (2014), Table 1:
#: ``TW1 ~ Gamma(k, theta) - alpha`` with the three parameters fitted to the
#: first three moments.  This is anchor #2 -- an *independently derived*
#: approximation, so agreement rules out an implementation error rather than
#: merely confirming an arithmetic identity.
CHIANI_GAMMA = {"k": 46.446, "theta": 0.186054, "alpha": 9.84801}

#: Published mean of :math:`F_1` (Saccenti et al. 2011, eq. 18, quote it to
#: 13 digits as ``-1.2065335745820``).
TW1_MEAN_PUBLISHED = -1.2065

#: Published standard deviation of :math:`F_1` (square root of the published
#: variance ``1.607781034581``).
TW1_SD_PUBLISHED = 1.2680


class TracyWidom1:
    """Numerical Tracy--Widom law of order 1, with CDF and quantile function.

    The constructor integrates Painlevé II once and builds monotone
    (PCHIP) interpolators for the CDF and its inverse.  Instances are
    immutable in practice and cheap to reuse; construct one per process.

    Parameters
    ----------
    s_max : float, default 8.0
        Right end of the integration range.  The Airy initial condition
        :math:`q(s) \\approx \\mathrm{Ai}(s)` is imposed here, so it must lie far
        enough into the right tail that the correction is below round-off;
        8.0 gives :math:`\\mathrm{Ai}(8) \\approx 10^{-9}`.
    s_min : float, default -10.0
        Left end of the integration range.  Below roughly -10 the CDF
        underflows to 0 in double precision, so extending further buys nothing.
    n_grid : int, default 4001
        Number of output points on ``[s_min, s_max]``.  The interpolation error
        of PCHIP on this grid is well below the Monte-Carlo error of any
        experiment in this package.

    Attributes
    ----------
    s : ndarray of shape (n_grid,)
        Ascending grid of arguments.
    F1 : ndarray of shape (n_grid,)
        CDF values on ``s``, clipped to ``[0, 1]``.
    p_lo, p_hi : float
        Smallest and largest probabilities for which the quantile function is
        interpolated rather than extrapolated; :meth:`ppf` clips to this range.

    Notes
    -----
    The ODE is integrated *backwards* (from ``s_max`` to ``s_min``) because the
    Hastings--McLeod solution is defined by its behaviour at :math:`+\\infty`;
    integrating forwards from the left is numerically unstable, as the unstable
    manifold there is exponentially attracting in the wrong direction.

    Tolerances ``rtol=1e-12``/``atol=1e-14`` with the DOP853 integrator put the
    integration error two orders of magnitude below the 0.01 acceptance
    threshold used by :func:`validate_against_johnstone`, whose real job is to
    catch a *wrong formula*, not to grade the integrator.

    Examples
    --------
    >>> tw = TracyWidom1()                               # doctest: +SKIP
    >>> tw.cdf(-1.2065) < 0.5                            # doctest: +SKIP
    True
    """

    def __init__(self, s_max: float = 8.0, s_min: float = -10.0,
                 n_grid: int = 4001) -> None:
        ai, aip, _, _ = airy(s_max)

        def rhs(s, y):
            # State vector y = (q, q', I, K, J) where
            #   q'' = s q + 2 q^3           (Painleve II)
            #   I'  = -K,  K' = -q^2        (double integral of q^2)
            #   J'  = -q                    (single integral of q)
            # Carrying the integrals as ODE states avoids a second quadrature
            # pass and keeps CDF and integrals on exactly the same grid.
            q, dq, I, Kq, J = y
            return [dq, s * q + 2.0 * q ** 3, -Kq, -q * q, -q]

        sol = solve_ivp(rhs, [s_max, s_min], [ai, aip, 0.0, 0.0, 0.0],
                        t_eval=np.linspace(s_max, s_min, n_grid),
                        rtol=1e-12, atol=1e-14, method='DOP853')
        s, I, J = sol.t, sol.y[2], sol.y[4]
        F2 = np.exp(-I)
        F1 = np.sqrt(np.clip(F2, 0, 1)) * np.exp(-J / 2)
        o = np.argsort(s)
        self.s, self.F1 = s[o], np.clip(F1[o], 0, 1)
        self._cdf = PchipInterpolator(self.s, self.F1)
        # The quantile interpolator is built on the strictly interior part of
        # the CDF: at the saturated ends the map p -> s is not invertible in
        # double precision, and feeding duplicates to PCHIP raises.
        m = (self.F1 > 1e-13) & (self.F1 < 1 - 1e-13)
        u, idx = np.unique(self.F1[m], return_index=True)
        self._ppf = PchipInterpolator(u, self.s[m][idx])
        self.p_lo, self.p_hi = float(u[0]), float(u[-1])

    def cdf(self, x):
        """Cumulative distribution function :math:`F_1(x)`.

        Parameters
        ----------
        x : float or array_like
            Argument(s).  Values outside the integration range are clipped to
            it, which is exact to double precision because the CDF has already
            saturated at 0 and 1 there.

        Returns
        -------
        float or ndarray
            :math:`F_1(x)`, clipped to ``[0, 1]``.
        """
        return np.clip(self._cdf(np.clip(x, self.s[0], self.s[-1])), 0, 1)

    def ppf(self, p):
        """Quantile function :math:`F_1^{-1}(p)`.

        Parameters
        ----------
        p : float
            Lower-tail probability.  Clipped to ``[p_lo, p_hi]``; for the
            levels used in this project (:math:`\\alpha \\ge 0.005`, i.e.
            ``p <= 0.995``) no clipping occurs.

        Returns
        -------
        float
            The quantile.
        """
        return float(self._ppf(np.clip(p, self.p_lo, self.p_hi)))


def tw1_moments(tw: TracyWidom1) -> tuple[float, float]:
    """Mean and standard deviation of the numerical :math:`F_1`.

    The density is obtained by differentiating the interpolated CDF on its own
    grid and renormalising, so the moments measure *this* implementation and
    can be compared with the published constants.

    Parameters
    ----------
    tw : TracyWidom1
        The law to measure.

    Returns
    -------
    mean : float
        First moment; should match :data:`TW1_MEAN_PUBLISHED` to about 0.01.
    sd : float
        Standard deviation; should match :data:`TW1_SD_PUBLISHED`.

    Notes
    -----
    These two numbers are load-bearing beyond validation: the moment-matching
    competitor (Saccenti / Turgeon) is *defined* through them, see
    :func:`corrcalib.neff.moment_equating`.
    """
    trapz = getattr(np, 'trapezoid', None) or np.trapz
    s = tw.s
    pdf = np.clip(np.gradient(tw.F1, s), 0, None)
    pdf = pdf / trapz(pdf, s)
    mean = float(trapz(s * pdf, s))
    sd = float(np.sqrt(trapz((s - mean) ** 2 * pdf, s)))
    return mean, sd


def validate_against_johnstone(tw: TracyWidom1, atol: float = 0.01) -> float:
    """Check the implementation against the nine percentiles of Johnstone (2001).

    Parameters
    ----------
    tw : TracyWidom1
        The law to validate.
    atol : float, default 0.01
        Largest tolerated absolute deviation.  Johnstone prints the
        percentiles to two decimals, so 0.01 is the print resolution itself:
        a tighter gate would be testing the paper's rounding, a looser one
        would let a genuinely wrong curve through.

    Returns
    -------
    float
        The worst absolute deviation over the nine percentiles.

    Raises
    ------
    AssertionError
        If any percentile deviates by more than ``atol``.
    """
    worst = max(abs(tw.ppf(p) - v) for p, v in JOHNSTONE_PERCENTILES.items())
    assert worst < atol, f"TW1 reference NOT validated: worst deviation {worst}"
    return float(worst)


def validate_against_chiani(tw: TracyWidom1, atol: float = 5e-3,
                            n_points: int = 33) -> float:
    """Cross-check the CDF against Chiani's (2014) shifted-gamma approximation.

    Parameters
    ----------
    tw : TracyWidom1
        The law to validate.
    atol : float, default 5e-3
        Largest tolerated sup-norm deviation over the evaluation range.
        Chiani's own Table 2 reports approximation error up to about
        :math:`10^{-3}`, so this gate catches an *implementation* error
        without penalising the approximation for its intrinsic accuracy.
    n_points : int, default 33
        Number of evaluation points on ``[-4.5, 3.5]``, the range that covers
        every practically used percentile.

    Returns
    -------
    float
        Sup-norm deviation :math:`\\max |F_1 - F_{\\Gamma}|`.

    Raises
    ------
    AssertionError
        If the deviation exceeds ``atol``.
    """
    k, theta, alpha = CHIANI_GAMMA["k"], CHIANI_GAMMA["theta"], CHIANI_GAMMA["alpha"]
    xs = np.linspace(-4.5, 3.5, n_points)
    dev = float(np.max(np.abs(tw.cdf(xs) - st.gamma.cdf(xs + alpha, k, scale=theta))))
    assert dev < atol, ("TW1 implementation disagrees with the independent "
                        "Chiani (2014) approximation")
    return dev
