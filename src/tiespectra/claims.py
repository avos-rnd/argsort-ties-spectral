# -*- coding: utf-8 -*-
"""Claim registry: the notebook as a regression test rather than a report.

.. note::
   Copied verbatim from the companion repository
   ``correlation-eigenvalue-calibration`` so that this repository stands alone.
   One difference in *use*, not in code: most claims of this paper are
   reference-only on purpose, because the quantities they record are
   platform-dependent and a verdict would only be meaningful together with a
   platform label.  The hard gates are the midranks control of the failure map
   and, since the revision, the midrank mean on the Big Five windows (RL2.1);
   both are platform-independent by construction.

Every number that goes into the paper is registered here together with the
value recorded when it was first established and a tolerance.  A run recomputes
the number and prints ``MATCH`` or ``MISMATCH`` with both values.  A result that
drifts is therefore loud and immediate instead of being lost in output.

Design decisions that are easy to get wrong
-------------------------------------------
*Tolerances are derived, not chosen, wherever possible*: from the Monte-Carlo
standard error at the claim's own true rate, from the half-width of a recorded
confidence interval, or from measured between-run variability.  Where a
tolerance is genuinely ad hoc it is labelled as such at the call site, and the
registry prints the breakdown by category so the honest fraction cannot rot.

*Reduced modes refuse verdicts instead of relaxing them.*  Indicator claims --
"the fraction of grid cells where X holds" -- do not become more precise with
more replicates, so scaling their tolerance by Monte-Carlo error is meaningless
and would make the gate unfailable in a short run.  Outside the full mode they
are demoted to ``NO POWER``: a refusal to judge, which is a different thing
from a pass.

*Log-errors are compared after removing their noise floor.*  A rate measured on
2000 windows carries more noise than one measured on 20000, so raw log-errors
from different budgets are not comparable; both sides are de-noised first, each
at the level :math:`\\alpha` of its own claim.
"""

from __future__ import annotations

import numpy as np

from .metrics import denoise, logerr_floor

__all__ = ["ClaimRegistry", "MATCH", "MISMATCH", "REFERENCE", "NO_POWER", "UNCHECKED"]

MATCH = 'MATCH'
MISMATCH = 'MISMATCH'
REFERENCE = 'REFERENCE'
NO_POWER = 'NO POWER'
UNCHECKED = 'not checked'

#: Unit marker for indicator claims -- a fraction of successful comparisons
#: rather than an estimate whose precision grows with the replicate count.
UNIT_INDICATOR = 'indicator'

#: Unit marker for log-error claims, which are compared after de-noising.
UNIT_LOGERR = 'logerr'


class ClaimRegistry:
    """A registry of recorded values with derived tolerances and verdicts.

    Parameters
    ----------
    mode : str
        Run mode.  Only ``full_mode`` runs may issue verdicts on indicator
        claims; see the class docstring.
    tol_scale : float
        Factor by which tolerances are widened when the run uses fewer
        replicates than the reference run, normally
        ``sqrt(n_reference / n_run)``.
    n_run : int
        Replicates per cell in this run -- used for the log-error noise floor.
    n_reference : int
        Replicates per cell behind the recorded values.
    alpha : float
        Default nominal level of a claim, used for its noise floor when the
        claim does not declare its own.
    full_mode : str, default 'PAPER'
        Name of the mode in which indicator claims are gated.

    Attributes
    ----------
    claims : dict
        Maps claim id to a record with keys ``fact``, ``what``, ``recorded``,
        ``tolerance``, ``unit``, ``alpha``, ``obtained``, ``status``.

    Examples
    --------
    >>> reg = ClaimRegistry('PAPER', 1.0, 20000, 20000, 0.01)
    >>> reg.claim('R1.1', 'F-45a', 'level of the unadjusted threshold',
    ...           0.000228, 0.0006)
    >>> reg.check('R1.1', 0.000241)                        # doctest: +SKIP
    'MATCH'
    """

    def __init__(self, mode, tol_scale, n_run, n_reference, alpha,
                 full_mode: str = 'PAPER') -> None:
        self.mode = mode
        self.tol_scale = float(tol_scale)
        self.n_run = int(n_run)
        self.n_reference = int(n_reference)
        self.alpha = float(alpha)
        self.full_mode = full_mode
        self.claims: dict = {}

    def claim(self, cid, fact, what, recorded, tolerance, unit: str = '',
              alpha=None) -> None:
        """Register one claim.

        Parameters
        ----------
        cid : str
            Claim id, e.g. ``'R7.1'``.
        fact : str
            Provenance tag -- the registry entry the recorded value comes from.
        what : str
            Human-readable description of the quantity.
        recorded : float
            The value established previously.
        tolerance : float or None
            Absolute tolerance, or ``None`` for a reference-only claim on which
            no verdict is issued (typically because no reference value exists
            yet -- a first run).
        unit : str, optional
            ``''`` for an absolute comparison, :data:`UNIT_LOGERR` for a
            de-noised log-error comparison, :data:`UNIT_INDICATOR` for a
            fraction-of-cells indicator.
        alpha : float, optional
            Nominal level at which the claim is formulated.  Needed because the
            log-error noise floor depends on it: applying a floor computed at
            0.01 to a claim stated at 0.05 is simply wrong.

        Notes
        -----
        Indicator tolerances are **not** scaled by ``tol_scale``; every other
        finite tolerance is.
        """
        tol = tolerance
        if unit == UNIT_INDICATOR:
            tol = tolerance if self.mode == self.full_mode else None
        elif tolerance is not None:
            tol = tolerance * self.tol_scale
        self.claims[cid] = {
            'fact': fact, 'what': what, 'recorded': recorded, 'tolerance': tol,
            'unit': unit, 'alpha': self.alpha if alpha is None else alpha,
            'obtained': None, 'status': UNCHECKED,
        }

    def check(self, cid, value, verbose: bool = True) -> str:
        """Compare a freshly computed value with the recorded one and print.

        Parameters
        ----------
        cid : str
            Claim id, must already be registered.
        value : float
            The value produced by this run.
        verbose : bool, default True
            Print a one-line verdict.

        Returns
        -------
        str
            One of :data:`MATCH`, :data:`MISMATCH`, :data:`REFERENCE`,
            :data:`NO_POWER`.
        """
        c = self.claims[cid]
        c['obtained'] = float(value)
        if c['tolerance'] is None:
            c['status'] = REFERENCE
            threshold = np.nan
        elif c['unit'] == UNIT_LOGERR:
            a = c['alpha']
            run_clean = denoise(value, logerr_floor(self.n_run, a))
            ref_clean = denoise(c['recorded'], logerr_floor(self.n_reference, a))
            c['denoised'], c['denoised_recorded'] = run_clean, ref_clean
            # The tolerance of a log-error claim is relative; the 0.02 floor
            # keeps it meaningful when the de-noised reference is near zero.
            threshold = c['tolerance'] * max(ref_clean, 0.02)
            c['status'] = MATCH if abs(run_clean - ref_clean) <= threshold else MISMATCH
        else:
            threshold = c['tolerance']
            c['status'] = MATCH if abs(value - c['recorded']) <= threshold else MISMATCH
        c['threshold'] = float(threshold)
        if c['status'] == REFERENCE and c['unit'] == UNIT_INDICATOR:
            c['status'] = NO_POWER
        if verbose:
            tag = {MATCH: '  ok', MISMATCH: ' !!!', REFERENCE: '   ~',
                   NO_POWER: '   ?'}[c['status']]
            extra = ''
            if c['unit'] == UNIT_LOGERR:
                extra = (f"  [de-noised {c.get('denoised', float('nan')):.4f} vs "
                         f"{c.get('denoised_recorded', float('nan')):.4f}]")
            print(f"  {tag} {cid}  {c['what'][:44]:<44} recorded {c['recorded']:>8.5f} "
                  f"obtained {value:>8.5f}{extra}")
        return c['status']

    def category_counts(self) -> dict:
        """Count claims by tolerance category.

        Returns
        -------
        dict
            Counts for the four categories: absolute tolerance, log-error,
            indicator, and reference-only.

        Notes
        -----
        This is computed rather than written down.  Hand-maintained counts in
        the prose of this project went stale at the first edit -- the header
        claimed 30 claims when there were 31, and the category breakdown did
        not add up.
        """
        cat = {'absolute tolerance': 0, 'log-error (relative)': 0,
               'indicator (gated in full mode only)': 0,
               'reference only (no recorded value)': 0}
        for c in self.claims.values():
            if c['unit'] == UNIT_INDICATOR:
                cat['indicator (gated in full mode only)'] += 1
            elif c['tolerance'] is None:
                cat['reference only (no recorded value)'] += 1
            elif c['unit'] == UNIT_LOGERR:
                cat['log-error (relative)'] += 1
            else:
                cat['absolute tolerance'] += 1
        assert sum(cat.values()) == len(self.claims), 'category breakdown does not add up'
        return cat

    def scorecard_rows(self) -> list:
        """Flatten the registry into rows for a scorecard table.

        Returns
        -------
        list of dict
            One row per claim with keys ``id``, ``fact``, ``what``,
            ``recorded``, ``obtained``, ``threshold``, ``status``.
        """
        return [{'id': k, 'fact': v['fact'], 'what': v['what'],
                 'recorded': v['recorded'], 'obtained': v['obtained'],
                 'threshold': v.get('threshold', np.nan), 'status': v['status']}
                for k, v in self.claims.items()]

    def summary(self) -> dict:
        """Count verdicts.

        Returns
        -------
        dict
            Counts keyed by status, plus ``all_ok`` -- true only when there are
            no mismatches, no unchecked claims and no refusals.  A run that
            declined four verdicts must not print "everything matched".
        """
        rows = self.scorecard_rows()
        n = {s: sum(1 for r in rows if r['status'] == s)
             for s in (MATCH, MISMATCH, REFERENCE, NO_POWER, UNCHECKED)}
        n['all_ok'] = bool(n[MISMATCH] == 0 and n[UNCHECKED] == 0 and n[NO_POWER] == 0)
        return n
