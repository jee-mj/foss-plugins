"""Read-only metadata invariants; no Nix evaluation, store acquisition or builds."""
import hashlib,json,pathlib,re
root=pathlib.Path(__file__).resolve().parent
registry=json.loads((root/'registry.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert registry['schema']=='foss-expansion-rust-source-candidates/1'
assert len(registry['projections'])==6
assert len(registry['products'])==6
assert len({v['productId'] for v in registry['products'].values()})==6
assert sum(len(v['formats']) for v in registry['products'].values())==12
ids=set()
for key,p in registry['products'].items():
    assert p['privateEligibility']=='eligible-local-source'
    assert not p['publicAdmission']
    assert p['publicGate'] and p['license']=='GPL-3.0-or-later'
    for kind in ('source','notice'):
        q=registry['projections'][p[kind+'Projection']]
        assert re.fullmatch(r'sha256-[A-Za-z0-9+/]{43}=',q['narHash'])
        assert re.fullmatch(r'[a-z0-9-]+',q['storeName'])
        assert re.fullmatch(r'[0-9a-f]{40}',q['upstreamRevision'])
        if kind=='source':assert re.fullmatch(r'[0-9a-f]{64}',q['cargoLockSha256'])
    for fmt,v in p['formats'].items():
        assert fmt in ('vst3','clap')
        t=(fmt,v['identity'])
        assert t not in ids
        ids.add(t)
for n,h in registry['patches'].items():assert sha(root/'patches'/n)==h
for n,q in registry['receipts'].items():assert sha(root/'receipts'/n)==q['sha256']
for q in root.rglob('*'):
    if q.is_file():
        b=q.read_bytes()
        assert b'/' + b'home/' not in b and b'/' + b'nix/store/' not in b and b'file:' + b'///' not in b,q.name
print('Rust registry: 6 products / 6 derivations / 12 unique format IDs / 6 projections; exact patch and receipt digests pass.')
