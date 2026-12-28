# Restricted offline evaluation only. No derivations, fetches, outputs or IFD.
{ locked }:
let
  lib = import (locked + "/lib");
  artifacts = import ../../lib/plugin-artifacts.nix { inherit lib; };
  identity = x: x;
  apply = recipe: args: recipe (
    lib.mapAttrs (_: _: abort "forced a build input") (builtins.functionArgs recipe)
    // { inherit lib; pluginArtifacts = artifacts; } // args
  );
  am = apply (import ../../pkgs/amsynth) {
    fetchurl = identity;
    stdenv.mkDerivation = identity;
    juceSource = "/fixture/j7";
  };
  sd = apply (import ../../pkgs/space-dust-synthesizer) {
    fetchFromGitHub = identity;
    gccStdenv = { mkDerivation = identity; cc.cc = "/fixture/gcc"; };
    juceSource = "/fixture/j8";
    juceRuntime.runtimeRpath = "/fixture/rpath";
  };
  includes = body: builtins.all (s: lib.hasInfix s body);
  patches = drv: names: drv.patchFlags == [ "-p1" "--fuzz=0" "--forward" ]
    && map builtins.baseNameOf drv.patches == names;
in
assert am.pname == "amsynth" && am.version == "2.0.1";
assert am.src.hash == "sha256-qaQYg7mRVOGAh260qaP/jh/DTM1bWZnOGCCPVRysSiY=";
assert patches am [ "user-bank-init.patch" "factory-bank-id.patch" ];
assert builtins.elem "--prefix=/usr" am.configureFlags && builtins.elem "--with-lv2" am.configureFlags;
assert includes am.postPatch [ "Makefile.am Makefile.in" "$(pkgdatadir)" "$out/share/amsynth" "-x11.patch" ];
assert includes am.installPhase [ "make install DESTDIR=" "stage/usr/share/amsynth" "-check-runtime.sh"
  "-runtime.tsv" "install -Dm444" "$out/share/amsynth/" "lib/lv2/amsynth.lv2" "bin/amsynth" "runHook postInstall" ];
assert includes am.postInstall [ "COPYING" "external/MTS-ESP/LICENSE" "/fixture/j7/LICENSE.md" ];
assert sd.pname == "space-dust-synthesizer" && sd.version == "1.0.18";
assert sd.src.rev == "708714eb48762bd45dfbc7c8729536b8b162d365";
assert sd.src.hash == "sha256-5wPXgGtLzZEdeg1PhUIchvxuv9MVVWoooQiIHGf+lpE=";
assert patches sd [ "preset-state.patch" "factory-discovery.patch" ];
assert includes sd.configurePhase [ "-mpe.py patches/apply-juce-mpe-patch.py JUCE" ];
assert includes sd.configurePhase [ "-DSPACEDUST_FACTORY_PRESETS:PATH=\"$out/share/space-dust-synthesizer/Presets\"" ];
assert includes sd.buildPhase [ "--target SpaceDust_VST3 SpaceDust_Standalone" ];
assert includes sd.installPhase [ "--add-rpath \"/fixture/rpath\"" "VST3/Space Dust.vst3" "Standalone/Space Dust"
  "python3 -IB" "-factory.py" "-factory-presets.tsv \"$src\" \"$out\"" "runHook postInstall" ];
assert includes sd.postInstall [ "installer/THIRD-PARTY-NOTICES.txt" "/fixture/j8/LICENSE.md" ];
assert am.passthru == { juceSource = "/fixture/j7"; } && sd.passthru == { juceSource = "/fixture/j8"; };
true
