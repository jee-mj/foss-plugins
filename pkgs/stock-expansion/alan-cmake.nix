{ pkgs, source, juce, product }:
let
  lib=pkgs.lib;
  p=if product=="K3" then "K3" else if product=="CZ1" then "CZ1" else if product=="R2" then "R2" else if product=="Vanguard" then "Vanguard" else if product=="NL3-v038" then "NL3-v038" else throw "unknown stock product";
  base=if p=="Vanguard" then "openVanguard" else if p=="NL3-v038" then "OpenAM-NL3" else "OpenAM-${p}"; target=if p=="Vanguard" then "openVanguard" else if p=="R2" then "OpenAMR2" else if p=="NL3-v038" then "OpenAMNL3" else "OpenAM_${p}"; productLower=lib.toLower p;
in pkgs.gccStdenv.mkDerivation {
  pname=(if p=="Vanguard" then "openvanguard" else "openam-${productLower}")+"-stock-local-source"; version=if p=="R2" then "0.3.7" else if p=="NL3-v038" then "0.3.8" else "1.0.1"; src=source;
  nativeBuildInputs=with pkgs; [ cmake ninja pkg-config ];
  buildInputs=with pkgs; [ alsa-lib expat fontconfig freetype libGL libX11 libXcursor libXext libXinerama libXrandr libXrender libXScrnSaver ];
  configurePhase=''
    runHook preConfigure
    cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
      -${if p=="R2" then "DOPENAMR2_JUCE_DIR" else if p=="Vanguard" then "DOPENVANGUARD_JUCE_DIR" else if p=="NL3-v038" then "DOPENAMNL3_JUCE_DIR" else "DOPENAM_${p}_JUCE_DIR"}="${juce}" -DFETCHCONTENT_FULLY_DISCONNECTED=ON -DFETCHCONTENT_UPDATES_DISCONNECTED=ON \
      ${if p=="R2" then "-DOPENAMR2_LOCAL_TEST=ON -DOPENAMR2_SNAPSHOT=OFF" else if p=="Vanguard" then "-DOPENVANGUARD_BUILD_PLUGIN=ON -DOPENVANGUARD_BUILD_TESTS=OFF -DOPENVANGUARD_BUILD_SHOT=OFF" else if p=="NL3-v038" then "-DOPENAMNL3_SNAPSHOT=OFF" else "-D${p}_FORMATS=VST3 -DOPENAM_${p}_BUILD_PLUGIN=ON -DOPENAM_${p}_BUILD_TESTS=OFF -DOPENAM_${p}_BUILD_SHOT=OFF"} \
      -DOPENAM_BUILD_CLAP=OFF -DOPENAM_ENABLE_JACK=OFF -DBUILD_TESTING=OFF -DOPENAM_ASIO_SDK_DIR= -DASIO_SDK_DIR= \
      -DCMAKE_AR=${pkgs.gccStdenv.cc.cc}/bin/gcc-ar -DCMAKE_RANLIB=${pkgs.gccStdenv.cc.cc}/bin/gcc-ranlib
    runHook postConfigure
  '';
  buildPhase=''
    runHook preBuild
    cmake --build build --target ${target}_VST3 --parallel "$NIX_BUILD_CORES"
    runHook postBuild
  '';
  installPhase=''
    runHook preInstall
    bundle="build/${target}_artefacts/Release/VST3/${base}.vst3"
    test -f "$bundle/Contents/x86_64-linux/${base}.so"
    mkdir -p "$out/lib/vst3" "$out/share/licenses/${base}" "$out/share/${base}-source"
    cp -r "$bundle" "$out/lib/vst3/"
    cp LICENSE fonts/OFL-*.txt "$out/share/licenses/${base}/"
    cp ${juce}/LICENSE.md "$out/share/licenses/${base}/JUCE-LICENSE.md"
    cp -r src presets fonts assets cmake CMakeLists.txt LICENSE README.md VERSION ${lib.optionalString (p=="R2") "dsp docs"} ${lib.optionalString (p=="NL3-v038") "dsp"} "$out/share/${base}-source/"
    runHook postInstall
  '';
  meta={ description="Exact upstream ${base} stock VST3, explicit whole-product opt-in, no firmware included; local opt-in"; license=[lib.licenses.mpl20 lib.licenses.agpl3Only]; platforms=["x86_64-linux"]; };
}
