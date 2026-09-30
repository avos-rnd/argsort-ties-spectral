# -*- coding: utf-8 -*-
"""Probing the sort kernel: the hard-coded 256 and the one-element jump.

Where the constant comes from
-----------------------------
NumPy (>= 1.25, x86) delegates ``argsort`` to Intel's vendored
``x86-simd-sort``.  Its sources contain a literal ``256`` separating two
regimes:

* arrays of length **<= 256** are sorted by bitonic networks -- fixed
  comparison grids which leave a *fully* tied array in its original order but
  are not exactly stable on partially tied data (at L = 2 the injected
  rank-index trend is about 0.85 of the order-preserving value, and the idiom's
  lambda_max differs from ordinal ranking in every window; R37);
* longer arrays go through a two-sided AVX partition built on
  ``mask_compressstoreu``, where equal elements are demonstrably reordered.

That constant yields a falsifiable prediction: the tie-breaking behaviour, and
with it the magnitude of the spectral failure, must change **between array
lengths 256 and 257** -- not gradually, not at a round number like 400, but at
one element.  :func:`stability_probe` tests it on deterministic inputs with no
randomness whatsoever, so a positive result cannot be a sampling accident.

What the probe measures
-----------------------
``stability``
    Fraction of positions that a fully tied array keeps under ``argsort``.
    1.0 means the kernel preserved the order of occurrence exactly.
``rank_index_correlation``
    Correlation between the idiom's ranks of an alternating binary pattern and
    the time index -- the injected common component, measured directly.

Provenance caveat
-----------------
The constant was read in the upstream main branch, while a given NumPy release
vendors a specific commit.  The probe is therefore the authority: it measures
the kernel that is actually installed.

Platform dependence, stated precisely
-------------------------------------
Below 257 the behaviour is bitwise identical everywhere tested.  Above it the
magnitude is determined by the host's SIMD kernel: AVX-512 machines reproduce a
probe value of 0.13545 bitwise (and the entire 16-cell failure map bitwise),
AVX2 machines reproduce 0.2311 bitwise -- two deterministic sub-regimes about
25 standard errors apart.  The unstable regime is therefore not chaos; it is a
function of a coordinate that no one was recording, which is why
:func:`platform_row` records it.
"""

from __future__ import annotations

import platform
import subprocess

import numpy as np

__all__ = ["SIMD_SORT_THRESHOLD", "DEFAULT_PROBE_LENGTHS", "stability_probe",
           "cpu_model", "has_avx512", "platform_row"]

#: The literal found in the vendored ``x86-simd-sort`` sources: arrays of at
#: most this length take the bitonic path.
SIMD_SORT_THRESHOLD = 256

#: Lengths probed by default.  They bracket the threshold tightly (255, 256,
#: 257) and extend far enough on both sides to show that nothing else happens.
DEFAULT_PROBE_LENGTHS = (50, 100, 200, 255, 256, 257, 300, 400, 512, 1600)


def stability_probe(lengths=DEFAULT_PROBE_LENGTHS):
    """Measure tie-breaking stability and injected trend as a function of length.

    Parameters
    ----------
    lengths : sequence of int, default :data:`DEFAULT_PROBE_LENGTHS`
        Array lengths to probe.

    Returns
    -------
    list of dict
        One record per length with keys ``w``, ``stability`` and
        ``rank_index_correlation``.

    Notes
    -----
    Both inputs are deterministic -- an all-zero array and an alternating
    ``1, 0, 1, 0, ...`` pattern -- so the probe consumes no randomness and its
    output is a property of the installed kernel alone.  This is what makes the
    256/257 jump a *surgical* confirmation rather than a statistical one.

    Examples
    --------
    >>> rows = stability_probe([256, 257])                 # doctest: +SKIP
    >>> rows[0]['stability'], rows[1]['stability']         # doctest: +SKIP
    (1.0, 0.0)
    """
    rows = []
    for w in lengths:
        z = np.argsort(np.zeros(w))                          # pure ties
        stability = float(np.mean(z == np.arange(w)))        # 1.0 = order preserved
        x2 = np.tile(np.array([1.0, 0.0]), (w + 1) // 2)[:w]  # binary pattern
        r2 = np.argsort(np.argsort(x2)).astype(np.float64)
        trend = float(np.corrcoef(r2, np.arange(w))[0, 1])
        rows.append({'w': w, 'stability': stability,
                     'rank_index_correlation': trend})
    return rows


def cpu_model() -> str:
    """Best-effort CPU model string.

    Returns
    -------
    str
        The model name, or ``'unknown'`` if it cannot be determined.

    Notes
    -----
    This field is mandatory in the platform registry, not decorative: the
    dispatch of ``x86-simd-sort`` depends on the CPU's SIMD flags, and without
    the model the two deterministic sub-regimes of the unstable path look like
    irreproducibility.
    """
    try:
        if platform.system() == 'Linux':
            with open('/proc/cpuinfo') as fh:
                for line in fh:
                    if line.startswith('model name'):
                        return line.split(':', 1)[1].strip()
        if platform.system() == 'Darwin':
            return subprocess.check_output(
                ['sysctl', '-n', 'machdep.cpu.brand_string'],
                text=True, timeout=5).strip()
    except Exception:
        pass
    return 'unknown'


def has_avx512():
    """Whether the host advertises the AVX-512 foundation flag.

    Returns
    -------
    bool or str or None
        ``True``/``False`` on Linux; the string ``'n/a (<machine>)'`` on
        non-Linux hosts, where the flag is not exposed and, on ARM, not
        meaningful; ``None`` if the check itself failed.

    Notes
    -----
    Returning a string rather than ``False`` on macOS is deliberate: recording
    "not applicable" and "absent" as the same value would have merged the ARM
    rows with the AVX2 rows in the registry and hidden the very distinction the
    registry exists to make.
    """
    if platform.system() != 'Linux':
        return 'n/a (' + platform.machine() + ')'
    try:
        with open('/proc/cpuinfo') as fh:
            return bool('avx512f' in fh.read())
    except Exception:
        return None


def platform_row(run_stamp, mode, n_replicates, probe_rows, bridge_fpr,
                 tie_level_fprs, numpy_version):
    """Assemble one row of the platform registry.

    Every run of the reproduction notebook writes exactly one such row.  The
    registry is what turned an apparent irreproducibility into a measured
    dependence on a named hardware feature.

    Parameters
    ----------
    run_stamp : str
        Timestamp identifying the run.
    mode : str
        Run mode (``'PAPER'`` or the fast platform probe).
    n_replicates : int
        Replicates per cell in this run.
    probe_rows : list of dict
        Output of :func:`stability_probe`; must include lengths 256 and 257.
    bridge_fpr : dict
        Realised false-positive rate of the idiom on binary data at
        ``w = 256`` and ``w = 257``, keyed by window length.
    tie_level_fprs : dict
        Realised rates by ``(L, variant)`` for the small ``L`` used in the
        registry, e.g. ``{(2, 'idiom'): 1.0, (2, 'midranks'): 0.01005, ...}``.
    numpy_version : str
        ``numpy.__version__`` of the running environment.

    Returns
    -------
    dict
        A flat record suitable for a one-row ``DataFrame``.
    """
    by_w = {r['w']: r for r in probe_rows}
    return {
        'arch': platform.machine(), 'system': platform.system(),
        'cpu': cpu_model(), 'avx512f': has_avx512(), 'os': platform.platform(),
        'numpy': numpy_version, 'python': platform.python_version(),
        'run_stamp': run_stamp, 'MODE': mode, 'N_MARG': n_replicates,
        'stab_w256': by_w[256]['stability'],
        'stab_w257': by_w[257]['stability'],
        'fpr_w256': bridge_fpr[256], 'fpr_w257': bridge_fpr[257],
        'fpr_L2_argsort': tie_level_fprs[(2, 'idiom')],
        'fpr_L2_midranks': tie_level_fprs[(2, 'midranks')],
        'fpr_L3_argsort': tie_level_fprs[(3, 'idiom')],
        'fpr_L4_argsort': tie_level_fprs[(4, 'idiom')],
    }
