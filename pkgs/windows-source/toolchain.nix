# No SDK adapter. Check the selected compiler before touching source inputs.
{ pkgs, selector, recipe }:
assert import ./gate.nix selector recipe;
let
  cross = pkgs.pkgsCross.mingwW64;
  inherit (cross) stdenv;
  # A missing reviewed object is a HOLD, not a fetcher or a build-time prompt.
  local = { name, sha256, hashMode ? "flat" }:
    let
      message = "Windows HOLD: missing reviewed ${name}";
      required = pkgs.requireFile { inherit name sha256 hashMode message; };
      # Compute the expected path without realising the requireFile derivation.
      path = builtins.unsafeDiscardStringContext required.outPath;
      expected = builtins.convertHash { hash = sha256; hashAlgo = "sha256"; toHashFormat = "base16"; };
    in assert builtins.elem hashMode [ "flat" "recursive" ];
       if !builtins.pathExists path then throw message
       else if hashMode == "flat" && (builtins.readFileType path != "regular" || builtins.hashFile "sha256" path != expected)
       then throw "Windows HOLD: unexpected bytes for ${name}"
       else if hashMode == "recursive" && builtins.readFileType path != "directory"
       then throw "Windows HOLD: expected a source tree for ${name}"
       else builtins.storePath path;
  limitJobs = ''
    case "$NIX_BUILD_CORES" in
      [1-8]) ;;
      *) echo 'Expected 1-8 Windows build cores' >&2; exit 1 ;;
    esac
    export CMAKE_BUILD_PARALLEL_LEVEL="$NIX_BUILD_CORES" CARGO_BUILD_JOBS="$NIX_BUILD_CORES"
    export RAYON_NUM_THREADS=1
  '';
in
assert stdenv.buildPlatform.system == "x86_64-linux";
assert stdenv.hostPlatform.config == "x86_64-w64-mingw32" && stdenv.cc.isGNU;
{
  inherit cross local limitJobs;
  compileOnly = {
    preferLocalBuild = true;
    allowSubstitutes = false;
    doCheck = false;
    doInstallCheck = false;
    dontStrip = true;
    preBuild = limitJobs;
  };
}
