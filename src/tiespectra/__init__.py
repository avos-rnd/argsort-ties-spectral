# -*- coding: utf-8 -*-
"""tiespectra -- what ``argsort(argsort(x))`` does to spectral tests on tied data.

The vectorised ranking idiom ``argsort(argsort(x))`` is exactly correct on
continuous data and silently destructive on tied data: binary flags, Likert
scales, rounded measurements.  Sorting must place equal values in *some* order,
and whatever order the kernel picks is the same in every column, because every
column is indexed by the same axis: all columns acquire one shared,
data-independent component -- a common factor the data do not contain.  A
statistic built to detect common factors -- the largest eigenvalue of the
correlation matrix -- then fires on pure noise: up to 100 % false alarms at a
nominal 1 %.  Order-preserving (stable) tie-breaking is the extreme case, not
the mechanism: a kernel that scrambles ties instead still fails, at 0.645.

This package reproduces the measurement, the mechanism and the fix.

Quick start
-----------
>>> from tiespectra import lmax_idiom, lmax_midranks, stability_probe
>>> [r['stability'] for r in stability_probe([256, 257])]   # doctest: +SKIP
[1.0, 0.0]

Module map
----------
:mod:`tiespectra.ranking`
    The four tie-breaking variants and the injected-trend measurement.
:mod:`tiespectra.sortprobe`
    The sort-kernel probe: the hard-coded 256, the one-element jump, and the
    platform registry row that made the failure magnitude attributable.
:mod:`tiespectra.simulate`
    The three experimental designs: level scan, failure map, permutation null
    on real data.
:mod:`tiespectra.spike`
    Parameter-free spiked-model account of the deterministic failure curve.
:mod:`tiespectra.decomp`
    The exact split ``R = S + X + I`` of a full-permutation variant's correlation
    matrix into attenuated signal, cross term and injected component: why the
    idiom inflates under the null and deflates under real dependence.
:mod:`tiespectra.threshold`
    The calibrated spectral threshold the damage is measured against.
:mod:`tiespectra.tracy_widom`
    The Tracy--Widom law with two independent validation anchors.
:mod:`tiespectra.metrics`, :mod:`tiespectra.claims`
    Realised level, intervals, and the claim registry.
:mod:`tiespectra.artifacts`
    Loaders for the saved run artifacts and the platform registry.

What this package claims, and what it does not
----------------------------------------------
Claimed, and reproducible bitwise everywhere tested: the failure class; the
bitonic regime below length 257; the one-element jump at 257; the fix
(midranks or randomised tie-breaking); the entire deterministic ``ordinal``
curve, which fails *harder* than the unstable idiom and is identical across
platforms and library versions.

Claimed with a platform label: the magnitude of the residual failure above
length 256, which is a deterministic function of the host's SIMD kernel --
0.13545 on AVX-512, 0.2311 on AVX2, both bitwise within their kernel.

Not claimed: any point value of the unstable regime without stating the
kernel it was measured on.

Everything runs on the CPU by design: the tie-breaking semantics of
``np.argsort`` are the object of study, and a GPU sort would substitute
different ones.
"""

from __future__ import annotations

__version__ = "1.1.0"

from .artifacts import (load, load_manifest, load_platform_registry,
                        load_scorecard)
from .claims import ClaimRegistry
from .decomp import (FULL_PERMUTATION_VARIANTS, decompose_window_block,
                     dependent_window_decomposition, rank_gram_decomposition)
from .metrics import fpr, log_error, wilson
from .ranking import (VARIANTS, eig_idiom, index_trend, jitter_break_ties,
                      lmax_idiom, lmax_idiom_kind, lmax_midranks, lmax_ordinal,
                      mean_abs_correlation)
from .simulate import (failure_map, permutation_null_fpr, simulate_discrete_lmax,
                       tie_level_scan)
from .sortprobe import (DEFAULT_PROBE_LENGTHS, SIMD_SORT_THRESHOLD, cpu_model,
                        has_avx512, platform_row, stability_probe)
from .spike import (bbp_threshold_rho, detectability_levels,
                    equicorrelation_from_trend, spike_eigenvalue,
                    trend_from_levels)
from .threshold import C_CALIBRATED, mu_johnstone, neff_threshold, sigma_johnstone
from .tracy_widom import (TracyWidom1, tw1_moments, validate_against_chiani,
                          validate_against_johnstone)

__all__ = [
    "__version__",
    "FULL_PERMUTATION_VARIANTS", "decompose_window_block",
    "dependent_window_decomposition", "rank_gram_decomposition",
    # ranking variants
    "lmax_idiom", "lmax_midranks", "lmax_ordinal", "eig_idiom",
    "lmax_idiom_kind", "mean_abs_correlation",
    "jitter_break_ties", "index_trend", "VARIANTS",
    # kernel probe and platforms
    "stability_probe", "SIMD_SORT_THRESHOLD", "DEFAULT_PROBE_LENGTHS",
    "cpu_model", "has_avx512", "platform_row",
    # experiments
    "simulate_discrete_lmax", "tie_level_scan", "failure_map",
    "permutation_null_fpr",
    # spiked model
    "trend_from_levels", "equicorrelation_from_trend", "spike_eigenvalue",
    "bbp_threshold_rho", "detectability_levels",
    # threshold and law
    "C_CALIBRATED", "mu_johnstone", "sigma_johnstone", "neff_threshold",
    "TracyWidom1", "tw1_moments", "validate_against_johnstone",
    "validate_against_chiani",
    # metrics and infrastructure
    "fpr", "wilson", "log_error", "ClaimRegistry",
    "load", "load_scorecard", "load_manifest", "load_platform_registry",
]
