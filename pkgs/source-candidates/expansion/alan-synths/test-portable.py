#!/usr/bin/env python3
"""Positive metadata plus synthetic fail-closed tests, no source acquisition."""
from pathlib import Path
import runpy
import tempfile

HERE=Path(__file__).resolve().parent
M=runpy.run_path(str(HERE/'materialize-portable.py'))
materialize=M['materialize']; actions=M['ACTIONS']; leaves=M['LEAVES']; reg=M['REG']
assert len(actions)==1
assert sum(len(leaves[k]) for k in actions)==123
local_count=0
for key,a in actions.items():
    assert reg[key]['kind']=='derivative' and not reg[key]['publicAdmission']
    assert set(a)=={x['path'] for x in leaves[key]}
    row={x['path']:x for x in leaves[key]}
    for path,act in a.items():
        mode=act['mode']
        if mode in ('local-code','replace-upstream'):
            p=HERE/act['source']; assert not p.is_symlink() and M['sha'](p.read_bytes())==row[path]['sha256'];local_count+=1
        elif mode=='patch-upstream':
            assert act['patch'] in {p['file'] for p in reg[key]['prepatchedProvenance']}
        elif mode=='external-local':assert (key,path)==('am08-scalar','DERIVATIVE-NOTICE.md')
        elif mode=='generate':assert (key,path)==('am08-scalar','dsp/ScalarFactoryData.inc')
        else:assert mode=='copy-upstream' and row[path]['originKind']=='exact-upstream'
assert local_count==2

def rejects(fn):
    try:fn()
    except (ValueError,FileExistsError,FileNotFoundError):return
    raise AssertionError('unexpected acceptance')

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp).resolve(); bad=root/'bad'; bad.write_text('synthetic wrong hash')
    out=root/'new'; key='am08-scalar'
    mapping={r['upstream']['path']:str(bad) for r in leaves[key] if 'upstream' in r}
    rejects(lambda:materialize('am08-scalar',{},out));assert not out.exists()
    rejects(lambda:materialize(key,{},out,True));assert not out.exists()
    rejects(lambda:materialize(key,mapping|{'surprise':str(bad)},out,True));assert not out.exists()
    rejects(lambda:materialize(key,mapping,out,True));assert not out.exists()
    link=root/'link';link.symlink_to(bad)
    rejects(lambda:materialize(key,{k:str(link) for k in mapping},out,True));assert not out.exists()
    out.mkdir(); keep=out/'keep';keep.write_text('preserve')
    rejects(lambda:materialize(key,mapping,out,True));assert keep.read_text()=='preserve'
    indirect=root/'indirect';indirect.symlink_to(out,target_is_directory=True)
    rejects(lambda:materialize(key,mapping,indirect/'another',True));assert not (out/'another').exists()
print('1 composite plan, 123 leaves, 2 local deltas; seven synthetic rejection tests passed')
