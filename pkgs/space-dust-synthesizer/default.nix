{
  cmake,
  fetchFromGitHub,
  gccStdenv,
  juceRuntime,
  juceSource,
  lib,
  ninja,
  patchelf,
  pkg-config,
  pluginArtifacts,
  python3,
}:

let
  factoryRoot = "share/space-dust-synthesizer/Presets";
  factoryManifest = ./factory-presets.tsv;
in
gccStdenv.mkDerivation {
  pname = "space-dust-synthesizer";
  version = "1.0.18";
  passthru = { inherit juceSource; };

  src = fetchFromGitHub {
    owner = "gadalleore";
    repo = "Space_Dust_Synthesizer";
    rev = "708714eb48762bd45dfbc7c8729536b8b162d365";
    hash = "sha256-5wPXgGtLzZEdeg1PhUIchvxuv9MVVWoooQiIHGf+lpE=";
  };

  patches = [
    ./preset-state.patch
    ./factory-discovery.patch
  ];
  patchFlags = [ "-p1" "--fuzz=0" "--forward" ];

  nativeBuildInputs = [
    cmake
    ninja
    pkg-config
    patchelf
    python3
  ];

  buildInputs = juceRuntime.runtimeLibs;

  # JUCE loads several runtime libraries with dlopen, so fixup must not shrink them.
  dontPatchELF = true;

  configurePhase = ''
    runHook preConfigure

    cp -R ${juceSource} JUCE
    chmod -R u+w JUCE
    python3 ${./mpe.py} patches/apply-juce-mpe-patch.py JUCE

    cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
      -DJUCE_DIR="$PWD/JUCE" \
      -DSPACEDUST_FACTORY_PRESETS:PATH="$out/${factoryRoot}" \
      -DCMAKE_AR=${gccStdenv.cc.cc}/bin/gcc-ar \
      -DCMAKE_RANLIB=${gccStdenv.cc.cc}/bin/gcc-ranlib \
      -DCMAKE_CXX_FLAGS="-DJUCE_WEB_BROWSER=0 -DJUCE_USE_CURL=0" \
      -DENABLE_VLD=OFF -DENABLE_ASAN=OFF -DENABLE_TSAN=OFF \
      -DENABLE_MEMORY_SAFETY_LOGGING=OFF -DENABLE_TRANSIENT_TEST=OFF

    runHook postConfigure
  '';

  buildPhase = ''
    runHook preBuild

    cmake --build build --target SpaceDust_VST3 SpaceDust_Standalone -j"$NIX_BUILD_CORES"

    runHook postBuild
  '';

  installPhase = ''
    runHook preInstall

    for binary in \
      "build/SpaceDust_artefacts/Release/VST3/Space Dust.vst3/Contents/x86_64-linux/Space Dust.so" \
      "build/SpaceDust_artefacts/Release/Standalone/Space Dust"; do
      patchelf --add-rpath "${juceRuntime.runtimeRpath}" "$binary"
    done

    ${pluginArtifacts.install {
      sourceRoot = "build";
      artifacts = [
        {
          format = "vst3";
          source = "SpaceDust_artefacts/Release/VST3/Space Dust.vst3";
          type = "directory";
          destination = "Space Dust.vst3";
        }
        {
          format = "standalone";
          source = "SpaceDust_artefacts/Release/Standalone/Space Dust";
          type = "executable";
          destination = "Space Dust";
        }
      ];
    }}

    python3 -IB ${./factory.py} ${factoryManifest} "$src" "$out"

    runHook postInstall
  '';

  postInstall = (import ../../lib/native-notices.nix { inherit lib juceSource; }).space-dust-synthesizer;

  meta = {
    description = "Polyphonic JUCE synthesizer plugin";
    homepage = "https://github.com/gadalleore/Space_Dust_Synthesizer";
    license = [ lib.licenses.gpl3Only lib.licenses.agpl3Only ];
    mainProgram = "Space Dust";
    platforms = lib.platforms.linux;
  };
}
