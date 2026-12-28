{
  alsa-lib,
  curl,
  dssi,
  fetchurl,
  freetype,
  gettext,
  intltool,
  jack2,
  juceSource,
  ladspa-header,
  lib,
  liblo,
  libpng,
  libX11,
  libXcursor,
  libXext,
  libXinerama,
  libXrandr,
  pandoc,
  pkg-config,
  pluginArtifacts,
  stdenv,
  zlib,
}:

stdenv.mkDerivation {
  pname = "amsynth";
  version = "2.0.1";
  passthru = { inherit juceSource; };

  src = fetchurl {
    url = "https://github.com/amsynth/amsynth/releases/download/release-2.0.1/amsynth-2.0.1.tar.gz";
    hash = "sha256-qaQYg7mRVOGAh260qaP/jh/DTM1bWZnOGCCPVRysSiY=";
  };

  patches = [
    ./user-bank-init.patch
    ./factory-bank-id.patch
  ];
  patchFlags = [ "-p1" "--fuzz=0" "--forward" ];

  # Port only amsynth/JUCE 8c920997's six X11 changes relative to 7.0.2.
  # Keep the security branch's other native changes and the release's MTS-ESP.
  postPatch = ''
    # Bind only libcore's PKGDATADIR string (app, LV2 DSP and UI). Leave
    # Automake's install directories under DESTDIR/usr, including the data.
    substituteInPlace Makefile.am Makefile.in \
      --replace-fail '"$(pkgdatadir)"' "\"$out/share/amsynth\""

    # The release runs generated configure, not autoreconf. Keep its feature
    # tests and HAVE_CXX14 output, but require the security JUCE dialect.
    substituteInPlace configure \
      --replace-fail 'ax_cxx_compile_alternatives="14 1y"' 'ax_cxx_compile_alternatives="17"' \
      --replace-fail '#elif __cplusplus < 201402L && !defined _MSC_VER' '#elif __cplusplus < 201703L && !defined _MSC_VER' \
      --replace-fail 'This is not a C++14 compiler' 'This is not a C++17 compiler' \
      --replace-fail 'supports C++14 features with $switch' 'supports C++17 features with $switch' \
      --replace-fail 'support for C++14 language features is required' 'support for C++17 language features is required'

    rm -rf external/JUCE
    cp -R ${juceSource} external/JUCE
    chmod -R u+w external/JUCE
    x11=external/JUCE/modules/juce_gui_basics/native/juce_XWindowSystem_linux.cpp
    tr -d '\r' < "$x11" > "$x11.lf"
    mv "$x11.lf" "$x11"
    patch --fuzz=0 --batch "$x11" < ${./x11.patch}

    for file in src/core/gui/JuceIntegration.cpp Makefile.am Makefile.in; do
      substituteInPlace "$file" --replace-fail \
        'utility/juce_LinuxMessageThread.h' 'detail/juce_LinuxMessageThread.h'
    done
    substituteInPlace src/core/gui/JuceIntegration.cpp --replace-fail \
      'juce::dispatchNextMessageOnSystemQueue' 'juce::detail::dispatchNextMessageOnSystemQueue'
  '';

  nativeBuildInputs = [
    pkg-config
    intltool
    gettext
    pandoc
  ];

  buildInputs = [
    alsa-lib
    jack2
    ladspa-header
    dssi
    liblo
    freetype
    libpng
    zlib
    curl
    libX11
    libXcursor
    libXext
    libXinerama
    libXrandr
  ];

  configureFlags = [
    "--prefix=/usr"
    "--with-gui"
    "--with-alsa"
    "--with-jack"
    "--with-dssi"
    "--with-nsm"
    "--with-lv2"
    "--with-vst"
    "--with-mts-esp"
    "--without-lash"
    "--without-oss"
  ];

  installPhase = ''
    runHook preInstall

    make install DESTDIR="$PWD/stage"

    ${pluginArtifacts.install {
      sourceRoot = "stage/usr";
      artifacts = [
        {
          format = "lv2";
          source = "lib/lv2/amsynth.lv2";
          type = "directory";
          destination = "amsynth.lv2";
        }
        {
          format = "standalone";
          source = "bin/amsynth";
          type = "executable";
          destination = "amsynth";
        }
      ];
    }}

    # Only the pinned dist_banks_DATA and dist_skinsdefault_DATA leaves.
    # Keep writable user banks separate; skins are not preset candidates.
    dataRoot="$PWD/stage/usr/share/amsynth"
    bash ${./check-runtime.sh} ${./runtime.tsv} "$dataRoot"
    mkdir -p "$out/share"
    mkdir "$out/share/amsynth"
    while IFS=$'\t' read -r digest size relative; do
      install -Dm444 -- "$dataRoot/$relative" "$out/share/amsynth/$relative"
    done < ${./runtime.tsv}
    bash ${./check-runtime.sh} ${./runtime.tsv} "$out/share/amsynth"

    runHook postInstall
  '';

  postInstall = (import ../../lib/native-notices.nix { inherit lib juceSource; }).amsynth;

  meta = {
    description = "Analog modelling software synthesizer";
    homepage = "https://github.com/amsynth/amsynth";
    license = lib.licenses.gpl3Only;
    mainProgram = "amsynth";
    platforms = lib.platforms.linux;
  };
}
