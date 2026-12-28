# Optional source-candidate recipes

This directory supplies opt-in, local-input source tooling for 35 products,
42 format identities and 34 package attributes. Calcite Tap and Switch
share one package. KONSEQUENT73 is catalogue-only. This directory is not
exported by the public flake and does not provide default packages.
The default import is empty and does not evaluate missing source inputs.

```nix
import ./default.nix {
  pkgs = pinnedStablePkgs;
  projections = verifiedLocalProjections;
  enablePrivateQA = true;
  allowRightsHeld = false;
}
```

Use the exact stable Nixpkgs source pinned in the registry. The Alan effects
framework is the selected JUCE 8.0.18 security revision; the Alan synthesizer
source interface requires JUCE 8.0.9 as pinned. Do not substitute unrelated
frameworks. Every source tree is an explicitly supplied local input and must
match the source NAR. No acquisition fallback is implemented.

The explicit source-only interface offers 33 package attributes by default
when enabled. AM08 Scalar requires the additional allowRightsHeld flag;
its exact required MIT notice is unresolved. There is no permission to
redistribute held content, and none of these recipes is publicly admitted.
Complete corresponding source, applicable rights, notices and clean-machine
build verification remain required. Registry format IDs, source pins and
patch digests are technical metadata, not a binary release manifest.

Run `python3 -B test-index.py` for current registry and selection checks.
Use each lane's source verifier with a caller-owned external mapping. Keep
mappings and generated source trees outside the repository.
