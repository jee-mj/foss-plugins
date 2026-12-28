#!/usr/bin/env python3
"""Exact local source projection assembly; no retrieval or build."""
import argparse,hashlib,json,pathlib,re,sys
ROOT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'portable-projections'))
import materialize as m
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(identity):
 if not re.fullmatch(r'[a-z0-9-]+',identity):raise ValueError('invalid projection ID')
 idx=json.loads((ROOT/'index.json').read_text())
 p=ROOT/'manifests'/(identity+'.json')
 rec=idx['projections'][identity]
 if sha(p)!=rec['manifestSha256']:raise ValueError('manifest hash mismatch')
 raw=json.loads(p.read_text()); cat=json.loads((ROOT/'inputs.json').read_text())
 if raw['projectionId']!=identity or raw['sourceNar']!=rec['sourceNar']:raise ValueError('identity/NAR mismatch')
 files=[]
 for path,k in raw['files']:
  row=cat[k]
  if k!=row['sha256']+('-x' if row['executable'] else '-r'):raise ValueError('input ID mismatch')
  files.append({'path':path,'inputId':k,'sha256':row['sha256'],'size':row['size'],'executable':row['executable'],
                'disposition':'approved-local','origin':'; '.join(row['origin'])})
 spec={'schema':'approved-local-projection/1','projectionId':identity,'sourceNar':rec['sourceNar'],'emptyDirs':raw['emptyDirs'],'files':files}
 m.validate_manifest(spec)
 if len(files)!=rec['fileCount']:raise ValueError('file count mismatch')
 return spec,idx['embeddedMetadata']
def embedded_inputs(spec,catalog):
 result={}
 rows={r['inputId']:r for r in spec['files']}
 for key in rows.keys()&catalog.keys():
  path=m.relative(catalog[key])
  if not (path.startswith('notices/') or path.startswith('build-metadata/')):raise ValueError('invalid embedded metadata scope')
  f=ROOT/path
  if f.is_symlink() or not f.is_file():raise ValueError('missing included metadata')
  m.hash_file(rows[key],f.absolute())
  result[key]=str(f.absolute())
 return result
def replay(identity,mapping,out):
 spec,catalog=load(identity);provided=embedded_inputs(spec,catalog)
 expected={r['inputId'] for r in spec['files']}-provided.keys()
 if set(mapping)!=expected:raise ValueError('external keys must match exact positive leaf set')
 return m.generate(spec,provided|mapping,out)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('projection')
 ap.add_argument('output',type=pathlib.Path);ap.add_argument('--local-inputs',type=pathlib.Path)
 a=ap.parse_args()
 result=replay(a.projection,json.loads(a.local_inputs.read_text()),a.output.absolute()) if a.local_inputs else m.verify(load(a.projection)[0],a.output.absolute())
 print(a.projection,result)
if __name__=='__main__':main()
