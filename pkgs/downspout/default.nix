{
  cmake,
  dbus,
  fetchFromGitHub,
  lib,
  libGL,
  libX11,
  libXcursor,
  libXext,
  libXrandr,
  libXrender,
  ninja,
  pkg-config,
  pluginArtifacts,
  python3,
  stdenv,
}:

let
  # Excluded products: not configured, compiled, tested or installed by this selection.
  omittedBundles = [ "drift" "guardian" "e_mix" "tuney_vst" ];
  # Positive install list, independent of upstream's optional install rules.
  bundles = [
    "bassgen" "p_mix" "m_mix" "t_mix" "mixgen"
    "loopdelay" "lightverb" "melgen" "rift" "orchid" "ambo"
    "drumgen" "drumkit" "syrinx" "cadence" "arpgen"
    "counterpointer" "gremlin" "gremlin_driver" "ground"
    "floozy" "basilico" "canticle" "moka" "luma" "paunchlad"
    "lifeform" "xoxolo" "harmonic_atlas" "conductor"
    "mnemosyne" "polymeter" "oracle" "mosaic"
    "resonance_garden" "orbit" "chipper" "skream"
    "worms" "magneto"
  ];
in
assert lib.assertMsg (
  builtins.length bundles == 40 && lib.allUnique bundles
  && builtins.all (name: builtins.match "[a-z_]+" name != null
    && !(builtins.elem name ([ "campione" "sidecar" ] ++ omittedBundles))) bundles
) "Downspout: invalid default VST3 allowlist";
stdenv.mkDerivation {
  pname = "downspout";
  version = "0.16.2";
  passthru = { inherit bundles omittedBundles; };

  src = fetchFromGitHub {
    owner = "danja";
    repo = "downspout";
    rev = "0514385b0adc55ef9a4f592a5d6b412e0758809f"; # v0.16.2
    hash = "sha256-k662LdECtL3xMy5Mb8HfzhS3xf/CJOychZ1plW5vBv4=";
  };

  patches = [
    ./campione-dpf-browser.patch
    ./syrinx-vst3-state.patch
    ./magneto-note-gate.patch
    ./lifeform-clock.patch
    ./luma-clock.patch
    ./lifeform-session-midi.patch
    ./luma-session-midi.patch
    ./clock-vst3-event-bus.patch
    ./clock-vst3-clear.patch
    ./clock-led-feedback-optin.patch
    ./gremlin-led-feedback-optin.patch
    ./gremlin-driver-action-release.patch
    ./gremlin-state-retention.patch
    ./mmix-stop-state.patch
    ./paunchlad-led-state-retention.patch
  ];

  nativeBuildInputs = [ cmake ninja pkg-config python3 ];
  buildInputs = [ dbus libGL libX11 libXcursor libXext libXrandr libXrender ];

  cmakeFlags = [
    "-DBUILD_TESTING=ON"
    "-DDOWNSPOUT_ENABLE_DPF=ON"
    "-DDOWNSPOUT_BUILD_SCREENSHOT_APPS=OFF"
    # The picker patch and coordinator switch do not disable these transports.
    "-DDOWNSPOUT_BUILD_CAMPIONE=OFF"
    "-DDOWNSPOUT_BUILD_SIDECAR=OFF"
    "-DDOWNSPOUT_BUILD_DRIFT=OFF"
    "-DDOWNSPOUT_BUILD_GUARDIAN=OFF"
    "-DDOWNSPOUT_BUILD_EMIX=OFF"
    "-DDOWNSPOUT_BUILD_TUNEY_VST=OFF"
    "-DDOWNSPOUT_BUILD_AI_COORDINATOR=OFF"
    "-DDOWNSPOUT_VELOCILOOPS_DIR=/does-not-exist"
    # Upstream tests use assert(); CMake's default Release flags define NDEBUG.
    "-DCMAKE_CXX_FLAGS_RELEASE=-O2 -UNDEBUG"
    "-DCMAKE_C_FLAGS_RELEASE=-O2 -UNDEBUG"
  ];

  postPatch = ''
    test -f third_party/DPF/CMakeLists.txt
    test -f third_party/DPF/dgl/src/pugl-upstream/include/pugl/pugl.h
    # Both Campione picker paths must remain on the built-in DPF browser.
    if grep -Fq '::popen' plugins/campione/src/dpf/CampioneUI.cpp; then
      echo 'Campione UI still launches an external picker' >&2
      exit 1
    fi
  '';

  postConfigure = ''
    for entry in campione:CAMPIONE sidecar:SIDECAR drift:DRIFT guardian:GUARDIAN e-mix:EMIX tuney-vst:TUNEY_VST; do
      held="''${entry%:*}"
      switch="''${entry#*:}"
      if ! grep -Fxq "DOWNSPOUT_BUILD_$switch:BOOL=OFF" CMakeCache.txt ||
          test -e "plugins/$held" || test -L "plugins/$held"; then
        echo "Downspout failed to exclude $held" >&2
        exit 1
      fi
    done
  '';

  doCheck = true;
  checkPhase = ''
    runHook preCheck
    ctest --test-dir . --output-on-failure --no-tests=error -j "$NIX_BUILD_CORES"
    runHook postCheck
  '';

  installPhase = ''
    runHook preInstall
    cd .. # cmake's build hook leaves the working directory in build/
    for held in campione sidecar ${lib.escapeShellArgs omittedBundles}; do
      test ! -e "build/bin/$held.vst3" && test ! -L "build/bin/$held.vst3" || {
        echo "Unexpected held VST3: $held" >&2
        exit 1
      }
    done
    for bundleName in ${lib.escapeShellArgs bundles}; do
      bundle="build/bin/$bundleName.vst3"
      moduleDir="$bundle/Contents/x86_64-linux"
      if test -L "$bundle" || test -L "$bundle/Contents" || test -L "$moduleDir" ||
          ! test -s "$moduleDir/$bundleName.so"; then
        echo "Missing, empty or indirect VST3 shared library: $bundleName" >&2
        exit 1
      fi
    done

    # Pinned DPF emits one Linux module per bundle. Do not copy nested extras.
    ${pluginArtifacts.install {
      sourceRoot = "build/bin";
      artifacts = map (name: let path = "${name}.vst3/Contents/x86_64-linux/${name}.so"; in {
        format = "vst3";
        source = path;
        type = "file";
        destination = path;
      }) bundles;
    }}

    # Guard against future accidental registration of retired product bundles.
    for omitted in ${lib.escapeShellArgs omittedBundles}; do
      test ! -e "$out/lib/vst3/$omitted.vst3" && test ! -L "$out/lib/vst3/$omitted.vst3" || {
        echo "Unexpected omitted VST3: $omitted" >&2
        exit 1
      }
    done

    # Copy only the hash-reviewed factory data; the source attribution fields
    # remain unchanged. No reference PDF, generator, unrelated resource or user file.
    mkdir -p "$out/lib/vst3/drumgen.vst3/Contents/Resources"
    python3 ${./drumgen-patterns.py} install ${./drumgen-patterns.tsv} \
      plugins/drumgen/patterns "$out/lib/vst3/drumgen.vst3/Contents/Resources/patterns"

    install -Dm644 ${./drumgen-patterns-provenance.txt} \
      "$out/share/doc/downspout/DrumGen-template-provenance.txt"

    # Generate only reviewed attribution blocks; never ship entire vendor headers.
    python3 ${./collect-licenses.py} "$PWD" "$out/share/licenses/downspout" ${./CC0-1.0.txt}
    runHook postInstall
  '';

  meta = {
    description = "Generative and algorithmic VST3 audio plugins";
    homepage = "https://github.com/danja/downspout";
    # stb_truetype is distributed under its MIT alternative; JSON's Abseil
    # C++11 fallback is not compiled by this C++20 build.
    license = with lib.licenses; [
      mit isc zlib bitstreamVera cc0
      # The pinned stb_image dedication has no SPDX identifier. Give its
      # installed verbatim notice a package-local LicenseRef for the free gate.
      (publicDomain // { spdxId = "LicenseRef-stb-image-PD-fallback"; })
    ];
    platforms = [ "x86_64-linux" ];
  };
}
