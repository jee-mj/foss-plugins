#!/usr/bin/env python3
"""Verify explicitly authorized local inputs outside the Nix store."""
import hashlib,json,pathlib,stat,subprocess,sys
p=pathlib.Path(__file__).resolve().parent
spec=json.loads((p/'registry.json').read_text())
mapping=json.loads(pathlib.Path(sys.argv[1]).read_text())
assert set(mapping)<=set(spec['inputNarHashes'])
for key,path in mapping.items():
    path=pathlib.Path(path)
    assert path.is_absolute() and not path.is_symlink()
    got=subprocess.check_output(['nix','hash','path',str(path)],text=True).strip()
    assert got==spec['inputNarHashes'][key],key
    print(key,'NAR verified')
leaves=json.loads((p/'stock-leaves.json').read_text())
for key,files in leaves.items():
    if key+'-source' not in mapping:continue
    src=pathlib.Path(mapping[key+'-source'])
    for f in files:
        if key=='zeta' and f['path']=='src/plugin/PluginProcessor.cpp':
            if 'zeta-processor' not in mapping:continue
            path=pathlib.Path(mapping['zeta-processor'])
        else:path=src/f['path']
        assert stat.S_ISREG(path.lstat().st_mode)
        b=path.read_bytes()
        assert len(b)==f['bytes'] and hashlib.sha256(b).hexdigest()==f['sha256']
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==f['git_blob']
    print(key,'pinned leaf identities verified')
if 'lovelysix-bank' in mapping:
    subprocess.check_call([sys.executable,str(p/'verify-lovelysix-bank.py'),mapping['lovelysix-bank'],str(p/'lovelysix-factory.json')])
