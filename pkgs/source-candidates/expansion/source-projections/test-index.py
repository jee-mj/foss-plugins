#!/usr/bin/env python3
import json,pathlib,re,unittest
import replay
class Tests(unittest.TestCase):
 def test_current_source_crosswalk(self):
  p=replay.ROOT.parent
  r=lambda f:json.loads((p/f).read_text())
  expected={}
  for k,v in r('myzel/registry.json')['projections'].items():expected[k]=v['sourceNar']
  for lane in ('other','rust'):
   for k,v in r(lane+'/registry.json')['projections'].items():expected[k]=v['narHash']
  expected['am08-scalar']=r('alan-synths/registry.json')['products']['am08-scalar']['sourceNarHash']
  index=r('source-projections/index.json')
  self.assertEqual(len(expected),19)
  self.assertEqual(set(expected),set(index['projections']))
  for k,n in expected.items():
   spec,metadata=replay.load(k)
   self.assertEqual(spec['sourceNar'],n)
   self.assertTrue(replay.embedded_inputs(spec,metadata) or spec['files'])
   self.assertTrue(all('qualification-notices/' not in x['path'] for x in spec['files']))
 def test_metadata_paths(self):
  data=json.loads((replay.ROOT/'index.json').read_text())
  self.assertEqual(len(data['embeddedMetadata']),88)
  for x in data['embeddedMetadata'].values():self.assertTrue(x.startswith(('notices/','build-metadata/')))
 def test_invalid_id(self):
  with self.assertRaises(ValueError):replay.load('../bad')
if __name__=='__main__':unittest.main()
