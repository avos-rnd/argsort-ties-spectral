# -*- coding: utf-8 -*-
"""Turn the platform comparison into an intervention on a single host.

Why this exists
---------------
The platform registry compares machines: seven runs, three sort kernels, two
architectures.  That establishes a *correlation* between the host's SIMD kernel
and the magnitude of the failure, and it leaves two things open.  First, the ARM
rows change architecture and library version together, so the two are
confounded.  Second, a between-machine comparison can never rule out some other
coordinate that happens to co-vary with the CPU.

NumPy exposes the dispatch table through ``NPY_DISABLE_CPU_FEATURES``, read once
at import time.  Disabling the AVX-512 and then the AVX2 dispatch targets on one
machine therefore *moves the same host between kernels* while holding the
architecture, the operating system, the library versions, the data and the seeds
fixed.  Correlation becomes intervention.

How to run
----------
Each configuration needs a fresh interpreter, because NumPy reads the variable
at import::

    python tools/simd_intervention.py            # runs all three in subprocesses
    python tools/simd_intervention.py --one none # one configuration, in-process

Writes ``data/SIMD_INTERVENTION/intervention.csv`` and ``provenance.json``.

The feature names moved
-----------------------
On NumPy 2.0--2.2 the AVX-512 dispatch targets are named ``AVX512_SKX`` and
friends; from 2.3 the x86 targets were regrouped as ``X86_V3`` (AVX2/FMA3) and
``X86_V4`` (AVX-512).  Naming a feature that is not in the dispatch table is not
an error: NumPy emits an ``ImportWarning``, which Python hides by default, and
the intervention silently does nothing.  This script therefore takes the
intersection with the live dispatch table and *asserts* afterwards that the
feature actually went away.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUTDIR = REPO / 'data' / 'SIMD_INTERVENTION'

#: Candidate dispatch-target names per configuration, across NumPy versions.
#: The live dispatch table decides which of them exist; see module docstring.
CANDIDATES = {
    'none': [],
    'avx512': ['X86_V4', 'AVX512_ICL', 'AVX512_SPR',
               'AVX512F', 'AVX512CD', 'AVX512_SKX', 'AVX512_CLX', 'AVX512_CNL'],
    'avx2': ['X86_V3', 'X86_V4', 'AVX512_ICL', 'AVX512_SPR',
             'AVX512F', 'AVX512CD', 'AVX512_SKX', 'AVX512_CLX', 'AVX512_CNL',
             'AVX2', 'FMA3'],
}

MODES = ('none', 'avx512', 'avx2')

#: What each configuration is expected to select, for the run log only.
EXPECTED = {'none': 'host default', 'avx512': 'AVX2 path', 'avx2': 'scalar path'}


def _dispatch_targets():
    """Names NumPy will accept in ``NPY_DISABLE_CPU_FEATURES`` on this build."""
    import numpy._core._multiarray_umath as mu
    return set(mu.__cpu_dispatch__)


def disable_string(mode):
    """The value to put in the environment for ``mode`` on *this* NumPy build.

    Returns the intersection of :data:`CANDIDATES` with the live dispatch table,
    so that no name is passed that NumPy would merely warn about.
    """
    if mode == 'none':
        return ''
    targets = _dispatch_targets()
    return ','.join(n for n in CANDIDATES[mode] if n in targets)


def measure(mode):
    """Probe and realised levels for the configuration already in effect.

    Returns
    -------
    dict
        One flat record: the dispatch state actually in effect, the injected
        trend either side of the kernel's length threshold, and the realised
        level of the idiom at ``w`` = 256 and 257 plus the level scan at
        ``L`` = 2, 3, 4.
    """
    import numpy as np
    import numpy._core._multiarray_umath as mu
    from tiespectra import (simulate_discrete_lmax, stability_probe,
                            tie_level_scan, neff_threshold, C_CALIBRATED,
                            TracyWidom1)

    feats = mu.__cpu_features__
    # Read the state back over the names NumPy actually dispatches on. Raw
    # feature names such as 'AVX2' stay True after a successful intervention on
    # NumPy >= 2.3, because there they are not dispatch targets -- reading them
    # would report the CPU, not the kernel that will run.
    live = {n: bool(feats.get(n, False)) for n in mu.__cpu_dispatch__}
    disabled = [n for n in
                (os.environ.get('NPY_DISABLE_CPU_FEATURES', '') or '').split(',') if n]

    tw = TracyWidom1()
    crit = tw.ppf(0.99)

    probe = {r['w']: r for r in stability_probe([256, 257, 400])}
    rec = {
        'mode': mode,
        'expected_path': EXPECTED[mode],
        'npy_disabled_features': ','.join(disabled) or 'none',
        'dispatch_live': ' '.join(f'{n}={"on" if v else "off"}' for n, v in live.items()),
        'numpy': np.__version__,
        'arch': platform.machine(),
        'cpu_has_avx512f': bool(feats.get('AVX512F', False)),
    }
    rec['_live'] = live
    rec['_disabled'] = disabled
    for w in (256, 257, 400):
        rec[f'stab_w{w}'] = probe[w]['stability']
        rec[f'trend_w{w}'] = probe[w]['rank_index_correlation']

    for w in (256, 257):
        rng = np.random.default_rng([20260815, 35, w])
        v = simulate_discrete_lmax(10, w, 2, 20000, rng, 'idiom')
        rec[f'fpr_w{w}'] = float((v > neff_threshold(10, w, C_CALIBRATED, crit)).mean())

    thr200 = neff_threshold(10, 200, C_CALIBRATED, crit)
    rows = tie_level_scan(10, 200, [2, 3, 4], 20000, thr200, 20260815,
                          variants=('idiom',), verbose=False)
    for r in rows:
        rec[f"fpr_L{r['levels']}_idiom"] = float(r['idiom'])
    return rec


def run_one(mode, emit_json=False):
    """Apply ``mode`` in this process (NumPy must not be imported yet) and measure."""
    assert 'numpy' not in sys.modules, (
        'NumPy is already imported; the intervention would be recorded but have '
        'no effect. Run this configuration in a fresh interpreter.')
    dis = ''
    if mode != 'none':
        # Importing numpy to read the dispatch table would defeat the point, so
        # do it in a throwaway subprocess.
        dis = subprocess.check_output(
            [sys.executable, '-c',
             'import sys; sys.path.insert(0, %r); '
             'from tools.simd_intervention import disable_string; '
             'print(disable_string(%r), end="")' % (str(REPO), mode)],
            text=True)
        if dis:
            os.environ['NPY_DISABLE_CPU_FEATURES'] = dis
    rec = measure(mode)

    # The assertion the hidden ImportWarning does not give us: every name we
    # asked NumPy to disable must be reported off in the live dispatch table.
    still_on = [n for n in rec.pop('_disabled') if rec['_live'].get(n, False)]
    assert not still_on, f'intervention had no effect on: {still_on}'
    assert mode == 'none' or dis, (
        f'no dispatch target matched for mode {mode!r} on NumPy {rec["numpy"]}; '
        'the intervention would silently do nothing')
    rec.pop('_live')

    if emit_json:
        print('___RECORD___' + json.dumps(rec))
    return rec


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--one', choices=MODES,
                    help='run a single configuration in this process')
    args = ap.parse_args()

    if args.one:
        rec = run_one(args.one, emit_json=True)
        if not sys.stdout.isatty():
            return
        print(rec)
        return

    records = []
    for mode in MODES:
        out = subprocess.check_output(
            [sys.executable, str(Path(__file__).resolve()), '--one', mode],
            text=True, cwd=str(REPO))
        line = [l for l in out.splitlines() if l.startswith('___RECORD___')][0]
        rec = json.loads(line[len('___RECORD___'):])
        records.append(rec)
        print(f"  {mode:>7} -> {rec['expected_path']:<13} "
              f"FPR(257) = {rec['fpr_w257']:.5f}  "
              f"trend(257) = {rec['trend_w257']:+.6f}")

    import pandas as pd
    OUTDIR.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(records)
    df.to_csv(OUTDIR / 'intervention.csv', index=False)
    (OUTDIR / 'provenance.json').write_text(json.dumps({
        'what': 'SIMD dispatch intervention on a single host',
        'host_arch': records[0]['arch'],
        'host_cpu_has_avx512f': records[0]['cpu_has_avx512f'],
        'numpy': records[0]['numpy'],
        'python': platform.python_version(),
        'os': platform.platform(),
        'seed': 20260815,
        'n_replicates': 20000,
        'note': ('Each configuration ran in its own interpreter, because NumPy '
                 'reads NPY_DISABLE_CPU_FEATURES at import time. The dispatch '
                 'state recorded per row is read back from '
                 'numpy._core._multiarray_umath.__cpu_features__ after import, '
                 'not assumed from the environment variable.'),
    }, indent=2) + '\n')
    print(f'wrote {OUTDIR}/intervention.csv')


if __name__ == '__main__':
    main()
