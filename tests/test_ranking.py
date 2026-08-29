# -*- coding: utf-8 -*-
"""The four tie-breaking variants.

Two invariants here are load-bearing for the paper and were each broken at some
point during its writing:

* on **untied** data all four variants must agree -- otherwise a difference
  measured on tied data cannot be attributed to ties. This failed once because
  ``rankdata`` returns a non-contiguous array and ``einsum(optimize=True)``
  contracted it in a different order.
* ``kind='stable'`` must equal ``ordinal`` **exactly** -- this is the claim that
  NumPy's documented answer to ties is the deterministic variant that fails
  hardest.
"""

from __future__ import annotations

import numpy as np
import pytest

from tiespectra import (VARIANTS, eig_idiom, index_trend, jitter_break_ties,
                        lmax_idiom, lmax_midranks, lmax_ordinal)
from tiespectra.ranking import lmax_idiom_kind, mean_abs_correlation


def test_spectrum_sums_to_K(continuous_windows, geom):
    K, _, B = geom
    ev = eig_idiom(continuous_windows)
    assert ev.shape == (B, K)
    assert np.allclose(ev.sum(axis=1), K, atol=1e-9)


def test_all_variants_agree_without_ties(continuous_windows):
    """The premise: the idiom is right on continuous data.

    Any disagreement here is a numerical-path artefact, not a statement about
    ties, and would poison every comparison in the paper.
    """
    a = lmax_idiom(continuous_windows)
    b = lmax_midranks(continuous_windows)
    c = lmax_ordinal(continuous_windows)
    assert np.allclose(a, b, atol=1e-9)
    assert np.allclose(a, c, atol=1e-9)


def test_stable_sort_equals_ordinal_exactly(tied_windows):
    """NumPy's documented answer to ties IS the ordinal variant.

    Exact equality, not approximate: both resolve ties strictly by position, so
    the rank matrices are identical and so is every function of them.
    """
    a = lmax_idiom_kind(tied_windows, kind='stable')
    b = lmax_ordinal(tied_windows)
    assert np.array_equal(a, b), f'max deviation {np.abs(a - b).max()}'


def test_ties_inflate_the_idiom_but_not_the_midranks(tied_windows):
    """Direction only -- the magnitude is a property of the host's sort kernel.

    Measured inflation of the mean at this geometry runs from about 1.25x on
    ARM to 2.7x on an AVX-512 x86 host. Asserting any particular factor would
    make this test a platform detector; asserting the direction makes it a test
    of the mechanism, which is what it is for.
    """
    idiom = lmax_idiom(tied_windows)
    mid = lmax_midranks(tied_windows)
    assert idiom.mean() > 1.10 * mid.mean(), 'the failure mode did not reproduce'


def test_the_midrank_control_is_not_itself_inflated(tied_windows, crit99, geom):
    """The one hard gate of the paper, in miniature and platform-independent."""
    from tiespectra import C_CALIBRATED, fpr, neff_threshold
    K, w, _ = geom
    thr = neff_threshold(K, w, C_CALIBRATED, crit99)
    level = fpr(np.sort(lmax_midranks(tied_windows)), thr)
    assert level < 0.10, f'midranks lost the level on tied data: {level}'


def test_ordinal_fails_at_least_as_hard_as_the_idiom(tied_windows):
    """The paper's twist: the deterministic, documented variant is the worse one.

    Below the kernel threshold the two coincide (both preserve order), so this
    is an inequality rather than a strict one; above it, and on ARM, ordinal
    wins by a wide margin.
    """
    ordinal, idiom = lmax_ordinal(tied_windows), lmax_idiom(tied_windows)
    assert ordinal.mean() >= idiom.mean() * (1.0 - 1e-9)


def test_jitter_restores_the_midrank_behaviour(tied_windows):
    """Randomised tie-breaking is the second published fix; it must work."""
    rng = np.random.default_rng(3)
    broken = jitter_break_ties(tied_windows, rng)
    assert lmax_idiom(broken).mean() < 1.5 * lmax_midranks(tied_windows).mean()


def test_jitter_is_reproducible_given_a_seed(tied_windows):
    a = jitter_break_ties(tied_windows, np.random.default_rng(3))
    b = jitter_break_ties(tied_windows, np.random.default_rng(3))
    assert np.array_equal(a, b)


def test_index_trend_is_zero_for_untied_data_and_large_for_binary():
    """The mechanism in one number: ties correlate ranks with position."""
    rng = np.random.default_rng(0)
    x = rng.standard_normal(400)
    r = np.argsort(np.argsort(x)).astype(float)
    assert abs(index_trend(x, r)) < 0.15

    xb = rng.integers(0, 2, size=400).astype(float)
    rb = np.argsort(np.argsort(xb, kind='stable'), kind='stable').astype(float)
    assert index_trend(xb, rb) > 0.3


def test_variants_tuple_is_the_documented_four():
    assert VARIANTS == ('idiom', 'midranks', 'randomized', 'ordinal')


def test_second_statistic_inherits_the_defect(tied_windows):
    """The mean absolute rank correlation is not spectral and fails too."""
    import scipy.stats as st
    idiom = mean_abs_correlation(tied_windows)
    mid = mean_abs_correlation(
        tied_windows, rank_fn=lambda A: st.rankdata(A, axis=1))
    assert 0.0 <= mid.mean() <= 1.0 and 0.0 <= idiom.mean() <= 1.0
    # direction again, not magnitude: the paper's broader claim is that any
    # statistic sensitive to a shared column component inherits the defect
    assert idiom.mean() > mid.mean()
