# -*- coding: utf-8 -*-
"""Readers for the saved run artifacts, with schema normalisation.

Every number in the manuscript is rendered from the CSV files under ``data/``.
The shipped artifacts came out of the pre-release pipeline, whose column names
and factor levels were Russian, and they are preserved **byte-for-byte**:
rewriting a run's output after the fact would break exactly the provenance the
paper relies on.  The translation lives here instead, so downstream code sees
one vocabulary regardless of which schema a file uses.

Numbers are never touched, only labels.

The platform registry
---------------------
:func:`load_platform_registry` concatenates every run's one-line registry entry
into a single table.  Two of the eight shipped rows predate the introduction of
the ``cpu`` and ``avx512f`` columns; they are kept, with those fields missing,
because dropping them would hide the two runs that motivated adding the columns
in the first place.
"""

from __future__ import annotations

import glob
import json
import os

import pandas as pd

__all__ = ["COLUMN_MAP", "VALUE_MAP", "load", "load_scorecard", "load_manifest",
           "load_platform_registry", "normalise", "TIE_VARIANT_COLUMNS"]

#: Column-name translations applied to any loaded table.
COLUMN_MAP = {
    # tie level scan
    'уровней': 'levels',
    'argsort (как в проекте)': 'idiom',
    'midranks (стандартный Спирмен)': 'midranks',
    'случайный разрыв': 'randomized',
    'ordinal (детерминир. идиома, = pandas first)': 'ordinal',
    # failure map
    'порог': 'threshold',
    'FPR argsort': 'FPR idiom',
    'ср. lmax argsort': 'mean lmax idiom',
    'ср. lmax midranks': 'mean lmax midranks',
    # sort probe
    'стабильность (нули)': 'stability',
    'ранг-индекс корр.': 'rank_index_correlation',
    'тренд argsort': 'trend idiom',
    'тренд ordinal': 'trend ordinal',
    'отношение': 'ratio',
    # likert field test
    'перестановок': 'permutations',
    'ДИ95 argsort': 'CI95 idiom',
    'ДИ95 midranks': 'CI95 midranks',
    'ср. lmax argsort (реальные окна)': 'mean lmax idiom (real windows)',
    'ср. lmax midranks (реальные окна)': 'mean lmax midranks (real windows)',
    # code search
    'запрос': 'query', 'найдено файлов': 'files found', 'дата': 'date',
    'репозиторий': 'repository', 'файл': 'path',
    # scorecard
    'ID': 'id', 'факт': 'fact', 'что': 'what', 'записано': 'recorded',
    'получено': 'obtained', 'статус': 'status', 'отклонение': 'deviation',
}

#: Factor-level translations, applied per column.
VALUE_MAP = {
    'status': {'СОВПАЛО': 'MATCH', 'РАСХОЖДЕНИЕ': 'MISMATCH',
               'СПРАВОЧНО': 'REFERENCE', 'НЕТ МОЩНОСТИ': 'NO POWER',
               'не проверено': 'not checked'},
}

#: Canonical column order of the four tie-breaking variants in the level scan.
TIE_VARIANT_COLUMNS = ('idiom', 'midranks', 'randomized', 'ordinal')


def normalise(df: pd.DataFrame) -> pd.DataFrame:
    """Translate legacy column names and factor levels.

    Parameters
    ----------
    df : pandas.DataFrame
        Table as read from disk, in either schema.

    Returns
    -------
    pandas.DataFrame
        A copy with canonical English labels; idempotent on already-canonical
        input.
    """
    out = df.rename(columns=COLUMN_MAP)
    for col, mapping in VALUE_MAP.items():
        if col in out.columns:
            out[col] = out[col].replace(mapping)
    return out


def load(run_dir: str, name: str) -> pd.DataFrame:
    """Load one artifact table and normalise its schema.

    Parameters
    ----------
    run_dir : str
        Directory of a run, e.g. ``'data/TIES_X86_2'``.
    name : str
        Table name without extension, e.g. ``'tie_levels'``.

    Returns
    -------
    pandas.DataFrame
        The table with canonical labels.

    Raises
    ------
    FileNotFoundError
        If that run does not contain the table.  Runs differ in coverage by
        design -- the fast platform probe writes no failure map -- and a
        missing table is a fact about the run.
    """
    path = os.path.join(run_dir, f'{name}.csv')
    if not os.path.exists(path):
        raise FileNotFoundError(
            f'{path} does not exist: this run does not contain table {name!r}')
    return normalise(pd.read_csv(path))


def load_scorecard(run_dir: str) -> pd.DataFrame:
    """Load the reproducibility scorecard of a run.

    Parameters
    ----------
    run_dir : str
        Directory of a run.

    Returns
    -------
    pandas.DataFrame
        Claim-by-claim verdicts with English statuses.

    Notes
    -----
    Most claims here are ``REFERENCE`` on purpose: the quantities are
    platform-dependent, and a ``MATCH``/``MISMATCH`` verdict on them would be
    meaningful only together with a platform label.  The one hard gate is the
    midranks control.
    """
    return load(run_dir, 'scorecard')


def load_manifest(run_dir: str) -> dict:
    """Load the run manifest (parameters, versions, timings, environment).

    Parameters
    ----------
    run_dir : str
        Directory of a run.

    Returns
    -------
    dict
        The manifest as written by the notebook.
    """
    with open(os.path.join(run_dir, 'manifest.json'), encoding='utf-8') as fh:
        return json.load(fh)


def load_platform_registry(registry_dir: str = 'data/platforms') -> pd.DataFrame:
    """Concatenate the per-run platform registry rows into one table.

    Parameters
    ----------
    registry_dir : str, default ``'data/platforms'``
        Directory holding ``<arch>_<stamp>.csv`` files, one row each.

    Returns
    -------
    pandas.DataFrame
        One row per run, sorted by run stamp, with the source file name in a
        ``source`` column.

    Notes
    -----
    This table is the evidence for the paper's sharpest claim: the magnitude of
    the unstable-regime failure is a deterministic function of the host's SIMD
    kernel.  Rows with ``avx512f == True`` reproduce 0.13545 bitwise; rows with
    ``avx512f == False`` reproduce 0.2311 bitwise; the ARM rows, where the
    vendored SIMD sort is not used at all, form a third group.
    """
    frames = []
    for path in sorted(glob.glob(os.path.join(registry_dir, '*.csv'))):
        df = pd.read_csv(path)
        df['source'] = os.path.basename(path)
        frames.append(df)
    if not frames:
        raise FileNotFoundError(f'no registry rows found in {registry_dir!r}')
    out = pd.concat(frames, ignore_index=True, sort=False)
    return normalise(out).sort_values('run_stamp').reset_index(drop=True)
