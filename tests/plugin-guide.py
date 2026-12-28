#!/usr/bin/env python3
"""Check musician guide coverage against the actual source interfaces."""
import json,pathlib,re
root=pathlib.Path(__file__).resolve().parents[1]
p=root/"docs/release/PLUGIN-GUIDE.md"
text=p.read_text()
def section(name):
    return text.split("## "+name,1)[1].split("\n## ",1)[0]
def rows(s):
    return [l for l in s.splitlines() if l.startswith("| ") and not l.startswith("| Name") and not l.startswith("| ---")]
def label(l):
    n=l.split(" | ")[0][2:]
    return n.split("](")[0].removeprefix("[") if n.startswith("[") else n
standard=rows(section("Standard native Linux packages"))
assert len(standard)==16
selected={re.search(r"\x60([a-z0-9-]+)\x60",l).group(1) for l in standard}
assert selected=={"amsynth","audio-restoration-vst","downspout","instawidth","modal-synth","peakeater","reevr","ripplerx","setekh","space-dust-synthesizer","squelchbox","sub-orbit","toneshifteq","ultramaster-kr106","vaporizer2","wolf-shaper"}
pkg=(root/"pkgs/default.nix").read_text()
for n in selected:assert re.search(r"\b"+re.escape(n)+r"\b",pkg)
ds=rows(section("Downspout — the 40 included products"))
bundles=re.search(r"\bbundles = \[(.*?)\];",(root/"pkgs/downspout/default.nix").read_text(),re.S).group(1)
expected={n.replace("_","-") for n in re.findall(r'"([a-z_]+)"',bundles)}
actual={re.search(r"/plugins/([a-z-]+)\)",l).group(1) for l in ds}
assert len(ds)==40 and actual==expected
exp=rows(section("Additional native products"))
e=json.loads((root/"docs/release/day-zero/qualification-catalogue.json").read_text())["products"]
def norm(n): return n.casefold().replace("-"," ").replace("  "," ")
assert len(exp)==43 and {norm(label(l)) for l in exp}=={norm(x["product"]) for x in e}
assert sum(len(l.split(" | ")[2].split(",")) for l in exp)==52
for x in e:
    l=next(l for l in exp if norm(label(l))==norm(x["product"]))
    assert {f.strip().casefold() for f in l.split(" | ")[2].split(",")}=={f["format"] for f in x["formats"]}
w=rows(section("Windows-format source compilation"))
t=json.loads((root/"pkgs/windows-source/tract/windows-products.json").read_text())
o=json.loads((root/"pkgs/windows-source/oiko/windows-products.json").read_text())
assert len(w)==20 and {label(l) for l in w}=={x["name"] for x in t.values()}|{x["name"] for x in o.values()}|{"0xFX"}
discovery=rows(section("Discovery catalogue"))
listed={re.search(r"Discovery: (AUDIO-\d{3})",l).group(1) for l in discovery}
covered={"AUDIO-"+n for n in ("013","020","040","047","050","064","065","066","067","068","079","083","097","101","102")}
expected={x["id"] for x in json.loads((root/"catalog/audio-104.json").read_text())["entries"]}
assert len(discovery)==89 and listed.isdisjoint(covered) and listed|covered==expected
all_rows=rows(text)
names=[label(l).casefold() for l in all_rows]
assert len(names)==len(set(names)),[n for n in names if names.count(n)>1]
for url in re.findall(r"\]\(([^)]+)\)",text):
    if url.startswith("https://"):continue
    assert (p.parent/url.split("#",1)[0]).exists(),url
assert not re.search(r"/home/|/nix/store/|/tmp/|private audition",text,re.I)
print("Musician guide: 16 standard selectors, 40 Downspout, 43 expansion / 52 formats, 20 Windows products; all 104 discovery records accounted for.")
