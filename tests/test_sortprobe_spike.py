# -*- coding: utf-8 -*-
"""The kernel probe and the spiked model.

The probe is deterministic by construction -- all-zero and alternating inputs,
no randomness at all -- which is what makes the 256/257 discontinuity a
surgical observation rather than a statistical one. These tests hold that
property, and hold the arithmetic of the spiked model that reproduces the whole
ordinal failure curve without a fitted parameter.
"""

from __future__ import annotations

import numpy as np
import pytest

from tiespectra import (C_CALIBRATED, SIMD_SORT_THRESHOLD, neff_threshold,
                        stability_probe)
from tiespectra.sortprobe import DEFAULT_PROBE_LENGTHS, cpu_model, has_avx512
from tiespectra.spike import (bbp_threshold_rho, detectability_levels,
                              equicorrelation_from_trend, spike_eigenvalue,
                              trend_from_levels)


# ------------------------------------------------------------ sort probe ----

def test_threshold_constant_is_the_vendored_literal():
    """256 is not a tuning knob: it is hard-coded in x86-simd-sort."""
    assert SIMD_SORT_THRESHOLD == 256
    assert SIMD_SORT_THRESHOLD in DEFAULT_PROBE_LENGTHS
    assert SIMD_SORT_THRESHOLD + 1 in DEFAULT_PROBE_LENGTHS


def test_probe_is_deterministic():
    """Same answer twice: the probe consumes no randomness."""
    a = stability_probe([255, 256, 257])
    b = stability_probe([255, 256, 257])
    assert a == b


def test_probe_returns_the_documented_keys():
    rows = stability_probe([256, 257])
    assert [r['w'] for r in rows] == [256, 257]
    for r in rows:
        assert set(r) == {'w', 'stability', 'rank_index_correlation'}
        assert 0.0 <= r['stability'] <= 1.0
        assert -1.0 <= r['rank_index_correlation'] <= 1.0


def test_order_is_preserved_below_the_threshold():
    """Two measured regimes at w = 256, and nothing in between.

    x86 kernels route short partitions to a bitonic network that preserves tie
    order exactly: stability 1.0 on every x86 row of the platform registry.
    Scalar paths (ARM/macOS) scramble it down to O(1/w): the registry records
    4/256 on Apple M1 Pro. The previous assertion demanded 1.0 unconditionally
    and was refuted by the paper's own Figure 2 -- ARM never preserves order.
    A value BETWEEN the regimes would be a new kernel class: it must fail
    loudly here, and the platform registry must be extended before this bound
    is touched.
    """
    s = stability_probe([256])[0]['stability']
    assert s == 1.0 or s <= 16.0 / 256, s


def test_platform_helpers_do_not_raise_anywhere():
    """These run on every contributor's machine, including ones we never saw."""
    assert isinstance(cpu_model(), str) and cpu_model()
    v = has_avx512()
    # Contract of has_avx512(): bool on Linux; the string 'n/a (<machine>)' on
    # non-Linux hosts (macOS/ARM included); None if the check itself failed.
    # The previous assertion rejected the documented string and failed on
    # every contributor's Mac.
    assert v is None or isinstance(v, (bool, str))
    if isinstance(v, str):
        assert v.startswith('n/a')


# ----------------------------------------------------------- spiked model ----

@pytest.mark.parametrize('L', [2, 3, 4, 6, 8])
def test_trend_is_one_over_L(L):
    assert trend_from_levels(L) == pytest.approx(1.0 / L)


def test_equicorrelation_is_the_squared_trend():
    assert equicorrelation_from_trend(0.25) == pytest.approx(0.0625)


def test_spike_grows_with_correlation_and_with_dimension():
    assert spike_eigenvalue(0.2, 10) > spike_eigenvalue(0.1, 10)
    assert spike_eigenvalue(0.2, 20) > spike_eigenvalue(0.2, 10)


def test_spike_at_zero_correlation_is_one():
    """No common component means no spike: the null must sit at 1."""
    assert spike_eigenvalue(0.0, 10) == pytest.approx(1.0, abs=1e-9)


def test_bbp_threshold_is_between_zero_and_one():
    rho = bbp_threshold_rho(10, 200)
    assert 0.0 < rho < 1.0
    # rho* = sqrt(K/w)/(K-1): tighter windows need a stronger spike
    assert bbp_threshold_rho(10, 100) > bbp_threshold_rho(10, 400)


def test_detectability_boundary_lands_near_six_levels():
    """L* ~ 6.3: the number of levels below which the ordinal variant is detectable.

    The paper quotes three routes to this number (6.34 idealised, 6.58 from the
    measured trend, 6.85 audited); the test brackets all three rather than
    pinning one, because which route is canonical is a modelling choice and not
    something a unit test should adjudicate.
    """
    L = detectability_levels(10, 200)
    assert 5.0 < L < 8.0
    assert L == pytest.approx(6.34, abs=0.01)       # the module's own doctest value


# -------------------------------------------------------------- threshold ----

def test_calibrated_constant_matches_the_companion_paper():
    """The two repositories duplicate this constant by design; it must not drift."""
    assert C_CALIBRATED == 3.581


def test_threshold_decreases_as_the_window_grows(crit99):
    a = neff_threshold(10, 100, C_CALIBRATED, crit99)
    b = neff_threshold(10, 400, C_CALIBRATED, crit99)
    assert b < a
    assert 1.0 < b < 10.0
