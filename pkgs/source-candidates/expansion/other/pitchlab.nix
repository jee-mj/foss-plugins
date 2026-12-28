{ pkgs, source }:
let
  lib = pkgs.lib;
  deps = names: map (n: builtins.getAttr n pkgs) names;
  libraries = [ "libglvnd" "dbus" "xorgproto" "libx11" "libxcursor" "libxext" "libxrandr" "libxrender" "libxfixes" "libxcb" "libxau" "libxdmcp" "libxi" ];
  runtimePath = lib.makeLibraryPath (deps libraries);
in pkgs.stdenv.mkDerivation {
  pname = "pitchlab-stock-nn-qualification";
  version = "1.1.0";
  src = source;
  strictDeps = true;
  nativeBuildInputs = deps [ "cmake" "ninja" "pkg-config" "patchelf" ];
  buildInputs = deps libraries;
  enableParallelBuilding = true;
  dontUseCmakeConfigure = true;
  dontUseNinjaBuild = true;
  dontUseNinjaInstall = true;
  doCheck = false;
  configurePhase = ''
    runHook preConfigure
    export HOME="$TMPDIR/clean-home" XDG_CONFIG_HOME="$TMPDIR/config" XDG_DATA_HOME="$TMPDIR/data"
    export XDG_CACHE_HOME="$TMPDIR/cache" XDG_STATE_HOME="$TMPDIR/state" XDG_RUNTIME_DIR="$TMPDIR/run"
    mkdir -m 700 "$HOME" "$XDG_CONFIG_HOME" "$XDG_DATA_HOME" "$XDG_CACHE_HOME" "$XDG_STATE_HOME" "$XDG_RUNTIME_DIR"
    unset DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS GIT_DIR SSH_AUTH_SOCK
    export SOURCE_DATE_EPOCH=1798329600 TZ=UTC LC_ALL=C CMAKE_BUILD_PARALLEL_LEVEL="$NIX_BUILD_CORES"
    test -s src/dsp/pl_formant_weights.h
    test -s src/dsp/pl_beatbox_weights.h
    test -s hosts/dpf/ui_lab/sources.cmake
    test -s third_party/DPF/dgl/src/pugl-upstream/src/x11.c
    test -s third_party/imgui/backends/imgui_impl_opengl3.cpp
    test ! -d tools && test ! -d datasets && test ! -d models && test ! -d tests
    cmake -G Ninja -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$out" \
      -DCMAKE_FIND_USE_PACKAGE_REGISTRY=OFF -DCMAKE_FIND_USE_SYSTEM_PACKAGE_REGISTRY=OFF \
      -DFETCHCONTENT_FULLY_DISCONNECTED=ON -DCMAKE_DISABLE_FIND_PACKAGE_Git=ON \
      -DPL_WITH_DPF=ON '-DPL_DPF_FORMATS=clap;vst3' -DPL_DPF_UI=lab \
      -DDPF_LIBRARIES=OFF -DDPF_EXAMPLES=OFF -DPL_ENABLE_FORMANT_NN=ON \
      -DPL_BUILD_DATASET_GEN=OFF -DPL_BUILD_TESTS=OFF -DPL_ENABLE_COVERAGE=OFF
    runHook postConfigure
  '';
  buildPhase = ''
    runHook preBuild
    cmake --build build --parallel "$NIX_BUILD_CORES" --target PitchLab-clap PitchLab-vst3
    runHook postBuild
  '';
  installPhase = ''
    runHook preInstall
    test -s build/bin/PitchLab.clap
    test -s build/bin/PitchLab.vst3/Contents/x86_64-linux/PitchLab.so
    mkdir -p "$out/lib/clap" "$out/lib/vst3" "$out/share/licenses/pitchlab"
    cp -a build/bin/PitchLab.clap "$out/lib/clap/"
    cp -a build/bin/PitchLab.vst3 "$out/lib/vst3/"
    L="$out/share/licenses/pitchlab"
    cp -a LICENSE THIRD_PARTY.md "$L/"
    cp -a third_party/DPF/LICENSE "$L/DPF-LICENSE"
    cp -a third_party/DPF/LICENSING.md "$L/DPF-LICENSING.md"
    cp -a third_party/DPF/dgl/src/resources/LICENSE-DejaVuSans.ttf.txt "$L/"
    cp -a third_party/DPF/dgl/src/nanovg/LICENSE.txt "$L/NanoVG-LICENSE.txt"
    cp -a third_party/DPF/dgl/src/pugl-upstream/COPYING "$L/Pugl-COPYING"
    cp -a third_party/DPF/dgl/src/pugl-upstream/AUTHORS "$L/Pugl-AUTHORS"
    cp -a third_party/DPF/dgl/src/pugl-upstream/LICENSES "$L/Pugl-LICENSES"
    cp -a third_party/imgui/LICENSE.txt "$L/ImGui-LICENSE.txt"
    cp -a third_party/kissfft/COPYING.txt "$L/KissFFT-COPYING.txt"
    cp -a third_party/md_malloc/LICENSE "$L/md_malloc-LICENSE"
    cp -a source-notices/. "$L/"
    runHook postInstall
  '';
  postFixup = ''
    for elf in "$out/lib/clap/PitchLab.clap" "$out/lib/vst3/PitchLab.vst3/Contents/x86_64-linux/PitchLab.so"; do
      patchelf --add-rpath '${runtimePath}' "$elf"
      patchelf --print-rpath "$elf"
    done
  '';
  meta = { description = "PitchLab original v1.1.0 model-enabled local CLAP/VST3 qualification"; license = lib.licenses.agpl3Plus; platforms = [ "x86_64-linux" ]; };
}
