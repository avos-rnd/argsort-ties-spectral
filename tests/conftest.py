# -*- coding: utf-8 -*-
"""Shared fixtures.

Integrating Painleve II is the only slow thing in the package, so the law is
built once per session.
"""

from __future__ import annotations

import os

import numpy as np
import pytest

from tiespectra import TracyWidom1

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope='session')
def tw():
    return TracyWidom1()


@pytest.fixture(scope='session')
def crit99(tw):
    return tw.ppf(0.99)


#: Test geometry. ``W`` sits **below** the 256-element kernel threshold on
#: purpose: that is the regime where tie-breaking is order-preserving on every
#: platform we know of, so the tests do not depend on the host's SIMD kernel.
#: ``K`` is large enough that the effect is visible even on ARM, where the
#: measured inflation is only about 1.25x against 2.7x on x86 (data/TIES_ARM_2
#: and data/TIES_X86_2, tie_map.csv). Nothing here asserts a *magnitude* --
#: magnitudes are platform-dependent and belong to the notebook, with a label.
K_TEST, W_TEST, B_TEST = 20, 100, 300


@pytest.fixture(scope='session')
def geom():
    """Test geometry as ``(K, w, n_windows)``, so no test hard-codes it."""
    return K_TEST, W_TEST, B_TEST


@pytest.fixture
def tied_windows():
    """Binary windows: the degenerate input the whole paper is about."""
    rng = np.random.default_rng(19)
    return rng.integers(0, 2, size=(B_TEST, W_TEST, K_TEST)).astype(float)


@pytest.fixture
def continuous_windows():
    """Untied windows, where the idiom is exactly correct."""
    return np.random.default_rng(19).standard_normal((B_TEST, W_TEST, K_TEST))
