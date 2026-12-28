#!/usr/bin/env bash
# Evaluate only. No builds, substitutions, model imports or network.
set -euo pipefail
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
pure=$(env -u NIXPKGS_ALLOW_UNFREE nix eval --offline --no-write-lock-file --json "path:$root#packages.x86_64-linux" --apply builtins.attrNames)
gated=$(NIXPKGS_ALLOW_UNFREE=1 nix eval --offline --impure --no-write-lock-file --json "path:$root#packages.x86_64-linux" --apply builtins.attrNames)
held=$(nix eval --offline --no-write-lock-file --json "path:$root#heldPackageNames.x86_64-linux")
python3 - "$pure" "$gated" "$held" <<'PY2'
import json,sys
a,b,c=map(lambda x:set(json.loads(x)),sys.argv[1:])
assert b-a=={"neuralnote"}
assert a.issubset(b) and not c&b
assert "cavey" not in b and "gunk" in c
print("Default, conditional local-input, and withheld selector isolation verified.")
PY2
