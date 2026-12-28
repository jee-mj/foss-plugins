# Compile-only GNU targets; never a runtime installer.
{ pkgs, selector }:
assert import ../gate.nix selector ./windows.nix;
let
  inherit (import ../rust.nix { inherit pkgs selector; }) base flags target;
  threads = pkgs.pkgsCross.mingwW64.windows.mcfgthreads;
in pkgs.gccStdenv.mkDerivation (base // {
  pname = "oiko-windows-gnu-compile-products-teardown";
  CARGO_TARGET_X86_64_PC_WINDOWS_GNU_RUSTFLAGS = flags;
  buildPhase = ''
    runHook preBuild
    cargo tree --frozen --target ${target} -e features -p inton -p spectral-plugin -p wow-plugin > windows-gnu-features.txt
    cargo build --target ${target} --frozen --release --lib -p inton -p spectral-plugin -p wow-plugin
    runHook postBuild
  '';
  installPhase = ''
    runHook preInstall
    while read -r module short; do
      name="Oiko $short"
      bytes="target/${target}/release/$module.dll"
      install -Dm755 "$bytes" "$out/VST3/$name.vst3/Contents/x86_64-win/$name.vst3"
      install -Dm755 "$bytes" "$out/CLAP/$name.clap"
    done <<'LIST'
    inton Inton
    spectral_plugin Weft
    wow_plugin Wow
    LIST
    docs="$out/share/doc/oiko"
    mkdir -p "$docs"
    cp -r LICENSE-APACHE LICENSE-MIT licenses windows-gnu-features.txt "$docs/"
    cp --parents plugins/{inton,weft,wow}/THIRD_PARTY.md plugins/weft/LICENSES/MTS-ESP.txt \
      plugins/inton/vendor/mts-esp/LICENSE crates/oiko-ui/assets/Ubuntu-Font-Licence-1.0.txt \
      vendor/*/LICENSE* "$docs/"
    cp ${threads.src}/LICENSE.TXT "$docs/LICENSE-MCF-Gthread"
    cp -r ${threads.src}/licenses "$docs/GNU-runtime-licenses"
    runHook postInstall
  '';
})
