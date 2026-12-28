# This is a separate source-only interface, never a default flake export.
{ pkgs, enable ? false, selector ? null, authorizeLocalInputs ? false }:
if !enable then {}
else if !authorizeLocalInputs || !(pkgs.config.allowUnfree or false) then
  throw "Windows source: explicit local-input authorization and allowUnfree required"
else let routes = { oiko = ./oiko/windows.nix; tract = ./tract/windows.nix; "0xfx" = ./0xfx/windows.nix; };
in if selector == null || !(routes ? ${selector}) then
  throw "Windows source: choose an exact supported source selector"
else { ${selector} = import routes.${selector} { inherit pkgs selector; }; }
