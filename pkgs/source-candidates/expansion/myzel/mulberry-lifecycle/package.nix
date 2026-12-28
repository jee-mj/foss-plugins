{ pkgs, sourceProjection }:
let original = import ../more.nix { inherit pkgs sourceProjection; id = "mulberry"; };
in original.overrideAttrs (old: {
  patches = (old.patches or []) ++ [ ./mulberry-lifecycle.patch ];
})
