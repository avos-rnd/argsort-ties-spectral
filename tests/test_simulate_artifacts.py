# -*- coding: utf-8 -*-
"""The experiment drivers and the shipped run artifacts.

Everything runs at toy volume: these tests check contracts and directions, not
levels. The levels are what the notebook measures, on a labelled platform.
"""

from __future__ import annotations

import glob
import os
import re

import numpy as np
import pandas as pd
import pytest

from tiespectra import (C_CALIBRATED, TracyWidom1, failure_map, load,
                        load_manifest, load_platform_registry, neff_threshold,
                        permutation_null_fpr, simulate_discrete_lmax,
                        tie_level_scan)
from tiespectra.artifacts import COLUMN_MAP, TIE_VARIANT_COLUMNS

CYRILLIC = re.compile('[Ѐ-ӿ]')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = ('TIES_X86', 'TIES_X86_2', 'TIES_AVX512', 'TIES_ARM', 'TIES_ARM_2')


# ------------------------------------------------------------- simulation ----

def test_simulate_discrete_shapes_and_determinism():
    a = simulate_discrete_lmax(5, 60, 2, 64, np.random.default_rng(1), 'idiom', 32)
    b = simulate_discrete_lmax(5, 60, 2, 64, np.random.default_rng(1), 'idiom', 32)
    assert a.shape == (64,) and np.array_equal(a, b)


def test_tie_level_scan_orders_the_failure_by_level(crit99):
    """More levels, fewer ties, smaller failure -- the shape of the whole paper."""
    thr = neff_threshold(5, 60, C_CALIBRATED, crit99)
    rows = tie_level_scan(5, 60, [2, 8], 400, thr, seed=1,
                          variants=('idiom', 'midranks'), batch=200, verbose=False)
    assert [r['levels'] for r in rows] == [2, 8]
    assert rows[0]['idiom'] > rows[1]['idiom'], 'binary data was not the worst case'
    for r in rows:
        assert 0.0 <= r['midranks'] <= 0.2, 'the control drifted'


def test_failure_map_covers_the_requested_grid(crit99):
    rows = failure_map([5], [60, 120], 200, seed=2, crit=crit99,
                       c=C_CALIBRATED, alpha=0.01, batch=200, verbose=False)
    assert len(rows) == 2
    for r in rows:
        assert {'K', 'w'} <= set(r)


def test_permutation_null_reports_both_directions(crit99):
    """Inflation under the null and deflation on real windows, in one call."""
    rng = np.random.default_rng(5)
    data = rng.integers(1, 6, size=(400, 5)).astype(float)   # 5-point Likert
    thr = neff_threshold(5, 60, C_CALIBRATED, crit99)
    out = permutation_null_fpr(data, 5, 60, 200, thr, rng, block=100)
    for key in ('fpr_idiom', 'fpr_midranks', 'mean_lmax_idiom', 'mean_lmax_midranks'):
        assert key in out, f'{key} missing'
    assert 0.0 <= out['fpr_idiom'] <= 1.0
    assert 0.0 <= out['fpr_midranks'] <= 1.0


# -------------------------------------------------------------- artifacts ----

@pytest.mark.parametrize('run', RUNS)
def test_every_shipped_run_is_present(run):
    assert os.path.isdir(os.path.join(ROOT, 'data', run)), f'data/{run} is missing'


@pytest.mark.parametrize('run', RUNS)
def test_tie_levels_loads_with_english_columns(run):
    df = load(os.path.join(ROOT, 'data', run), 'tie_levels')
    stray = [c for c in df.columns if CYRILLIC.search(str(c))]
    assert not stray, f'{run}/tie_levels.csv has untranslated columns: {stray}'
    assert any(c in df.columns for c in TIE_VARIANT_COLUMNS)


@pytest.mark.parametrize('run', RUNS)
def test_manifest_keeps_its_provenance(run):
    m = load_manifest(os.path.join(ROOT, 'data', run))
    assert m['seed'] == 20260815
    assert 'versions' in m and 'numpy' in m['versions']


def test_no_absolute_home_paths_survive_in_any_manifest():
    """Release hygiene, enforced rather than remembered.

    Two ARM manifests carried a personal absolute path and were redacted for
    release. This test is what stops the next run from reintroducing one.
    """
    for p in glob.glob(os.path.join(ROOT, 'data', '*', 'manifest.json')):
        text = open(p, encoding='utf-8').read()
        assert '/Users/' not in text and '/home/' not in text, f'{p} leaks a home directory'


def test_the_two_avx512_runs_agree_on_every_shared_column():
    """The AVX-512 replication claim, checked from inside the repository.

    ``TIES_AVX512`` carries CPU flags; ``TIES_AVX512_PRIOR`` is the earlier
    session that predates the platform registry. They are claimed to be the same
    kernel. That claim rests on their numbers agreeing exactly -- so it is
    tested, not asserted in prose.
    """
    a_dir = os.path.join(ROOT, 'data', 'TIES_AVX512')
    b_dir = os.path.join(ROOT, 'data', 'TIES_AVX512_PRIOR')
    assert os.path.isdir(b_dir), 'the prior AVX-512 tables are missing'
    for name in ('sort_probe', 'sort_probe_fpr', 'tie_levels', 'tie_map'):
        a = pd.read_csv(os.path.join(a_dir, f'{name}.csv'))
        b = pd.read_csv(os.path.join(b_dir, f'{name}.csv'))
        shared = [c for c in b.columns if c in a.columns]
        assert shared, f'{name}: no shared columns at all'
        pd.testing.assert_frame_equal(a[shared], b[shared],
                                      check_dtype=False, obj=f'{name} shared columns')


def test_platform_registry_lists_the_kernels_the_paper_claims():
    reg = load_platform_registry(os.path.join(ROOT, 'data', 'platforms'))
    assert len(reg) >= 5
    assert set(reg['arch']) >= {'x86_64', 'arm64'}
    fprs = sorted(round(float(v), 5) for v in reg['fpr_w257'].dropna())
    for expected in (0.13545, 0.23110, 0.73910):
        assert any(abs(f - expected) < 1e-5 for f in fprs), f'{expected} not in {fprs}'


def test_translation_map_has_no_identity_entries():
    for k, v in COLUMN_MAP.items():
        assert k != v, f'COLUMN_MAP maps {k!r} to itself'
