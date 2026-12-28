#!/usr/bin/env python3
"""Read-only catalogue and private-gate checks; no build or acquisition."""
from pathlib import Path
import collections,json,re,subprocess,unittest
ROOT=Path(__file__).resolve().parent
def read(lane=""):
 return json.loads((ROOT/lane/"registry.json").read_text())
R=read()
class Tests(unittest.TestCase):
 def test_counts_and_unique_classes(self):
  entries=R["products"]; formats=[(fmt,f) for p in entries for fmt,f in p["formats"].items()]
  self.assertEqual(len(entries),35)
  self.assertEqual(len({p["id"] for p in entries}),35)
  self.assertEqual(collections.Counter(fmt for fmt,_ in formats),{"vst3":35,"clap":7})
  self.assertEqual(len({f["identity"] for _,f in formats}),42)
  self.assertEqual(len({(fmt,f["bundle"].casefold()) for fmt,f in formats}),42)
  self.assertEqual(len({f["packageAttr"] for _,f in formats}),34)
  for fmt,f in formats:
   self.assertTrue(f["bundle"].endswith("."+fmt) and "/" not in f["bundle"])
   if fmt=="vst3": self.assertRegex(f["identity"],r"^[0-9A-F]{32}$")
 def test_independent_lane_identity_package_crosswalk(self):
  expected={}
  def add(lane,pkg,fmt,cid):
   self.assertNotIn(cid,expected)
   expected[cid]=(lane,pkg,fmt)
  for p in read("alan-effects")["products"]:
   add("alan-effects",p["package"],p["format"],p["componentId"])
  for k,p in read("alan-synths")["products"].items():
   if p.get("retired",False): continue
   add("alan-synths",k,p["format"],p["componentId"])
  for p in read("myzel")["products"]:
   add("myzel",p["package"],p["format"],p["componentId"])
  for k,p in read("rust")["products"].items():
   if p.get("retired",False): continue
   for fmt,f in p["formats"].items(): add("rust",k,fmt,f["identity"])
  for k,p in read("other")["products"].items():
   if p.get("retired",False): continue
   for fmt,f in p["formats"].items(): add("other",k,fmt,f["identity"])
  actual={f["identity"]:(p["lane"],f["packageAttr"],fmt) for p in R["products"] for fmt,f in p["formats"].items()}
  self.assertEqual(actual,expected)
 def test_rights_hold_and_catalogue_only(self):
  self.assertFalse(any(p["publicAdmission"] for p in R["products"]))
  self.assertEqual([p["id"] for p in R["products"] if p["rightsHeld"]],["am08-scalar"])
  held=[k for k,p in read("alan-synths")["products"].items() if p["privateHeld"]]
  self.assertEqual(held,["am08-scalar"])
  self.assertEqual([p["id"] for p in R["catalogueOnly"]],["konsequent73"])
  self.assertFalse(R["catalogueOnly"][0]["formats"])
  self.assertFalse(R["catalogueOnly"][0]["publicAdmission"])
 def test_whole_product_unfree_selection(self):
  self.assertNotIn("retiredProducts",R)
  self.assertFalse(any(p.get("requiresUnfree",False) for p in R["products"]))
  all_names={f["packageAttr"] for p in R["products"] for f in p["formats"].values()}
  values=" ".join(f'"{k}" = abort "must not force package";' for k in sorted(all_names))
  for pkgs,expected in (("{}",all_names),("{ config.allowUnfree = false; }",all_names),("{ config.allowUnfree = true; }",all_names)):
   expr=f"builtins.attrNames ((import {ROOT}/unfree-selection.nix {{ pkgs = {pkgs}; }}) {{ {values} }})"
   output=subprocess.check_output(["nix","eval","--impure","--offline","--json","--expr",expr],text=True)
   self.assertEqual(set(json.loads(output)),expected)
 def test_plain_metadata(self):
  raw=(ROOT/"registry.json").read_text()
  for x in ("/nix/store/","/home/","/tmp/","drvPath","outPath"):self.assertNotIn(x,raw)
 def test_private_gate_closed_even_if_rights_flag(self):
  for args in ("{}",'{ allowRightsHeld = true; pkgs = abort "must not force pkgs"; projections = abort "must not force projections"; alanSynthJuceSource = abort "must not force synth framework"; alanEffectsJuceSource = abort "must not force effects framework"; }'):
   expr=f"import {ROOT} {args}"
   output=subprocess.check_output(["nix","eval","--impure","--offline","--json","--expr",expr],text=True)
   self.assertEqual(json.loads(output),{})
if __name__=="__main__":unittest.main()
