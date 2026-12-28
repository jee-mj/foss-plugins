#!/usr/bin/env python3
"""Verify caller-owned reviewed Nix source projections without fetching/building."""
import argparse
import json
import pathlib
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("mapping", type=pathlib.Path, help="Private JSON object: registry keys to immutable local Nix store paths")
parser.add_argument("--nixpkgs", type=pathlib.Path, required=True, help="Caller-pinned Nixpkgs source (same qualification pin)")
args = parser.parse_args()
registry = json.loads(pathlib.Path(__file__).with_name("registry.json").read_text())
mapping = json.loads(args.mapping.read_text())
expected = registry["projections"]
if set(mapping) != set(expected):
    raise SystemExit("Projection keys differ from registry")
for key, spec in expected.items():
    path = pathlib.Path(mapping[key])
    if path.parent != pathlib.Path("/nix/store") or not path.is_dir():
        raise SystemExit(f"{key}: expected existing immutable Nix store directory")
    if path.name.split("-", 1)[-1] != spec["storeName"]:
        raise SystemExit(f"{key}: unexpected projection name")
    # Hash actual local contents, not only the store registration metadata.
    actual = subprocess.check_output(["nix", "hash", "path", "--format", "sri", str(path)], text=True).strip()
    if actual != spec["narHash"]:
        raise SystemExit(f"{key}: NAR hash mismatch")
    print(f"{key}: verified {actual}")

# Evaluate the caller's verified mappings and current selected keys; no build.
def nix_string(value):
    text = str(value)
    if chr(36) + "{" in text or chr(92) in text or any(ord(c) < 32 or ord(c) > 126 for c in text):
        raise SystemExit("Unsupported path characters")
    return json.dumps(text)

lane = pathlib.Path(__file__).resolve().parent
mapping_path = args.mapping.resolve()
nixpkgs_path = args.nixpkgs.resolve()
if nixpkgs_path.parent != pathlib.Path("/nix/store") or not nixpkgs_path.is_dir():
    raise SystemExit("Expected caller-pinned immutable Nixpkgs store directory")
expr = f"""
let
  pkgs = import (builtins.toPath {nix_string(nixpkgs_path)}) {{
    system = "x86_64-linux"; config = {{}}; overlays = [];
  }};
  lane = import (builtins.toPath {nix_string(lane)});
  projections = builtins.mapAttrs (_: path: builtins.storePath path)
    (builtins.fromJSON (builtins.readFile (builtins.toPath {nix_string(mapping_path)})));
  selected = lane {{ inherit pkgs projections; allowPrivateHeld = true; }};
in {{
  disabled = builtins.attrNames (lane {{ inherit pkgs; }});
  selected = builtins.attrNames selected;
}}
"""
result = json.loads(subprocess.check_output(
    ["nix", "eval", "--offline", "--impure", "--json", "--expr", expr], text=True
))
if result["disabled"]:
    raise SystemExit("Default private candidate interface is not empty")
if set(result["selected"]) != set(registry["products"]):
    raise SystemExit("Selected source-candidate keys differ from registry")
print("Default source lane disabled; selected local source keys verified")
