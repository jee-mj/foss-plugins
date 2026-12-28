#!/usr/bin/env python3
"""Public source-only artifact screen; not a build or legal-clearance verdict."""
import hashlib,json,pathlib,re,stat,unittest
ROOT=pathlib.Path(__file__).resolve().parent
REPO=ROOT
while not (REPO/'flake.nix').is_file() and REPO!=REPO.parent:REPO=REPO.parent
class PublicScreen(unittest.TestCase):
 def test_source_files_only(self):
  extensions={'.md','.txt','.tsv','.json','.py','.nix','.patch','.toml','.lock'}
  for p in ROOT.rglob('*'):
   if p.is_dir():continue
   self.assertFalse(p.is_symlink(),p)
   self.assertTrue(p.is_file(),p)
   self.assertTrue(p.suffix in extensions or p.name=='.gitattributes',p)
   data=p.read_bytes()
   self.assertNotIn(b'\x00',data,p)
   # Strict UTF-8 text and no compiled or media payload.
   data.decode('utf-8')
   self.assertFalse(data.startswith((b'\x7fELF',b'MZ',b'RIFF',b'MThd',b'PK\x03\x04',b'\x89PNG')),p)
   if p.suffix not in ('.py','.nix'):
    self.assertIsNone(re.search(rb'/home/[A-Za-z0-9_.-]+/|/nix/store/[a-z0-9]{32}-|file:///home/|/run/user/[0-9]+/|[A-Z0-9]+-LAB|agent[-]work/|PRIVATE[-]QUALIFICATION|qualification[-]notices/',data,re.I),p)
 def test_no_checkpoint_or_payload_directories(self):
  self.assertFalse((REPO/'docs/release/checkpoints').exists())
  self.assertFalse(any(p.name=='postimages' and p.is_dir() for p in ROOT.rglob('*')))
  self.assertFalse(any(p.name=='__pycache__' for p in ROOT.rglob('*')))
 def test_source_candidates_are_not_public_binaries(self):
  registry=json.loads((ROOT/'registry.json').read_text())
  self.assertNotIn('retiredProducts',registry)
  self.assertTrue(all(not p['publicAdmission'] for p in registry['products']))
  self.assertEqual(len(registry['products']),35)
  for p in ROOT.rglob('registry.json'):
   data=p.read_text()
   for forbidden in ('"qualifiedModuleSha256"','"historicalModuleSha256"','"qualifiedBinarySha256"','"headlessReceiptSha256"','"qualificationReceipt"','"moduleSha256"'):
    self.assertNotIn(forbidden,data,p)
 def test_actual_manifest_and_metadata_receipts(self):
  q=ROOT/'source-projections';index=json.loads((q/'index.json').read_text());inputs=json.loads((q/'inputs.json').read_text())
  self.assertEqual(len(index['projections']),19)
  self.assertEqual(len(index['embeddedMetadata']),88)
  for identity,record in index['projections'].items():
   f=q/'manifests'/(identity+'.json');data=f.read_bytes()
   self.assertEqual(hashlib.sha256(data).hexdigest(),record['manifestSha256'])
   d=json.loads(data);self.assertEqual(d['sourceNar'],record['sourceNar'])
   self.assertEqual(len(d['files']),record['fileCount'])
   self.assertEqual(record['publicBuildVerification'],'pending')
  for key,path in index['embeddedMetadata'].items():
   p=q/path;data=p.read_bytes();row=inputs[key]
   self.assertEqual(hashlib.sha256(data).hexdigest(),row['sha256'])
   self.assertEqual(len(data),row['size'])
   self.assertFalse(bool(p.stat().st_mode&0o111))
   self.assertTrue(path.startswith(('notices/','build-metadata/')))
if __name__=='__main__':unittest.main()
