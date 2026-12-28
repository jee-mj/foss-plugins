# Private, explicitly selected source-candidate lane.
# Caller supplies exact immutable projections and its pinned stable pkgs.
# No acquisition, public default package exposure, or automatic installation.
{ pkgs, projections, allowPrivateHeld ? false }:
let
  mk = recipe: id: import recipe { inherit pkgs id; sourceProjection = projections."myzel-${id}"; };
  one = recipe: id: import recipe { inherit pkgs; sourceProjection = projections."myzel-${id}"; };
in
if !allowPrivateHeld then {} else
assert pkgs.stdenv.hostPlatform.system == "x86_64-linux";
{
  galena = mk ./package.nix "galena";
  halite = mk ./package.nix "halite";
  umber = one ./umber-lifecycle/package.nix "umber";
  basalt = one ./basalt.nix "basalt";
  cerulean = mk ./more.nix "cerulean";
  mulberry = one ./mulberry-lifecycle/package.nix "mulberry";
  inkcap = mk ./dev.nix "inkcap";
  viridian = mk ./dev.nix "viridian";
  agate = one ./agate.nix "agate";
  # One derivation, two inseparable distinct plugin bundles.
  calcite = one ./calcite.nix "calcite";
}
