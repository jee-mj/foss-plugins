# Manual review only. Keep even direct calls with the old arguments behind
# the registry. Its decision lookup precedes any inspection of the lazy src.
{ src ? null, ... }:
assert import ../rights-review/check.nix {
  name = "mt-power-drum-kit-2.1.5.0";
  recipe = ./default.nix;
  selection = { version = "2.1.5.0"; system = "x86_64-linux"; format = "vst3"; };
  files = { inherit src; };
};
# A rights decision alone cannot establish archive identity or safe extraction.
throw "MT Power Drum Kit 2.1.5.0 HOLD: no authenticated vendor digest or version-specific archive validator"
