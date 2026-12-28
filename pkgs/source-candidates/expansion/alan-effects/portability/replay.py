#!/usr/bin/env python3
"""Alan-effects portable, offline local-only replay. Artwork is never materialized."""
import argparse, csv, json, pathlib, subprocess
import materialize as m
HERE=pathlib.Path(__file__).resolve().parent
REG=json.loads((HERE.parent/'registry.json').read_text())['projections']
ROWS=list(csv.DictReader((HERE.parent/'provenance/source-leaf-receipts.tsv').open(),delimiter='\t'))

def source_spec(key):
    spec=json.loads((HERE/'source'/f'{key}.json').read_text())
    assert spec['projectionId']==key+'-partial-no-art'
    assert spec['fullProjectionId']==key and spec['fullSourceNar']==REG[key]['sourceNar']
    assert spec['sourceNar']!=spec['fullSourceNar']
    rows={r['path']:r for r in ROWS if 'alan-effects-'+r['product']==key}
    assert len(rows)==len(spec['files'])+len(spec['heldArtwork'])
    seen=set()
    for row in [*spec['files'],*spec['heldArtwork']]:
        r=rows[row['path']]
        assert row['path'] not in seen
        seen.add(row['path'])
        assert row['kind']==r['kind'] and row['size']==int(r['size']) and row['sha256']==r['sha256']
        assert row['executable'] is False
        assert row['origin']=={'repository':'https://github.com/alanmarcero/'+r['product'],'revision':REG[key]['upstreamRevision'],'path':r['path'],'gitBlobSha1':r['gitBlobSha1']}
        if r['kind']=='art':
            assert row in spec['heldArtwork'] and row['disposition']=='rights-held-no-copy' and 'inputId' not in row
        else:
            assert r['kind'] in ('code','meta') and row in spec['files'] and row['disposition']=='approved-local'
    assert seen==set(rows)
    assert not spec['emptyDirs']
    m.validate_manifest(spec)
    return spec

def notice_spec(key):
    spec=json.loads((HERE/'notices'/f'{key}.json').read_text())
    assert spec['projectionId']==key and spec['sourceNar']==REG[key]['sourceNar']
    assert {(r['path'],r['sha256']) for r in spec['files']}=={(r['path'],r['sha256']) for r in REG[key]['qualificationNoticeReceipts']}
    assert all(r['executable'] is False for r in spec['files'])
    m.validate_manifest(spec)
    return spec

def framework(root):
    spec=json.loads((HERE/'framework.json').read_text())
    key=spec['projectionId']; lock=json.loads((HERE.parents[4]/'flake.lock').read_text())['nodes']['juce8']['locked']
    assert lock==spec['locked'] and spec['sourceNar']==REG[key]['sourceNar']
    assert spec['licenseNotices']==REG[key]['qualificationNoticeReceipts']
    files,dirs=m.actual_tree(root)
    assert len(files)==4426 and sum(bool(p.lstat().st_mode&0o111) for p in files.values())==5
    for row in spec['licenseNotices']:
        p=files[row['path']]
        m.hash_file(dict(row,size=p.stat().st_size),p)
    nar=subprocess.check_output(['nix','hash','path','--sri',str(root)],text=True).strip()
    assert nar==spec['sourceNar']
    return nar

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest='mode',required=True)
    for name in ('source-partial','notice'):
        s=sub.add_parser(name);s.add_argument('key');s.add_argument('mapping',type=pathlib.Path);s.add_argument('output',type=pathlib.Path)
    s=sub.add_parser('framework-verify');s.add_argument('root',type=pathlib.Path)
    a=ap.parse_args()
    if a.mode=='framework-verify':
        print('framework exact read-only NAR',framework(a.root.absolute()));return
    key=a.key
    if a.mode=='source-partial':
        assert key.startswith('alan-effects-open') and not key.endswith('-notices')
        spec=source_spec(key)
    else:
        assert key.startswith('alan-effects-open') and key.endswith('-notices')
        spec=notice_spec(key)
    print(spec['projectionId'],m.generate(spec,json.loads(a.mapping.read_text()),a.output.absolute()))
if __name__=='__main__':
    # Assertions bind lane manifests to their reviewed receipts; never disable.
    if not __debug__: raise RuntimeError('assertion checks required')
    main()
