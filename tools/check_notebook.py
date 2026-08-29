# -*- coding: utf-8 -*-
"""Static checks that a reproduction notebook cannot fail in ways we have already met.

Run before handing a notebook to a long compute session::

    python tools/check_notebook.py notebooks/*.ipynb

The checks are deliberately cheap and static -- nothing is executed. Each one exists
because the corresponding defect actually happened in this project:

``claims``
    Every ``check('ID', ...)`` must have a matching ``claim('ID', ...)``. An unregistered
    id raises ``KeyError`` *inside* the run, after the compute is spent and before the
    scorecard is written, so the whole session is lost.
``newlines``
    Notebook ``source`` lists must carry trailing newlines on every line but the last.
    Without them Jupyter concatenates a cell into a single line and the run dies on the
    first cell. An AST check that joins lines with ``\n`` masks this, so the check here
    concatenates exactly as Jupyter does.
``syntax``
    Every code cell parses, again with Jupyter's concatenation.
``names``
    No name is loaded before anything binds it, scanning cells in execution order. This
    catches a cell that only works because of a variable left over from an earlier,
    since-edited session.
``seeds``
    No salted ``hash()`` inside a seed expression: ``hash`` of a string varies between
    processes, so such a run is not reproducible.
"""

from __future__ import annotations

import ast
import builtins
import json
import re
import sys


def cell_text(cell):
    """Concatenate a cell's source exactly as Jupyter does."""
    src = cell['source']
    return src if isinstance(src, str) else ''.join(src)


def check_notebook(path):
    """Run every check on one notebook and return a list of problem strings."""
    nb = json.load(open(path, encoding='utf-8'))
    problems = []

    # -- newlines -----------------------------------------------------------
    for i, c in enumerate(nb['cells']):
        src = c['source']
        if isinstance(src, list) and len(src) > 1 and not all(l.endswith('\n') for l in src[:-1]):
            problems.append(f'cell {i}: source lines lack trailing newlines; '
                            f'Jupyter would render this cell as one line')

    # -- syntax, names, seeds ----------------------------------------------
    known = set(dir(builtins)) | {'__name__', '_'}
    for i, c in enumerate(nb['cells']):
        if c['cell_type'] != 'code':
            continue
        text = cell_text(c)
        try:
            tree = ast.parse(text)
        except SyntaxError as exc:
            problems.append(f'cell {i}: syntax error: {exc}')
            continue
        if re.search(r'default_rng\([^)]*hash\(', text):
            problems.append(f'cell {i}: salted hash() inside a seed - not reproducible '
                            f'across processes')
        binds = set()
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                binds.add(n.name)
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                for a in n.names:
                    binds.add((a.asname or a.name).split('.')[0])
            elif isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
                binds.add(n.id)
            elif isinstance(n, ast.arg):
                binds.add(n.arg)
            elif isinstance(n, ast.ExceptHandler) and n.name:
                binds.add(n.name)
        used = {n.id for n in ast.walk(tree)
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
        missing = sorted(used - binds - known)
        if missing:
            problems.append(f'cell {i}: name(s) used before being bound: {missing}')
        known |= binds

    # -- claims -------------------------------------------------------------
    whole = '\n'.join(cell_text(c) for c in nb['cells'] if c['cell_type'] == 'code')
    registered = set(re.findall(r"claim\('([^']+)'", whole))
    # Ids can reach check() through a loop variable, e.g.
    #     for cid, (K, w) in [('R1.1', (10, 100)), ...]: check(cid, rate)
    # so an id counts as checked if it is passed directly OR appears as a literal
    # anywhere in a cell that calls check().
    checked = set(re.findall(r"check\('([^']+)'", whole))
    id_like = re.compile(r"'((?:R|RA|RG|RL)\d*\.\d+)'")
    for cell in (c for c in nb['cells'] if c['cell_type'] == 'code'):
        text = cell_text(cell)
        if 'check(' in text:
            checked |= set(id_like.findall(text))
    for cid in sorted(checked - registered):
        problems.append(f"check('{cid}') has no matching claim('{cid}') - the run would "
                        f'raise KeyError after the compute is spent')
    for cid in sorted(registered - checked):
        problems.append(f"claim('{cid}') is registered but never checked - it would stay "
                        f"'not checked' and block an all-clear verdict")
    return problems


def main(argv):
    """Check every notebook named on the command line; exit non-zero on any problem."""
    paths = argv[1:] or ['notebooks']
    files = []
    for p in paths:
        if p.endswith('.ipynb'):
            files.append(p)
        else:
            import glob
            files.extend(sorted(glob.glob(p + '/*.ipynb')))
    total = 0
    for f in files:
        problems = check_notebook(f)
        total += len(problems)
        print(f'{f}: {"OK" if not problems else str(len(problems)) + " problem(s)"}')
        for p in problems:
            print('   -', p)
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
