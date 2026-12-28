#!/usr/bin/env python3
"""Plain metadata, fixed source pins and private gate checks (no build)."""
from pathlib import Path
import hashlib,json,re,subprocess,unittest
HERE=Path(__file__).resolve().parent
R=json.loads((HERE/"registry.json").read_text())
class Tests(unittest.TestCase):
 def test_product_and_projection_counts(self):
  self.assertEqual(len(R["products"]),11)
  self.assertEqual(len(R["projections"]),10)
  self.assertEqual(len({p["componentId"] for p in R["products"]}),11)
  self.assertEqual(len({p["id"] for p in R["products"]}),11)
  self.assertEqual(sum(p["package"]=="calcite" for p in R["products"]),2)
  self.assertTrue(all(p["projection"] in R["projections"] and p["format"]=="vst3" and p["status"]=="source-candidate-public-held" for p in R["products"]))
 def test_registry_plain_and_relative(self):
  raw=(HERE/"registry.json").read_text()
  self.assertNotIn("/nix/store/",raw)
  self.assertNotIn("/home/",raw)
  self.assertNotIn("/tmp/",raw)
  for key,p in R["projections"].items():
   self.assertTrue(key.startswith("myzel-"))
   self.assertRegex(p["sourceNar"],r"^sha256-[A-Za-z0-9+/]{43}=$")
   self.assertEqual(p["sourceName"],key+"-source-projection")
   for x in p["buildPatches"]+p["prepatchedEvidence"]+p["localProvenanceReceipts"]:
    f=(HERE/x["path"]).resolve()
    self.assertTrue(f.is_relative_to(HERE))
    self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(),x["sha256"])
 def test_actual_patch_membership(self):
  self.assertEqual({k for k,p in R["projections"].items() if p["buildPatches"]},{"myzel-umber","myzel-mulberry"})
 def test_recipe_source_scope(self):
  for path in HERE.rglob("*.nix"):
   s=path.read_text()
   self.assertNotIn("/nix/store/",s)
   self.assertNotIn("/home/",s)
   self.assertNotRegex(s,r"(fetchGit|fetchTree|fetchFromGitHub|fetchurl|fetchTarball)\s*[{(]")
 def test_gate_is_lazy(self):
  expr=f'import {HERE}/default.nix {{ pkgs = abort "must not force pkgs"; projections = abort "must not force inputs"; }}'
  got=subprocess.check_output(["nix","eval","--impure","--offline","--json","--expr",expr],text=True)
  self.assertEqual(json.loads(got),{})
if __name__=="__main__":unittest.main()
