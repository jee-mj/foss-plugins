{
  alsa-lib,
  cmake,
  curl,
  expat,
  juceSource,
  fontconfig,
  freetype,
  lib,
  libGL,
  libX11,
  libXcursor,
  libXext,
  libXinerama,
  libXrandr,
  libXrender,
  libXScrnSaver,
  ninja,
  pkg-config,
  stdenv,
}:

stdenv.mkDerivation {
  pname = "projucer";
  version = "8.0.18-security";
  src = juceSource;
  passthru = { inherit juceSource; };

  nativeBuildInputs = [ cmake ninja pkg-config ];

  buildInputs = [
    alsa-lib
    curl
    expat
    fontconfig
    freetype
    libGL
    libX11
    libXcursor
    libXext
    libXinerama
    libXrandr
    libXrender
    libXScrnSaver
  ];

  configurePhase = ''
    runHook preConfigure
    cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DJUCE_BUILD_EXTRAS=ON
    runHook postConfigure
  '';

  buildPhase = ''
    runHook preBuild
    cmake --build build --target Projucer -j"$NIX_BUILD_CORES"
    runHook postBuild
  '';

  installPhase = ''
    runHook preInstall
    mkdir -p "$out/bin" "$out/share/juce"
    cp build/extras/Projucer/Projucer_artefacts/Release/Projucer "$out/bin/"
    cp -r modules "$out/share/juce/"
    runHook postInstall
  '';

  meta = {
    description = "Projucer project management tool from JUCE";
    homepage = "https://juce.com";
    license = lib.licenses.agpl3Only;
    platforms = lib.platforms.linux;
  };
}
