#!/usr/bin/env python3
import copy,hashlib,json,pathlib,shutil,subprocess,tempfile,unittest
import materialize as m
class Tests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory(prefix='projection-unit-',dir=pathlib.Path(__file__).resolve().parent)
  self.root=pathlib.Path(self.temp.name)
  self.inp=self.root/'test.txt';self.inp.write_text('Synthetic ordinary fixture only.\n');self.inp.chmod(0o644)
  self.reference=self.root/'reference';(self.reference/'nested').mkdir(parents=True);(self.reference/'empty').mkdir()
  shutil.copyfile(self.inp,self.reference/'nested'/'notice.txt')
  nar=subprocess.check_output(['nix','hash','path','--sri',str(self.reference)],text=True).strip()
  self.manifest={'schema':'approved-local-projection/1','projectionId':'example','sourceNar':nar,'emptyDirs':['empty'],'files':[{'path':'nested/notice.txt','inputId':'notice','size':self.inp.stat().st_size,'sha256':hashlib.sha256(self.inp.read_bytes()).hexdigest(),'executable':False,'disposition':'approved-local','origin':'Original synthetic diagnostic fixture'}]}
  self.mapping={'notice':str(self.inp)}
  self.out=self.root/'result'
 def tearDown(self):self.temp.cleanup()
 def generate(self,s=None,p=None,out=None):return m.generate(self.manifest if s is None else s,self.mapping if p is None else p,self.out if out is None else out)
 def fail_manifest(self,fn):
  spec=copy.deepcopy(self.manifest);fn(spec)
  with self.assertRaises(ValueError):self.generate(s=spec)
  self.assertFalse(self.out.exists())
 def test_exact_and_modes(self):
  self.assertEqual(self.generate(),self.manifest['sourceNar'])
  self.assertEqual((self.out/'nested/notice.txt').stat().st_mode&0o777,0o644)
  self.assertEqual((self.out/'empty').stat().st_mode&0o777,0o755)
 def test_traversal(self):
  for path in ('../bad','/bad','nested/../bad','nested//literal','nested/./a','nested\\bad'):
   self.fail_manifest(lambda s:s['files'][0].__setitem__('path',path))
 def test_duplicate_destination(self):
  self.fail_manifest(lambda s:s['files'].append(copy.deepcopy(s['files'][0])))
 def test_file_directory_conflict(self):
  self.fail_manifest(lambda s:s.__setitem__('emptyDirs',['nested']))
 def test_unapproved(self):
  self.fail_manifest(lambda s:s['files'][0].__setitem__('disposition','held'))
 def test_wrong_size(self):
  self.fail_manifest(lambda s:s['files'][0].__setitem__('size',0))
 def test_wrong_digest(self):
  self.fail_manifest(lambda s:s['files'][0].__setitem__('sha256','0'*64))
 def test_wrong_nar(self):
  self.fail_manifest(lambda s:s.__setitem__('sourceNar','sha256-'+'A'*43+'='))
 def test_symlink_input(self):
  link=self.root/'link';link.symlink_to(self.inp)
  with self.assertRaises(OSError):self.generate(p={'notice':str(link)})
  self.assertFalse(self.out.exists())
 def test_symlink_input_parent(self):
  link=self.root/'linked-parent';link.symlink_to(self.root,target_is_directory=True)
  with self.assertRaises(OSError):self.generate(p={'notice':str(link/'test.txt')})
  self.assertFalse(self.out.exists())
 def test_symlink_output_parent(self):
  link=self.root/'linked-output';link.symlink_to(self.root,target_is_directory=True)
  with self.assertRaises(OSError):self.generate(out=link/'should-not-exist')
  self.assertFalse((self.root/'should-not-exist').exists())
 def test_mapping_exact(self):
  for mapping in ({},{**self.mapping,'extra':str(self.inp)}):
   with self.assertRaises(ValueError):self.generate(p=mapping)
   self.assertFalse(self.out.exists())
 def test_input_mode(self):
  self.inp.chmod(0o755)
  with self.assertRaises(ValueError):self.generate()
  self.assertFalse(self.out.exists())
 def test_existing_output(self):
  self.out.mkdir();sentinel=self.out/'keep';sentinel.write_text('keep')
  with self.assertRaises(FileExistsError):self.generate()
  self.assertEqual(sentinel.read_text(),'keep')
 def test_verify_extra_link_file_mode(self):
  self.generate()
  f=self.out/'nested/notice.txt'
  f.chmod(0o755)
  with self.assertRaises(ValueError):m.verify(self.manifest,self.out)
  f.chmod(0o644)
  e=self.out/'extra';e.write_text('extra')
  with self.assertRaises(ValueError):m.verify(self.manifest,self.out)
  e.unlink();e.symlink_to(self.inp)
  with self.assertRaises(ValueError):m.verify(self.manifest,self.out)
 def test_unknown_empty_dir(self):
  self.generate();(self.out/'extra-dir').mkdir()
  with self.assertRaises(ValueError):m.verify(self.manifest,self.out)
class RegistryTests(unittest.TestCase):
 def test_notice_crosswalk_and_empty_overlays(self):
  here=pathlib.Path(__file__).resolve().parent
  registry=json.loads((here.parent/'alan-effects'/'registry.json').read_text())
  expected={r['noticeProjection'] for r in registry['products']}
  manifests={p.stem:json.loads(p.read_text()) for p in (here/'manifests').glob('*.json')}
  self.assertEqual(set(manifests),expected)
  self.assertEqual(len(manifests),13)
  empty=0
  for key,manifest in manifests.items():
   m.validate_manifest(manifest)
   self.assertEqual(key,manifest['projectionId'])
   self.assertEqual(manifest['sourceNar'],registry['projections'][key]['sourceNar'])
   if not manifest['files']:
    empty+=1
    with tempfile.TemporaryDirectory(prefix='empty-projection-',dir=here) as scratch:
     self.assertEqual(m.generate(manifest,{},pathlib.Path(scratch)/'projection'),manifest['sourceNar'])
  self.assertEqual(empty,7)

if __name__=='__main__':unittest.main()
