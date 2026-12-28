#!/usr/bin/env python3
"""Offline metadata-only release catalogue invariants."""
import json
import pathlib
import re
from collections import Counter

d = json.loads(pathlib.Path(__file__).with_name("qualification-catalogue.json").read_text())
p = d["products"]
f = [f for row in p for f in row["formats"]]
assert len(p) == len({r["product"].casefold() for r in p}) == 43
assert len(f) == len({(r["format"], r["identity"]) for r in f}) == 52
assert len(f) == len({(r["format"], r["bundle"]) for r in f})
assert Counter(r["format"] for r in f) == {"vst3": 43, "clap": 9}
assert d["publicPackagesAdded"] == 0 and all(not r["publicAdmission"] for r in p)
stock = [r for r in p if r["lane"] == "stock-original"]
assert {r["product"] for r in stock} == {"OpenAM-K3", "OpenAM-CZ1", "OpenAM-R2", "OpenAM-NL3", "openVanguard", "openZeta", "asd.4op", "LovelySix"}
assert len(stock) == 8 and all(r["wholeProductUnfreeOptIn"] for r in stock)
assert sum(len(r["formats"]) for r in stock) == 10
assert all(r["factoryEvidence"] for r in stock)
for r in p:
    assert r["sourceLicense"] and r["releaseIssues"]
    assert all(re.fullmatch("[0-9a-f]{40}", rev) for rev in r["sourcePins"].values())
    for fmt in r["formats"]:
        if fmt["format"] == "vst3":
            assert re.fullmatch("[0-9A-F]{32}", fmt["identity"])
        else:
            assert "." in fmt["identity"]
assert not re.search(r"/home/|/nix/store/|/tmp/|uriel|kalki", json.dumps(d), re.I)
print("43 products, 52 identities, 8 originals/10 formats; metadata only: PASS")
