{ pkgs, src, juce, exactProcessor }:
let
  lib=pkgs.lib; expected="57fa0135b2b426b2e8f8f7948f38dcbae1f5ee611ac7e714c35d3670b85036dc";
in pkgs.gccStdenv.mkDerivation {
  pname="openzeta-stock-local-source";version="1.0.1";inherit src;
  nativeBuildInputs=with pkgs;[cmake ninja pkg-config];
  buildInputs=with pkgs;[alsa-lib expat fontconfig freetype libGL libX11 libXcursor libXext libXinerama libXrandr libXrender libXScrnSaver];
  postPatch=''
    test ! -e src/plugin/PluginProcessor.cpp
    cp ${exactProcessor} src/plugin/PluginProcessor.cpp
    test "$(sha256sum src/plugin/PluginProcessor.cpp|cut -d' ' -f1)" = ${expected}
  '';
  configurePhase=''
    cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DOPENZETA_JUCE_DIR=${juce} \
      -DOPENZETA_BUILD_PLUGIN=ON -DOPENZETA_BUILD_TESTS=OFF -DOPENZETA_BUILD_SHOT=OFF \
      -DOPENAM_BUILD_CLAP=OFF -DOPENAM_ENABLE_JACK=OFF -DFETCHCONTENT_FULLY_DISCONNECTED=ON -DFETCHCONTENT_UPDATES_DISCONNECTED=ON
  '';
  buildPhase="cmake --build build --target openZeta_VST3 --parallel \"$NIX_BUILD_CORES\"";
  installPhase=''
    mkdir -p "$out/lib/vst3" "$out/share/licenses/openZeta"
    cp -r build/openZeta_artefacts/Release/VST3/openZeta.vst3 "$out/lib/vst3/"
    cp LICENSE fonts/OFL-*.txt "$out/share/licenses/openZeta/"
    cp ${juce}/LICENSE.md "$out/share/licenses/openZeta/JUCE-LICENSE.md"
  '';
  meta={license=[lib.licenses.mpl20 lib.licenses.agpl3Only];platforms=["x86_64-linux"];};
}
