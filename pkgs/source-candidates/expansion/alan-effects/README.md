# Alan percussion and effects source recipes

Thirteen distinct VST3 product identities, exact local source/notice inputs
and JUCE 8.0.18 security framework pin. The opt-in lane returns no attributes
unless allowPrivateHeld is explicitly enabled. No public package export or
source acquisition fallback is provided.

```nix
import ./default.nix {
  inherit pkgs projections;
  allowPrivateHeld = true;
}
```

Use the recorded stable Nixpkgs revision and exact source NARs from the
registry. Verify the local trees with `python3 verify-projections.py LOCAL_MAPPING.json`.
The verifier checks leaf hashes, patch preimages/order and notices. The
portability directory specifies explicit positive code and notice inputs.
The 43 artwork leaves are not materialized: full source acquisition and
artwork rights must be resolved separately. Partial source trees are not
build inputs. Corresponding source, applicable framework/linked notices
and clean-machine build verification remain required for distribution.
