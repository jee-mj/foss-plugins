{ pkgs, sourceProjection }:
let
  id = "calcite";
  cfg = { version = "0.2.0"; stem = "Calcite"; sourceNar = "sha256-nnfk+995L6jxZgO4lv0LXfpzhTFo8FaKsKnh8yX5a9Y="; };
  lib = pkgs.lib;
  stem = cfg.stem;
  source = builtins.path { path = sourceProjection; name = "myzel-" + id + "-source-projection"; sha256 = cfg.sourceNar; };
  libs = [ "alsa-lib" "libjack2" "freetype" "fontconfig" "xorgproto" "libx11" "libxcomposite" "libxcursor" "libxext" "libxi" "libxinerama" "libxrandr" "libxrender" "libxfixes" "libxcb" "libxdamage" "libxau" ];
  fromNames = names: map (n: builtins.getAttr n pkgs) names;
  runtimePath = lib.makeLibraryPath (fromNames [ "libx11" "libxext" "libxcursor" "libxinerama" "libxrender" "libxrandr" "libxi" "libjack2" "alsa-lib" ]);
in pkgs.stdenv.mkDerivation {
  pname = "myzel-" + id + "-qualification";
  version = cfg.version;
  src = source;
  strictDeps = true;
  nativeBuildInputs = fromNames [ "cmake" "ninja" "pkg-config" "gnupatch" "patchelf" ];
  buildInputs = fromNames libs;
  enableParallelBuilding = true;
  dontUseCmakeConfigure = true;
  dontUseNinjaBuild = true;
  dontUseNinjaInstall = true;
  dontStrip = true;
  doCheck = false;
  configurePhase = ''
    runHook preConfigure
    export HOME="$TMPDIR/clean-home" XDG_CONFIG_HOME="$TMPDIR/config" XDG_DATA_HOME="$TMPDIR/data"
    export XDG_CACHE_HOME="$TMPDIR/cache" XDG_STATE_HOME="$TMPDIR/state" XDG_RUNTIME_DIR="$TMPDIR/run"
    mkdir -m 700 "$HOME" "$XDG_CONFIG_HOME" "$XDG_DATA_HOME" "$XDG_CACHE_HOME" "$XDG_STATE_HOME" "$XDG_RUNTIME_DIR"
    unset DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS GIT_DIR SSH_AUTH_SOCK CPM_SOURCE_CACHE
    export SOURCE_DATE_EPOCH=1797624334 TZ=UTC LC_ALL=C
    export CMAKE_BUILD_PARALLEL_LEVEL="$NIX_BUILD_CORES"
    cmake -G Ninja -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$out" \
      -DCMAKE_FIND_USE_PACKAGE_REGISTRY=OFF -DCMAKE_FIND_USE_SYSTEM_PACKAGE_REGISTRY=OFF \
      -DCMAKE_EXPORT_NO_PACKAGE_REGISTRY=ON -DFETCHCONTENT_FULLY_DISCONNECTED=ON \
      -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=OFF -DCMAKE_SKIP_INSTALL_RULES=ON \
      -DMYZEL_PLUGINS=${id} -DMYZEL_QUALIFICATION_PROFILE=stable2611-${id}-20261228 \
      -DMYZEL_MANUAL_REF=release-0.4.0 \
      -DMYZEL_BUILD_TESTS=OFF -DMYZEL_BUILD_TOOLS=OFF -DMYZEL_BUILD_DEMOS=OFF \
      -DMYZEL_COPY_PLUGINS=OFF -DMYZEL_LOG_TRACK_INFO=OFF -DMYZEL_STATIC_RUNTIME=OFF \
      -DMYZEL_CCACHE=OFF -DMYZEL_ENABLE_LTO=OFF -DCERULEAN_ONLY_HALL=OFF \
      -DJUCE_BUILD_EXAMPLES=OFF -DJUCE_BUILD_EXTRAS=OFF -DJUCE_COPY_PLUGIN_AFTER_BUILD=OFF \
      -DCLAP_JUCE_EXTENSIONS_BUILD_EXAMPLES=OFF -DCLAP_BUILD_TESTS=OFF \
      -DCLAP_HELPERS_BUILD_TESTS=OFF -DCLAP_HELPERS_DOWNLOAD_DEPENDENCIES=OFF \
      -DCHOWDSP_WDF_BUILD_TESTS=OFF -DCHOWDSP_WDF_BUILD_BENCHMARKS=OFF -DCHOWDSP_WDF_TEST_WITH_XSIMD_VERSION=
    runHook postConfigure
  '';
  buildPhase = ''
    runHook preBuild
    cmake --build build --parallel "$NIX_BUILD_CORES" --target CalciteTap_VST3 CalciteSwitch_VST3
    runHook postBuild
  '';
  installPhase = ''
    runHook preInstall
    legal="$out/share/licenses/myzel-calcite"
    docs="$out/share/doc/myzel-calcite"
    mkdir -p "$out/lib/vst3" "$legal" "$docs"
    for product in CalciteTap CalciteSwitch; do
      a="build/plugins/calcite/${"$"}{product}_artefacts/Release/VST3/${"$"}{product}.vst3"
      test -s "$a/Contents/x86_64-linux/${"$"}{product}.so"
      cp -a "$a" "$out/lib/vst3/"
    done
    cp -a LICENSE NOTICE deps/juce/JUCE.spdx.json source-notices/. "$legal/"
    cp -a plugins/${id}/docs/MANUAL.md plugins/${id}/src/ui/ManualMap.tsv "$docs/"
    runHook postInstall
  '';
  postFixup = ''
    for product in CalciteTap CalciteSwitch; do
      elf="$out/lib/vst3/$product.vst3/Contents/x86_64-linux/$product.so"
      patchelf --add-rpath '${runtimePath}' "$elf"
      patchelf --print-rpath "$elf"
    done
  '';
  meta = { description = "Myzel ${stem} VST3 qualification (system cursor derivative)"; license = lib.licenses.agpl3Only; platforms = [ "x86_64-linux" ]; };
}
