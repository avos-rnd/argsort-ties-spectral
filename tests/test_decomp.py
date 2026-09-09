# -*- coding: utf-8 -*-
"""The exact decomposition R = S + X + I, and its agreement with the RL experiment."""

from __future__ import annotations

import numpy as np
import pytest

from tiespectra import (dependent_window_decomposition, permutation_null_fpr,
                        rank_gram_decomposition)
from tiespectra.decomp import FULL_PERMUTATION_VARIANTS, decompose_window_block


def _corr(R):
    """Correlation matrix of the columns of every window, computed independently."""
    Rc = R - R.mean(axis=1, keepdims=True)
    Rc = Rc / np.linalg.norm(Rc, axis=1, keepdims=True)
    return np.einsum('bwi,bwj->bij', Rc, Rc)


@pytest.mark.parametrize('levels', [2, 5])
def test_split_reconstructs_the_variant_correlation_matrix(levels):
    rng = np.random.default_rng(7)
    X = rng.integers(0, levels, size=(8, 60, 6)).astype(np.float64)
    dec = rank_gram_decomposition(X, np.random.default_rng(8))
    for name in FULL_PERMUTATION_VARIANTS:
        R = dec['S'] + dec[f'X_{name}'] + dec[f'I_{name}']
        assert np.allclose(R, _corr(dec[f'ranks_{name}']), atol=1e-10)
        assert np.allclose(np.diagonal(R, axis1=1, axis2=2), 1.0, atol=1e-10)


def test_tie_free_data_has_no_displacement():
    rng = np.random.default_rng(1)
    # integer-spaced values: tie-free, and no jitter of scale 1e-6 can reorder them
    X = np.stack([np.stack([rng.permutation(50) for _ in range(4)], axis=1)
                  for _ in range(5)]).astype(np.float64)
    out = decompose_window_block(X, np.random.default_rng(2))
    for name in FULL_PERMUTATION_VARIANTS:
        assert np.allclose(out[f'lam_{name}'], out['lam_midranks'], atol=1e-9)
        assert np.allclose(out[f'inject_{name}'], 0.0, atol=1e-12)
        assert np.allclose(out[f'cross_{name}'], 0.0, atol=1e-12)
    assert np.allclose(out['tie_share'], 0.0, atol=1e-12)


def test_tie_share_is_the_classical_tie_correction():
    rng = np.random.default_rng(3)
    w = 40
    X = rng.integers(0, 3, size=(4, w, 5)).astype(np.float64)
    out = decompose_window_block(X, np.random.default_rng(4))
    V = (w * w - 1) / 12.0
    expected = []
    for b in range(X.shape[0]):
        shares = []
        for j in range(X.shape[2]):
            counts = np.unique(X[b, :, j], return_counts=True)[1]
            T = (counts ** 3 - counts).sum() / (12.0 * w)
            shares.append(T / V)
        expected.append(np.mean(shares))
    assert np.allclose(out['tie_share'], expected, atol=1e-12)


def test_rayleigh_bound_holds_on_every_window():
    rng = np.random.default_rng(5)
    X = rng.integers(0, 5, size=(30, 80, 10)).astype(np.float64)
    out = decompose_window_block(X, np.random.default_rng(6))
    for name in FULL_PERMUTATION_VARIANTS:
        assert np.all(out[f'lam_{name}'] >= out[f'rayleigh_{name}'] - 1e-9)
        # v'Iv is a Gram form: never negative; its diagonal is the v-weighted tie share
        assert np.all(out[f'inject_{name}'] >= -1e-12)
        assert np.allclose(out[f'inject_{name}'] - out[f'inject_offdiag_{name}'],
                           out['tie_share_v'], atol=1e-12)
    assert np.all(out['alignment'] >= 0)
    assert np.all(out['tie_share_v'] > 0)


def test_same_stream_reproduces_the_permutation_null_experiment():
    """Seeding identically must give the RL windows, rates and means to the last digit."""
    rng = np.random.default_rng(9)
    data = rng.integers(1, 6, size=(500, 6)).astype(np.float64)
    data[:, 1] = np.clip(data[:, 0] + rng.integers(-1, 2, size=500), 1, 5)  # some dependence
    K, w, n_perm, thr = 6, 40, 60, 1.9
    ref = permutation_null_fpr(data, K, w, n_perm, thr, np.random.default_rng(11), block=25)
    dec = dependent_window_decomposition(data, K, w, n_perm, thr,
                                         np.random.default_rng(11),
                                         np.random.default_rng(12), block=25)
    S = dec['summary'].set_index('variant')
    assert S.loc['idiom', 'mean lmax (dependent windows)'] == ref['mean_lmax_idiom']
    assert S.loc['midranks', 'mean lmax (dependent windows)'] == ref['mean_lmax_midranks']
    assert dec['null']['hits_idiom'] == ref['hits_idiom']
    assert dec['null']['hits_midranks'] == ref['hits_midranks']
    assert len(dec['windows']) == n_perm
    assert S.loc['midranks', 'deficit vs midranks'] == 0.0
