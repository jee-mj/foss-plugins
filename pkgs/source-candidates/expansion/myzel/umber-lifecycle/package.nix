{ pkgs, sourceProjection }:
let original = import ../package.nix { inherit pkgs sourceProjection; id = "umber"; };
in original.overrideAttrs (old: {
  patches = (old.patches or []) ++ [ ./umber-lifecycle.patch ];
  # Retain original version, class identity, source pin and build options.
})
