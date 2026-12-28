{ pkgs, source }:
let
  lib = pkgs.lib;
  deps = names: map (n: builtins.getAttr n pkgs) names;
  libraries = [ "alsa-lib" "libjack2" "freetype" "fontconfig" "xorgproto" "libx11" "libxcomposite" "libxcursor" "libxext" "libxi" "libxinerama" "libxrandr" "libxrender" "libxfixes" "libxcb" "libxdamage" "libxau" ];
  runtimePath = lib.makeLibraryPath (deps [ "libx11" "libxext" "libxcursor" "libxinerama" "libxrender" "libxrandr" "libxi" "libjack2" "alsa-lib" ]);
  qualificationDefines = "-DJUCE_WEB_BROWSER=0 -DJUCE_USE_CURL=0 -DJUCE_UNIT_TESTS=0 -DJUCE_USE_CDREADER=0 -DJUCE_USE_WEBP=0 -DJUCE_USE_FLAC=0 -DJUCE_USE_OGGVORBIS=0 -DJUCE_USE_OPUS=0 -DJUCE_USE_MP3AUDIOFORMAT=0";
in pkgs.stdenv.mkDerivation {
  pname = "acoustic-loom-qualification";
  version = "0.2.8";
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
    unset DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS GIT_DIR SSH_AUTH_SOCK CPM_SOURCE_CACHE
    export SOURCE_DATE_EPOCH=1798243200 TZ=UTC LC_ALL=C CMAKE_BUILD_PARALLEL_LEVEL="$NIX_BUILD_CORES"
    test -s ag/CMakeLists.txt
    test -s st-shell/modules/st_shell/ui/FrostPane.h
    test -s juce/CMakeLists.txt
    for f in state/UpdateCheck.h state/UpdateCheck.cpp ui/UpdateNotice.h ui/UpdateNotice.cpp; do
      test ! -e "st-shell/modules/st_shell/$f"
    done
    cmake -G Ninja -S ag -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$out" \
      -DCMAKE_FIND_USE_PACKAGE_REGISTRY=OFF -DCMAKE_FIND_USE_SYSTEM_PACKAGE_REGISTRY=OFF -DCMAKE_EXPORT_NO_PACKAGE_REGISTRY=ON \
      -DFETCHCONTENT_FULLY_DISCONNECTED=ON -DCMAKE_SKIP_INSTALL_RULES=ON \
      -DCMAKE_C_FLAGS='${qualificationDefines}' -DCMAKE_CXX_FLAGS='${qualificationDefines}' \
      -DST_SHELL_DIR="$PWD/st-shell" -DST_JUCE_DIR="$PWD/juce" -DST_JUCE_VERSION=9.0.5 \
      -DST_BUILD_STANDALONE=OFF -DST_COPY_AFTER_BUILD=OFF -DSTAG_BUILD_TESTS=OFF -DST_SHELL_BUILD_TESTS=OFF \
      -DJUCE_BUILD_EXAMPLES=OFF -DJUCE_BUILD_EXTRAS=OFF -DJUCE_COPY_PLUGIN_AFTER_BUILD=OFF
    runHook postConfigure
  '';
  buildPhase = ''
    runHook preBuild
    cmake --build build --parallel "$NIX_BUILD_CORES" --target STAG_VST3
    runHook postBuild
  '';
  installPhase = ''
    runHook preInstall
    a="build/STAG_artefacts/Release/VST3/Acoustic Loom.vst3"
    test -s "$a/Contents/x86_64-linux/Acoustic Loom.so"
    test -s "$a/Contents/Resources/moduleinfo.json"
    mkdir -p "$out/lib/vst3" "$out/share/licenses/acoustic-loom"
    cp -a "$a" "$out/lib/vst3/"
    cp -a ag/LICENSE "$out/share/licenses/acoustic-loom/AG-LICENSE"
    cp -a st-shell/LICENSE "$out/share/licenses/acoustic-loom/ST-SHELL-LICENSE"
    cp -a st-shell/resources/fonts/Inter-LICENSE.txt "$out/share/licenses/acoustic-loom/"
    cp -a juce/LICENSE.md juce/JUCE.spdx.json source-notices/. "$out/share/licenses/acoustic-loom/"
    runHook postInstall
  '';
  postFixup = ''
    elf="$out/lib/vst3/Acoustic Loom.vst3/Contents/x86_64-linux/Acoustic Loom.so"
    patchelf --add-rpath '${runtimePath}' "$elf"
    patchelf --print-rpath "$elf"
  '';
  meta = {
    description = "Acoustic Loom 0.2.8 derivative qualification; ST AG attribution, independent identity, offline and non-LTO";
    license = lib.licenses.agpl3Only;
    platforms = [ "x86_64-linux" ];
  };
}
