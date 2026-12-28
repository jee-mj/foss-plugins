#!/usr/bin/env python3
"""Metadata and lazy private-selector regression without source inputs."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
subprocess.run([sys.executable, str(HERE / 'verify-projections.py')], check=True)
registry = json.loads((HERE / 'registry.json').read_text())
leaves = json.loads((HERE / 'projection-leaves.json').read_text())
assert sum(len(x) for x in leaves.values()) == 281
assert sum(x['upstreamLeafWitnesses'] for x in registry['products'].values()) == 278
for held in (False, True):
    flag = 'true' if held else 'false'
    expr = ('builtins.attrNames (import ./default.nix { '
            'pkgs=throw "unexpected package evaluation"; '
            'projections=throw "unexpected projection evaluation"; '
            'juceSource=throw "unexpected framework evaluation"; '
            f'allowPrivateHeld={flag}; }})')
    if not held:
        expr = expr.replace('allowPrivateHeld=false;', '')
    result = json.loads(subprocess.check_output(
        ['nix', '--offline', 'eval', '--impure', '--json', '--expr', expr], cwd=HERE))
    assert result == sorted(k for k, row in registry['products'].items() if not row.get('retired',False) and (held or not row['privateHeld']))
    assert ('am08-scalar' in result) == held
    print(f'private selector {flag}: {len(result)} candidate IDs; no source/package evaluation')
