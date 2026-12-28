# Private source-candidate lane only. Caller explicitly supplies complete
# reviewed immutable projections; no fetch, no stock fallback, no public exports.
{ pkgs, projections, allowPrivateHeld ? false, ... }:
let
  registry = builtins.fromJSON (builtins.readFile ./registry.json);
  lib = pkgs.lib;
  seal = id:
    let
      expected = registry.projections.${id};
      supplied = projections.${id} or (throw "Missing Rust source-candidate projection: ${id}");
      # Fixed-hash path lookup can return a cached store object even if the
      # supplied path is wrong. Independently add the explicit caller input
      # by content, then require it to be precisely the fixed-NAR object.
      observed = builtins.path { path = supplied; name = expected.storeName; };
      sealed = builtins.path {
        path = supplied;
        name = expected.storeName;
        sha256 = expected.narHash;
      };
    in if observed == sealed then sealed
      else throw "Rust source-candidate projection hash mismatch: ${id}";
  eligible = p: !(p.retired or false) && (p.privateEligibility == "eligible-local-source"
    || (allowPrivateHeld && p.privateEligibility == "held-local-source"));
  make = key: row:
    let
      source = seal row.sourceProjection;
      noticeSupplement = seal row.noticeProjection;
      common = { inherit pkgs source noticeSupplement; };
    in if lib.hasPrefix "hojte-" row.sourceProjection then
      import ./hojte.nix (common // {
        product = row.cargoPackage;
        entry = { name = row.productId; bundle = row.name; };
        lampPatch = if key == "signal-kiln"
          then ./patches/0001-restore-original-lamp-view.patch else null;
      })
    else throw "Unexpected Rust source-candidate key: ${key}";
in
(import ../unfree-selection.nix { inherit pkgs; })
  (lib.mapAttrs make (lib.filterAttrs (_: eligible) registry.products))
