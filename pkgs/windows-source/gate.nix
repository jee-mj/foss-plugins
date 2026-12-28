# Compile-only local source recipes; no source/asset distribution authorization.
selector: recipe:
let routes = { oiko = ./oiko/windows.nix; tract = ./tract/windows.nix; "0xfx" = ./0xfx/windows.nix; };
in
if !(routes ? ${selector}) || routes.${selector} != recipe ||
   builtins.getEnv "FOSS_PLUGINS_WINDOWS_SOURCE" != selector then
  throw "Windows source: explicit exact selection required"
else import ../rights-review/check.nix {
  name = "windows-source:${selector}";
  inherit recipe;
  selection = { inherit selector; platform = "x86_64-w64-mingw32"; };
  trees = { source = ./.; };
}
