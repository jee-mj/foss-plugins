# Whole-product selection policy, not a source licence reclassification.
# This never clears the independent private QA, source/asset rights or
# public-admission gates. Use the consumer's explicit Nixpkgs boolean.
{ pkgs }:
let
  registry = builtins.fromJSON (builtins.readFile ./registry.json);
  gated = builtins.filter (row: row.requiresUnfree or false) registry.products;
  gatedAttrs = builtins.concatMap
    (row: map (format: format.packageAttr) (builtins.attrValues row.formats))
    gated;
in candidates:
  if gatedAttrs == [] || (pkgs.config.allowUnfree or false)
    then candidates
    else builtins.removeAttrs candidates gatedAttrs
