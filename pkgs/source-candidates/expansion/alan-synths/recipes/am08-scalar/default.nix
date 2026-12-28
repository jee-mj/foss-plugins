{ pkgs, source, juceSource }:
let
  lib=pkgs.lib;
  juce = juceSource;
  runtimeLibs = with pkgs; [alsa-lib expat fontconfig freetype libGL libX11 libXcursor libXext libXinerama libXrandr libXrender libXScrnSaver];
in pkgs.gccStdenv.mkDerivation {
  pname = "foss-am08-scalar-vst3-private-qa";
  version = "0.5.10";
  src = source;
  nativeBuildInputs = with pkgs; [ cmake ninja pkg-config patchelf python3 ];
  buildInputs = runtimeLibs;
  # Local source only, no dependency fetch or Standalone/CLAP/LV2 co-targets.
  configurePhase = ''
    runHook preConfigure
    test -d "${juce}"
    test -s dsp/ScalarFactoryData.inc
    test "$(find patches -type f -name 'JP08_PATCH*.PRM' | wc -l)" = 64
    test "$(find patches -type f -name 'JP08_PATPRE*.PRM' | wc -l)" = 8
    test "$(find patches -type f -name 'BQ_PTN*' | wc -l)" = 0
    cp dsp/ScalarFactoryData.inc "$TMPDIR/expected-factory.inc"
    python3 -ISB tools/make_scalar_factory.py
    cmp "$TMPDIR/expected-factory.inc" dsp/ScalarFactoryData.inc
    cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
      -DOPENAM08_JUCE_DIR="${juce}" -DFETCHCONTENT_SOURCE_DIR_JUCE="${juce}" \
      -DFETCHCONTENT_FULLY_DISCONNECTED=ON -DFETCHCONTENT_UPDATES_DISCONNECTED=ON \
      -DOPENAM_BUILD_CLAP=OFF -DOPENAM_ENABLE_JACK=OFF \
      -DOPENAM08_SNAPSHOT=OFF -DOPENAM_ASIO_SDK_DIR= -DASIO_SDK_DIR= \
      -DCMAKE_AR=${pkgs.gccStdenv.cc.cc}/bin/gcc-ar -DCMAKE_RANLIB=${pkgs.gccStdenv.cc.cc}/bin/gcc-ranlib
    runHook postConfigure
  '';
  buildPhase = ''
    runHook preBuild
    cmake --build build --target OpenAm08_VST3 --parallel "$NIX_BUILD_CORES"
    runHook postBuild
  '';
  installPhase = ''
    runHook preInstall
    bundle="build/OpenAm08_artefacts/Release/VST3/FOSS AM08 Scalar.vst3"
    test -f "$bundle/Contents/x86_64-linux/FOSS AM08 Scalar.so"
    test -f "$bundle/Contents/Resources/moduleinfo.json"
    mkdir -p "$out/lib/vst3" "$out/share/licenses/foss-am08-scalar" "$out/share/foss-am08-scalar-source"
    cp -r "$bundle" "$out/lib/vst3/"
    cp LICENSE fonts/OFL-*.txt "$out/share/licenses/foss-am08-scalar/"
    cp ${juce}/LICENSE.md "$out/share/licenses/foss-am08-scalar/JUCE-LICENSE.md"
    cp -r patches dsp tools src fonts cmake CMakeLists.txt VERSION LICENSE README.md DERIVATIVE-NOTICE.md "$out/share/foss-am08-scalar-source/"
    runHook postInstall
  '';
  meta = { description = "Private distinct AM08 scalar-only derivative, 64 timbres and eight part memories; original timed factory patterns excluded; full third-party notice outstanding"; license = [lib.licenses.mpl20 lib.licenses.agpl3Only]; platforms = ["x86_64-linux"]; };
}
