{ pkgs, source, juceSource }:
let
  lib=pkgs.lib;
  juce = juceSource;
  runtimeLibs = with pkgs; [alsa-lib expat fontconfig freetype libGL libX11 libXcursor libXext libXinerama libXrandr libXrender libXScrnSaver];
in pkgs.gccStdenv.mkDerivation {
  pname = "openam01-vst3-private-qa";
  version = "0.7.8";
  src = source;
  patches = [ ./linux-vst3-qualification.patch ];
  nativeBuildInputs = with pkgs; [ cmake ninja pkg-config patchelf python3 ];
  buildInputs = runtimeLibs;
  # Local source only, no dependency fetch or Standalone/CLAP/LV2 co-targets.
  configurePhase = ''
    runHook preConfigure
    test -d "${juce}"
    test -s dsp/FactoryPatches.inc
    test "$(find patches -type f -name '*.PRM' | wc -l)" = 64
    # Generator and exact immutable preferred sources accompany the compiled bank.
    cp dsp/FactoryPatches.inc "$TMPDIR/expected-factory.inc"
    python3 -ISB tools/make_factory.py
    cmp "$TMPDIR/expected-factory.inc" dsp/FactoryPatches.inc
    cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
      -DOPENAM01_JUCE_DIR="${juce}" -DFETCHCONTENT_SOURCE_DIR_JUCE="${juce}" \
      -DFETCHCONTENT_FULLY_DISCONNECTED=ON -DFETCHCONTENT_UPDATES_DISCONNECTED=ON \
      -DOPENAM01_FOSS_QA_VST3_ONLY=ON -DOPENAM_BUILD_CLAP=OFF -DOPENAM_ENABLE_JACK=OFF \
      -DOPENAM01_SNAPSHOT=OFF -DOPENAM_ASIO_SDK_DIR= -DASIO_SDK_DIR= \
      -DCMAKE_AR=${pkgs.gccStdenv.cc.cc}/bin/gcc-ar -DCMAKE_RANLIB=${pkgs.gccStdenv.cc.cc}/bin/gcc-ranlib
    runHook postConfigure
  '';
  buildPhase = ''
    runHook preBuild
    cmake --build build --target OpenAm01_VST3 --parallel "$NIX_BUILD_CORES"
    runHook postBuild
  '';
  installPhase = ''
    runHook preInstall
    bundle=build/OpenAm01_artefacts/Release/VST3/OpenAM-01.vst3
    test -f "$bundle/Contents/x86_64-linux/OpenAM-01.so"
    test -f "$bundle/Contents/Resources/moduleinfo.json"
    mkdir -p "$out/lib/vst3" "$out/share/licenses/openam01" "$out/share/openam01-source"
    cp -r "$bundle" "$out/lib/vst3/"
    cp LICENSE fonts/OFL-*.txt "$out/share/licenses/openam01/"
    cp ${juce}/LICENSE.md "$out/share/licenses/openam01/JUCE-LICENSE.md"
    cp -r patches dsp tools src fonts cmake CMakeLists.txt VERSION LICENSE README.md "$out/share/openam01-source/"
    runHook postInstall
  '';
  meta = { description = "Private Linux VST3 QA packaging of original OpenAM-01 with all 64 scalar factory timbres"; license = [lib.licenses.mpl20 lib.licenses.agpl3Only]; platforms = ["x86_64-linux"]; };
}
