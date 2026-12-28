#!/usr/bin/env python3
"""Metadata, default-off and fail-closed boundaries; no input files touched."""
import pathlib,json,re,subprocess
p=pathlib.Path(__file__).resolve().parent
r=json.loads((p/'registry.json').read_text())
keys=r['products']
assert len(keys)==8 and sum(len(v['formats']) for v in keys.values())==10
assert len({f['identity'] for v in keys.values() for f in v['formats']})==10
assert all(set(v['inputKeys'])<=set(r['inputNarHashes']) for v in keys.values())
assert all(re.fullmatch('sha256-[A-Za-z0-9+/]{43}=',v) for v in r['inputNarHashes'].values())
assert len(json.loads((p/'lovelysix-factory.json').read_text()))==96
def run(args,ok):
    code=f'builtins.attrNames (import {p}/default.nix {{ {args} }})'
    res=subprocess.run(['nix','--offline','eval','--impure','--json','--expr',code],capture_output=True,text=True)
    assert (res.returncode==0)==ok,res.stderr
    return json.loads(res.stdout) if ok else None
assert run('pkgs=abort "no force";',True)==[]
assert run('pkgs={config.allowUnfree=true;};products=["asd"];',False) is None
assert run('pkgs={config.allowUnfree=false;};products=["asd"];allowUnfreeStock=true;authorizeLocalInputs=true;',False) is None
assert run('pkgs={config.allowUnfree=true;lib.unique=(x: x);};products=["asd"];allowUnfreeStock=true;authorizeLocalInputs=true;',False) is None
assert run('pkgs={config.allowUnfree=true;lib.unique=(x: x);};products=["k3"];allowUnfreeStock=true;authorizeLocalInputs=true;projections={k3-source="/not-read";juce="/not-read";};',False) is None
assert run('pkgs={config.allowUnfree=true;lib.unique=(x: x);};products=["asd"];allowUnfreeStock=true;authorizeLocalInputs=true;projections={asd-source="/not-read";asd-notices-vst3="/not-read";asd-notices-clap="/not-read";};',True)==["asd4op-clap","asd4op-vst3"]
for f in p.glob('*.nix'):
    subprocess.run(['nix-instantiate','--parse',str(f)],check=True,stdout=subprocess.DEVNULL)
    assert not re.search(r'/home/|/nix/store/|/tmp/',f.read_text(),re.I)
print('Eight stock products, ten format identities, default-off and missing-input gates: PASS')
