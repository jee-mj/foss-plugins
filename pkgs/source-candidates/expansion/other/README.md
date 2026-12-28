# C/C++ source candidates

PitchLab and Acoustic Loom are optional local-source recipe targets.
They are not default exports or admitted public packages. Supply exact
immutable source projections and matching pinned Nixpkgs.

```nix
import ./default.nix {
  inherit pkgs projections;
  allowPrivateHeld = true;
}
```

`verify-projections.py LOCAL_MAPPING.json --nixpkgs PINNED_NIXPKGS`
checks actual NARs and selected keys without network or build.
The positive source manifests are in ../source-projections. Source-only font and notice generators are in ../portable-projections/other-composite.

PitchLab retains the original model-enabled scope and numerical weights;
preferred tensor source and exporter/dependency source, training-data
rights and complete corresponding notices remain unresolved. Acoustic Loom
is an independent neutral derivative with a projected JUCE framework and
no updater; original source, applicable notices and rights remain required.
No firmware, recording, training dataset or original stock branding
payload is included.
