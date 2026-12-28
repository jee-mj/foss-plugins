# Myzel source recipes

Ten explicit source projections represent eleven VST3 identities, including
the paired Calcite Tap/Switch target. The optional lane requires exact local
source input NARs, pinned stable Nixpkgs and the reviewed JUCE 9.0.5
system-cursor variant. No public export or implicit network acquisition.

```nix
import ./default.nix {
  inherit pkgs projections;
  allowPrivateHeld = true;
}
```

The default import is empty. Verify actual source bytes and patch hashes
using `python3 verify-projections.py LOCAL_MAPPING.json`. Source directories
are explicit caller-owned inputs. Pre-applied source differences must
not be applied twice. Umber and Mulberry lifecycle patches are build-time
only, and Calcite endpoints are packaged together.

The ../source-projections directory specifies positive source inputs and
deterministic transformations; corresponding source/generator/calibration,
codec and linked notice obligations, font terms and product branding
remain required. No held embedded cursor image, audio, firmware or source
archive is supplied; the image-free system cursor variant is explicit.
