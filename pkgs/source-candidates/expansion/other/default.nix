# Private source-candidate interface only: no public freePackages export.
# The caller supplies previously reviewed source trees (including pre-applied
# patches). Do not substitute stock archives for these reduced projections.
{ pkgs, projections ? {}, allowPrivateHeld ? false }:
let
  registry = builtins.fromJSON (builtins.readFile ./registry.json);
  project = key:
    let expected = registry.projections.${key};
        input = projections.${key} or (throw "Missing reviewed source projection: ${key}");
    in builtins.path {
      path = input;
      name = expected.storeName;
      sha256 = expected.narHash;
    };
in (import ../unfree-selection.nix { inherit pkgs; }) (pkgs.lib.optionalAttrs allowPrivateHeld {
  pitchlab = import ./pitchlab.nix { inherit pkgs; source = project "pitchlab"; };
  acoustic-loom = import ./acoustic-loom.nix { inherit pkgs; source = project "acoustic-loom"; };

})
