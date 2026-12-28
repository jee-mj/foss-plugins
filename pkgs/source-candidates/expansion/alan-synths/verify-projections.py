#!/usr/bin/env python3
"""Read-only offline proof of explicit source projections for this private lane."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess

HERE = Path(__file__).resolve().parent
REGISTRY = json.loads((HERE / "registry.json").read_text())
LEAVES = json.loads((HERE / "projection-leaves.json").read_text())

def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def nar_hash(path):
    require(path.is_dir(), f"Not a local directory: {path}")
    return subprocess.check_output(
        ["nix", "--offline", "hash", "path", "--type", "sha256", str(path)],
        text=True).strip()

def safe_rel(path):
    return not Path(path).is_absolute() and ".." not in Path(path).parts

def verify_metadata():
    products = REGISTRY["products"]
    require(set(products) == {"openam01", "openamsp", "am08-scalar"}, "Expected three retained synth identities")
    require(set(products) == set(LEAVES), "Missing projection leaf manifest")
    require(len({r["componentId"] for r in products.values()}) == len(products), "Duplicate component ID")
    require(len({r["controllerId"] for r in products.values()}) == len(products), "Duplicate controller ID")
    require({k for k, r in products.items() if r["privateHeld"]} == {"am08-scalar"}, "Private hold drift")
    for key, row in products.items():
        require(row["id"] == row["projectionId"] == key and not row["publicAdmission"], f"Admission or projection identity drift: {key}")
        require(row["format"] == "vst3", f"Unexpected format: {key}")
        require(len(LEAVES[key]) == row["sourceLeaves"], f"Leaf count mismatch: {key}")
        paths = [x["path"] for x in LEAVES[key]]
        require(len(set(paths)) == len(paths), f"Duplicate leaves: {key}")
        for relative in paths:
            require(safe_rel(relative), f"Invalid relative leaf: {relative}")
            require(not re.search(r"\.(wav|mp3|flac|ogg|mid|midi|rom|bin|aiff|aif)$", relative, re.I), f"Forbidden payload: {key}/{relative}")
            if relative.lower().endswith(".syx"):
                require(key == "openamsp" and relative == "presets/Alan-M_Slim_Phatty_Rev1.syx", f"Unexpected SysEx: {key}/{relative}")
            if relative.lower().endswith(".prm"):
                require(key in {"openam01", "am08-scalar"} and "BQ_PTN" not in relative, f"Unexpected timed PRM: {key}/{relative}")
        for patch in row["patches"] + row["prepatchedProvenance"]:
            p = HERE / patch["file"]
            require(safe_rel(patch["file"]) and p.is_file() and not p.is_symlink(), f"Missing patch: {patch['file']}")
            require(digest(p) == patch["sha256"], f"Patch digest mismatch: {patch['file']}")
    return len(products), sum(len(x) for x in LEAVES.values())

def verify_projection(key, root, check_patches=True):
    row = REGISTRY["products"][key]
    require(root.is_dir(), f"Missing local projection: {key}")
    require(nar_hash(root) == row["sourceNarHash"], f"Projection NAR mismatch: {key}")
    observed = {}
    for path in root.rglob("*"):
        require(not path.is_symlink(), f"Unexpected symlink: {key}/{path.relative_to(root)}")
        if path.is_file():
            observed[path.relative_to(root).as_posix()] = path
    expected = {x["path"]: x for x in LEAVES[key]}
    require(set(observed) == set(expected), f"Projection file set mismatch: {key}")
    for relative, p in observed.items():
        x = expected[relative]
        require(p.stat().st_size == x["bytes"] and
                bool(p.stat().st_mode & 0o111) == x["executable"] and
                digest(p) == x["sha256"], f"Projection leaf mismatch: {key}/{relative}")
    if check_patches:
        for patch in row["patches"] + row["prepatchedProvenance"]:
            argv = ["patch", "--dry-run", "--fuzz=0", "--batch", "-p1", "-i", str(HERE / patch["file"])]
            if patch["mode"].startswith("already-in-projection"):
                argv += ["--reverse"]
            res = subprocess.run(argv, cwd=root, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            require(res.returncode == 0, f"Patch pre/postimage disagreement: {key}/{patch['file']}: {res.stdout.strip()}")
    return len(observed)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--projection-map", type=Path, help="Caller-owned JSON object mapping projection IDs to absolute local directories; never committed.")
    p.add_argument("--juce-source", type=Path, help="Caller-owned exact local JUCE 8.0.9 tree.")
    p.add_argument("--toolchain-source", type=Path, help="Optional caller-owned pinned stable nixpkgs tree.")
    p.add_argument("--allow-private-held", action="store_true", help="Include AM08 only for private verification, never public admission.")
    args = p.parse_args()
    n, leaves = verify_metadata()
    print(f"metadata: {n} distinct products, {leaves} exact projected leaves, AM08 private hold enforced")
    if args.projection_map is None:
        return
    mapping = json.loads(args.projection_map.read_text())
    require(isinstance(mapping, dict) and set(mapping) <= set(REGISTRY["products"]), "Unknown projection keys")
    require(args.juce_source is not None, "Caller must supply pinned JUCE source")
    require(nar_hash(args.juce_source) == REGISTRY["framework"]["narHash"], "JUCE source NAR mismatch")
    if args.toolchain_source is not None:
        require(nar_hash(args.toolchain_source) == REGISTRY["toolchain"]["narHash"], "nixpkgs source NAR mismatch")
    for key, row in REGISTRY["products"].items():
        if row["privateHeld"] and not args.allow_private_held:
            continue
        require(key in mapping, f"Missing explicitly supplied projection: {key}")
        root = Path(mapping[key])
        require(root.is_absolute(), f"Caller mapping path must be absolute: {key}")
        n = verify_projection(key, root)
        print(f"{key}: {n} verified leaves; source NAR and patch pre/postimages checked")

if __name__ == "__main__":
    main()
