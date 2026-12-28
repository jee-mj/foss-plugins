# Explicit private candidate interface. No fallback source retrieval, package
# set integration, default install, or public admission.
{ pkgs, projections, juceSource, allowPrivateHeld ? false }:
let
  registry = builtins.fromJSON (builtins.readFile ./registry.json);
  selected = builtins.removeAttrs registry.products
    (builtins.filter (id: (registry.products.${id}.retired or false) || (registry.products.${id}.privateHeld && !allowPrivateHeld))
      (builtins.attrNames registry.products));

  # Reconstitute the exact original Nix source names independently of the
  # caller's local filesystem layout. Fixed NAR hashes bind contents; the
  # external verifier also checks each supplied path, not just the store copy.
  pinnedJuce = builtins.path {
    path = juceSource;
    name = registry.framework.replayName;
    sha256 = registry.framework.narHash;
  };

  make = id: record:
    assert pkgs.stdenv.hostPlatform.system == registry.platform;
    let
      projection = projections.${record.projectionId}
        or (throw "Alan synth candidate ${id}: supply the verified source projection explicitly");
      pinnedSource = builtins.path {
        path = projection;
        name = record.sourceReplayName;
        sha256 = record.sourceNarHash;
      };
    in import (./recipes + "/${id}/default.nix") {
      inherit pkgs;
      source = pinnedSource;
      juceSource = pinnedJuce;
    };
in (import ../unfree-selection.nix { inherit pkgs; }) (builtins.mapAttrs make selected)
