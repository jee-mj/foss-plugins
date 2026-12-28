{ pkgs, source, juceSource }:
let
  lib=pkgs.lib;
  juce = juceSource;
  runtimeLibs = with pkgs; [alsa-lib expat fontconfig freetype libGL libX11 libXcursor libXext libXinerama libXrandr libXrender libXScrnSaver];
in pkgs.gccStdenv.mkDerivation {
  pname = "openamsp-vst3-private-qa";
  version = "0.3.10";
  src = source;
  patches = [ ./linux-vst3-qualification.patch ];
  nativeBuildInputs = with pkgs; [ cmake ninja pkg-config patchelf python3 ];
  buildInputs = runtimeLibs;
  # Local source only, no dependency fetch or Standalone/CLAP/LV2 co-targets.
  configurePhase = ''
    runHook preConfigure
    test -d "${juce}"
    test -s presets/Alan-M_Slim_Phatty_Rev1.syx
    test "$(wc -c < presets/Alan-M_Slim_Phatty_Rev1.syx)" = 17346
    cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
      -DOPENAMSP_JUCE_DIR="${juce}" -DFETCHCONTENT_SOURCE_DIR_JUCE="${juce}" \
      -DFETCHCONTENT_FULLY_DISCONNECTED=ON -DFETCHCONTENT_UPDATES_DISCONNECTED=ON \
      -DOPENAMSP_FOSS_QA_VST3_ONLY=ON -DOPENAM_BUILD_CLAP=OFF -DOPENAM_ENABLE_JACK=OFF \
      -DBUILD_TESTING=OFF -DOPENAMSP_COMPARE=OFF -DOPENAMSP_SNAPSHOT=OFF -DOPENAM_ASIO_SDK_DIR= -DASIO_SDK_DIR= \
      -DCMAKE_AR=${pkgs.gccStdenv.cc.cc}/bin/gcc-ar -DCMAKE_RANLIB=${pkgs.gccStdenv.cc.cc}/bin/gcc-ranlib
    runHook postConfigure
  '';
  buildPhase = ''
    runHook preBuild
    cmake --build build --target OpenAMSP_VST3 --parallel "$NIX_BUILD_CORES"
    runHook postBuild
  '';
  installPhase = ''
    runHook preInstall
    bundle=build/OpenAMSP_artefacts/Release/VST3/OpenAM-SP.vst3
    test -f "$bundle/Contents/x86_64-linux/OpenAM-SP.so"
    test -f "$bundle/Contents/Resources/moduleinfo.json"
    mkdir -p "$out/lib/vst3" "$out/share/licenses/openamsp" "$out/share/openamsp-source"
    cp -r "$bundle" "$out/lib/vst3/"
    cp LICENSE fonts/OFL-*.txt "$out/share/licenses/openamsp/"
    cp ${juce}/LICENSE.md "$out/share/licenses/openamsp/JUCE-LICENSE.md"
    cp -r presets docs dsp src fonts cmake CMakeLists.txt VERSION LICENSE README.md "$out/share/openamsp-source/"
    runHook postInstall
  '';
  meta = { description = "Private Linux VST3 QA packaging of original OpenAM-SP with 100 scalar factory presets and one calibration record"; license = [lib.licenses.mpl20 lib.licenses.agpl3Only]; platforms = ["x86_64-linux"]; };
}
