# Original stock Linux package recipes

Eight products, nine package attributes and ten native format identities are
supported by these explicit local-source recipes. The source-only recipes
retain the original DSP, hosted editor, processor identity and exact factory
content; they do not acquire factory material or firmware. The two LovelySix
formats are provided together; both asd.4op formats are selected together.

The default import returns an empty set without touching nixpkgs or source
paths. A selection requires all three explicit gates: caller nixpkgs
`config.allowUnfree = true`, `allowUnfreeStock = true`, and
`authorizeLocalInputs = true`. The latter is the caller's confirmation of
lawful local source and asset use, not a grant of redistribution rights.
Six JUCE recipes also require `allowHistoricalFramework = true` to select
the exact historical framework. Do not treat this as security-supported
release approval; a separately qualified migration and retest are required.

Example (variables are caller-owned local input paths):

```nix
import ./pkgs/stock-expansion {
  inherit pkgs projections;
  products = [ "asd" "lovelysix" ];
  allowUnfreeStock = true;
  authorizeLocalInputs = true;
}
```

The caller must supply the recorded NixOS stable nixpkgs revision
`6aa7b2cef3e53e8098d6f01a7dc8f54b350f4957` for the recorded Linux build
scope. Projection keys, immutable NAR hashes, source revisions and
product-specific release gates are in registry.json. The mapping is a JSON
object of keys to local absolute paths, external to Git. Do not publish the
mapping or any restricted factory material. All required inputs must be
present before a selected product returns attributes. Every input forced by
a derivation is imported with its exact NAR hash. No default/fallback
archive, network fetch, factory-content replacement or merge is performed.
Nix store contents may be visible to other local users; verify permissions
and licensing before transferring authorized material into the store.

For CMake products, stock-leaves.json preserves the pinned original leaf
paths and Git/SHA256 identities, including the exact separate processor for
openZeta. LovelySix's factory manifest binds all 96 local files to exact
publisher Git blob and SHA256 values, checked again before build. For the
Rust products, source, vendored dependencies and applicable notice
projections are separate positive NAR inputs. No input payload is part of
this repository. These are complete local-input build recipes, not an
automatic, clean-machine acquisition solution. A reproducible public
source distribution, component/font/SDK notices, rights to original
branding and factory content, and live host QA remain separate admission
criteria. Nix evaluation is not compilation or public release qualification.

Use `python3 pkgs/stock-expansion/test-index.py` to run offline metadata and
gate tests. With an explicitly authorized local input map, use
`python3 pkgs/stock-expansion/verify-inputs.py /path/to/mapping.json` to
check all supplied NAR hashes before evaluation; no file is downloaded.
