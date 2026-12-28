{ pkgs, selector }:
assert import ../gate.nix selector ./windows.nix;
let
  inherit (import ../toolchain.nix { inherit pkgs selector; recipe = ./windows.nix; }) cross local compileOnly;
  upstream = local { name = "source"; hashMode = "recursive"; sha256 = "sha256-h5f9uGwn87hMHM4buEM/haAKiC65L5A0p15nTi6hNsc="; };
  sdl = local { name = "source"; hashMode = "recursive"; sha256 = "sha256-aG8q/z7kGy2CUHe+sR20ze55zMVF5ZqIArgbZB1CJDo="; };
  patchNames = [
    "amp-gain-domain-and-master-state.patch" "win32-mouse-capture.patch"
    "cabinet-overlap-add-tail.patch" "cabinet-synthetic-transfer-gain.patch"
    "win32-factory-preset-discovery.patch" "cabinet-preset-type-state.patch"
    "stock-cabinet-ir-bank.patch" "plate-verb-feedback-stability.patch"
    "shimmer-verb-feedback-stability.patch" "pedal-drive-fuzz-five.patch"
    "pedal-dynamics-eq.patch" "memory-echo-modulated-delay.patch"
    "pitch-warp-dsp.patch" "pedal-controls-and-state.patch" "chaos-fuzz-decay.patch"
    "studio-rack-audio.patch" "pedal-capture-transitions.patch"
    "factory-preset-named-parameters.patch" "fullerton-tmb-precision.patch"
  ];
in cross.stdenv.mkDerivation (compileOnly // {
  pname = "0xfx-windows-gnu-compile";
  version = "1.3.0-source";
  src = upstream;
  nativeBuildInputs = with pkgs; [ cmake ninja python3 ];
  postPatch = ''
    rm -rf deps/SDL2-2.30.12 deps/SDL2-aarch64-linux
    cp -r ${sdl} deps/SDL2-source
    chmod -R u+w deps/SDL2-source
    python ${./adapt.py}
    apply_exact() {
      local log
      log=$(LC_ALL=C patch -p1 --batch --forward --fuzz=0 < "$1" 2>&1) || {
        printf '%s\n' "$log" >&2; exit 1;
      }
      case "$log" in *offset*|*'with fuzz'*) exit 1;; esac
    }
  '' + pkgs.lib.concatMapStrings (name: "apply_exact ${./. + "/${name}"}\n") patchNames;
  cmakeFlags = [
    "-DCMAKE_BUILD_TYPE=Release" "-DCMAKE_SYSTEM_PROCESSOR=x86_64"
    "-DFETCHCONTENT_FULLY_DISCONNECTED=ON" "-DSDL_SHARED=OFF"
    "-DSDL_STATIC=ON" "-DSDL_TEST=OFF" "-DSDL_TESTS=OFF" "-DSDL2_DISABLE_INSTALL=ON"
  ];
  buildPhase = ''
    runHook preBuild
    cmake --build . --target 0xfx_clap 0xfx_vst3 --parallel "$NIX_BUILD_CORES"
    runHook postBuild
  '';
  installPhase = ''
    mkdir -p "$out/CLAP" "$out/VST3" "$out/share/doc/0xfx"
    cp 0xFX.clap "$out/CLAP/"
    cp -r 0xFX.vst3 "$out/VST3/"
    cp LICENSE "$out/share/doc/0xfx/LICENSE"
    cp ${sdl}/LICENSE.txt "$out/share/doc/0xfx/LICENSE-SDL2"
  '';
})
