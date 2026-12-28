#!/usr/bin/env python3
"""Verify explicitly supplied local source projection paths, no network/builds."""
import argparse, hashlib, json, pathlib, subprocess
HERE=pathlib.Path(__file__).resolve().parent
def fail(msg): raise SystemExit(msg)
def main():
    p=argparse.ArgumentParser();p.add_argument("local_mapping",type=pathlib.Path)
    args=p.parse_args()
    reg=json.loads((HERE/"registry.json").read_text())["projections"]
    provided=json.loads(args.local_mapping.read_text())
    if set(provided)!=set(reg): fail("Projection keys differ from registry (missing or unexpected input).")
    for key,spec in sorted(reg.items()):
        path=pathlib.Path(provided[key]).resolve(strict=True)
        if not path.is_dir(): fail(f"{key}: expected directory")
        # Hash actual directory bytes/structure, not a claimed hash or existing store hit.
        got=subprocess.check_output(["nix","hash","path","--type","sha256","--sri",str(path)],text=True).strip()
        if got!=spec["sourceNar"]: fail(f"{key}: NAR mismatch")
        for n in spec["sourceNoticeReceipts"]:
            f=path/n["path"]
            if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest()!=n["sha256"]: fail(f"{key}: notice receipt mismatch")
        for patch in spec["buildPatches"] + spec["prepatchedEvidence"] + spec["localProvenanceReceipts"]:
            f=HERE/patch["path"]
            if hashlib.sha256(f.read_bytes()).hexdigest()!=patch["sha256"]: fail(f"{key}: patch receipt mismatch")
        print(f"{key}: exact NAR, notice receipts and any separate patches verified")
if __name__=="__main__":main()
