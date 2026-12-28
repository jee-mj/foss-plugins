# Evaluate just the local REEV-R override. No derivation, fetch or JUCE copy.
{ locked }:
let
  lib = import (locked + "/lib");
  source = locked + "/pkgs/by-name/re/reevr/package.nix";
  recipe = import source;
  unused = abort "unexpected build input";
  upstream = recipe (lib.mapAttrs (_: _: unused) (builtins.functionArgs recipe) // {
    inherit lib;
    fetchFromGitHub = x: x;
    stdenv.mkDerivation = f: f { version = "1.4.0"; };
  });
  juceSource = "/fixture/juce8";
  r = (import ../../../pkgs/juce-overrides.nix {
    inherit lib juceSource;
    juce = unused;
    vaporizer2 = unused;
    reevr.overrideAttrs = first: {
      overrideAttrs = second:
        let local = upstream // first upstream; in local // second local;
    };
  }).reevr;
  parts = lib.splitString "cp -r ${juceSource} libs/JUCE\n" r.postPatch;
in
assert builtins.hashFile "sha256" source == "e9b83b64a7f45567a97a79f23959301f11add4de1294d6dcb4493c30b6ebd717";
assert r.pname == "reevr" && r.version == "1.4.0" && r.src.tag == "v1.4.0";
assert r.src.hash == "sha256-uOaImmc8MXhH6P3IN53LGntsWAbsVnqkz8TUk67aYcU=";
assert r.passthru == { inherit juceSource; };
assert r.meta.license == [ lib.licenses.gpl3Plus lib.licenses.agpl3Only ];
assert r.postInstall == (import ../../../lib/native-notices.nix { inherit lib juceSource; }).reevr;
assert builtins.length parts == 2;
# Only the hotfix suffix, remapping its store path to the fixture's local patch.
{
  inherit (r) version;
  script = builtins.replaceStrings [ "${../../../pkgs/reevr/factory-program.patch}" ]
    [ "factory-program.patch" ] (builtins.elemAt parts 1);
}
