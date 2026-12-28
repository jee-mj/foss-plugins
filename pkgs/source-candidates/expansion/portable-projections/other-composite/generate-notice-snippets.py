#!/usr/bin/env python3
"""Generate the 32 reviewed Acoustic Loom notice snippets from exact local sources.
Requires explicit caller-supplied JSON sourcePath -> local immutable input file.
Never fetches content or accepts arbitrary notice extraction requests.
"""
import argparse, hashlib, json, pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent))
from materialize import open_nofollow,relative
import os
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument("inputs",type=pathlib.Path)
ap.add_argument("output",type=pathlib.Path)
a=ap.parse_args()
rows=json.loads(pathlib.Path(__file__).with_name("notice-snippets.json").read_text())
if len(rows)!=32 or any(not relative(r["path"]).startswith("source-notices/supplement/") for r in rows):
    raise SystemExit("Wrong source-notice scope")
mapping=json.loads(a.inputs.read_text())
if set(mapping)!={r["sourcePath"] for r in rows}:
    raise SystemExit("Notice input IDs must match exactly")
# Read only exact already-reviewed local inputs, no general-purpose extraction.
data={}
for r in rows:
    key=r["sourcePath"]
    if key not in data:
        fd=open_nofollow(pathlib.Path(mapping[key]))
        with os.fdopen(fd,"rb") as handle: raw=handle.read()
        if hashlib.sha256(raw).hexdigest()!=r["sourceSha256"]:
            raise SystemExit("Reviewed input hash mismatch")
        data[key]=raw
    if hashlib.sha256(data[key]).hexdigest()!=r["sourceSha256"]:
        raise SystemExit("Conflicting source hash")
# Validate all outputs before writing a fresh directory.
payloads={}
for r in rows:
    first,last=r["lineRange"]
    out=b"".join(data[r["sourcePath"]].splitlines(keepends=True)[first-1:last])
    if len(out)!=r["size"] or hashlib.sha256(out).hexdigest()!=r["sha256"]:
        raise SystemExit("Notice snippet mismatch")
    name=pathlib.Path(r["path"]).name
    if name in payloads:raise SystemExit("Duplicate output")
    payloads[name]=out
a.output.mkdir(exist_ok=False)
for name,out in sorted(payloads.items()):
    with (a.output/name).open("xb") as handle: handle.write(out)
print("Generated 32 exact reviewed notice snippets")
