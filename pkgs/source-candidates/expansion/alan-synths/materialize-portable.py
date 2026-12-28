#!/usr/bin/env python3
"""Offline positive-leaf assembly; no fetch, no public admission."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import stat
import subprocess
import sys

HERE = Path(__file__).resolve().parent
V = runpy.run_path(str(HERE / 'verify-projections.py'))
REG = V['REGISTRY']['products']
LEAVES = V['LEAVES']
ACTIONS = json.loads((HERE / 'portable-actions.json').read_text())
require = V['require']

def verified_file(p):
    require(p.is_absolute(), 'absolute caller input required')
    for parent in (p, *p.parents):
        require(not parent.is_symlink(), f'indirect input: {parent.name}')
    require(stat.S_ISREG(p.stat().st_mode), 'regular caller input required')
    return p.read_bytes()

def sha(b):
    return hashlib.sha256(b).hexdigest()

def check_upstream(row, path):
    d = verified_file(path)
    u = row['upstream']
    require(sha(d) == u['sha256'], f'upstream SHA mismatch: {u["path"]}')
    git = hashlib.sha1(b'blob ' + str(len(d)).encode() + b'\0' + d).hexdigest()
    require(git == u['gitBlob'], f'upstream blob mismatch: {u["path"]}')
    return d

def put(root, row, content):
    rel = row['path']
    require(V['safe_rel'](rel), 'unsafe destination')
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f:
        f.write(content)
    p.chmod(0o755 if row['executable'] else 0o644)
    return p

def materialize(key, mapping, output, allow_private_held=False):
    V['verify_metadata']()
    require(key in ACTIONS, 'unknown composite projection')
    require(not REG[key]['privateHeld'] or allow_private_held, 'AM08 private hold; explicit private flag required')
    rows = LEAVES[key]
    actions = ACTIONS[key]
    require(set(actions) == {r['path'] for r in rows}, 'incomplete action map')
    upstream = {r['upstream']['path'] for r in rows if 'upstream' in r}
    upstream |= {r['path'] for r in rows if actions[r['path']]['mode']=='external-local'}
    require(isinstance(mapping, dict) and set(mapping) == upstream, 'caller input leaves must exactly match approved upstream set')
    require(output.is_absolute() and output.parent.is_dir(), 'existing absolute scratch parent required')
    for p in output.parent.parents:
        require(not p.is_symlink(), 'indirect scratch parent')
    require(not output.parent.is_symlink(), 'indirect scratch parent')
    output.mkdir(mode=0o755, exist_ok=False)
    try:
        for row in rows:
            rel = row['path']; action = actions[rel]; mode = action['mode']
            d = check_upstream(row, Path(mapping[row['upstream']['path']])) if 'upstream' in row else None
            if mode in ('local-code', 'replace-upstream'):
                source = action['source']
                require(V['safe_rel'](source) and source == f'portable-deltas/{key}/{rel}', 'bad local source path')
                d = verified_file(HERE/source)
            if mode=='external-local':
                d=verified_file(Path(mapping[rel]));require(sha(d)==row['sha256'],'external source notice mismatch')
            if mode == 'generate':
                require(key == 'am08-scalar' and rel == 'dsp/ScalarFactoryData.inc', 'unknown generator')
                continue
            require(mode in ('local-code','replace-upstream','copy-upstream','patch-upstream','external-local') and d is not None, 'unknown action')
            p = put(output, row, d)
            if mode == 'patch-upstream':
                patch = action['patch']
                registered = {q['file']:q for q in REG[key]['prepatchedProvenance']}
                require(patch in registered, 'unregistered projection patch')
                proc = subprocess.run(['patch','--batch','--forward','--fuzz=0','--no-backup-if-mismatch',str(p),'-i',str(HERE/patch)], capture_output=True,text=True)
                require(proc.returncode == 0 and 'offset' not in proc.stdout and 'fuzz' not in proc.stdout, f'patch failed: {rel}: {proc.stdout} {proc.stderr}')
        if key == 'am08-scalar':
            # Only our already-hash-pinned generator and positively matched PRM scalars.
            generator = next(r for r in rows if r['path'] == 'tools/make_scalar_factory.py')
            require(sha((output/generator['path']).read_bytes()) == generator['sha256'], 'unreviewed generator')
            subprocess.run([sys.executable,'-I','-B',str(output/generator['path'])],cwd=output,check=True)
        n = V['verify_projection'](key,output)
        require(n == len(rows), 'incomplete output')
    except BaseException:
        shutil.rmtree(output)
        raise
    return n

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('product',choices=sorted(ACTIONS))
    p.add_argument('--input-map',type=Path,required=True,help='private JSON exactly mapping upstream relative leaf names to approved absolute regular files')
    p.add_argument('--output',type=Path,required=True,help='exclusive new directory under controlled absolute scratch')
    p.add_argument('--allow-private-held',action='store_true',help='AM08 private verification only')
    a=p.parse_args()
    count=materialize(a.product,json.loads(a.input_map.read_text()),a.output,a.allow_private_held)
    print(f'{a.product}: {count} exact projected leaves; NAR, executable bits and patch pre/postimages verified')

if __name__=='__main__':main()
