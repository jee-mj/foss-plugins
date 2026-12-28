# TRACT 0.2.0: NIH-plug teardown + visibility, editor visibility + heap-backed Multosis.
{ pkgs, selector }:
assert import ../gate.nix selector ./windows.nix;
let
  inherit (import ../rust.nix { inherit pkgs selector; }) base flags target;
in pkgs.stdenv.mkDerivation (base // {
  pname = "tract-windows-gnu-compile";
  buildPhase = ''
    runHook preBuild
    cargo build --frozen --release -p xtask
    RUSTFLAGS="${flags}" target/release/xtask bundle --redistributable --frozen --target ${target} --lib
    runHook postBuild
  '';
  installPhase = ''
    runHook preInstall
    docs="$out/share/doc/tract"
    mkdir -p "$docs/gated"
    cp -r target/bundled "$out/host-layout"
    cp -r LICENSE licenses "$docs/"
    cp -r gated/THIRD_PARTY_NOTICES.md gated/licenses "$docs/gated/"
    runHook postInstall
  '';
})
