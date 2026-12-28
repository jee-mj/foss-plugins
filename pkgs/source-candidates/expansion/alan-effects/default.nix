# Explicit private source candidates only; never automatic installation or public admission.
# Caller supplies immutable source + notice projections and the exact reviewed JUCE framework.
{ pkgs, projections
, juceSource ? projections."alan-effects-juce8-security-8.0.18"
, allowPrivateHeld ? false
}:
let
  inherit (pkgs) lib;
  products = builtins.fromJSON (builtins.readFile ./products.json);
  patchMap = builtins.fromJSON (builtins.readFile ./patches.json);
  runtimeLibs = with pkgs; [ alsa-lib expat fontconfig freetype libGL libX11 libXcursor libXext libXinerama libXrandr libXrender libXScrnSaver ];
  # Exact known notice paths from the previously verified local 8.0.18-security source.
  sdk = "modules/juce_audio_processors_headless/format_types";
  juceNotices = [
    "LICENSE.md"
    "${sdk}/VST3_SDK/LICENSE.txt"
    "modules/juce_graphics/image_formats/pnglib/LICENSE"
    "modules/juce_graphics/image_formats/jpglib/README"
    "modules/juce_graphics/fonts/harfbuzz/COPYING"
    "modules/juce_graphics/unicode/sheenbidi/LICENSE"
    "modules/juce_core/zip/zlib/LICENSE"
    "modules/juce_audio_formats/codecs/flac/Flac Licence.txt"
    "modules/juce_audio_formats/codecs/oggvorbis/Ogg Vorbis Licence.txt"
  ];
  mk = name: info: pkgs.gccStdenv.mkDerivation {
    pname = name;
    inherit (info) version;
    src = projections."alan-effects-${name}";
    patches = map (path: ./. + "/${path}") patchMap.${name};
    nativeBuildInputs = with pkgs; [ cmake ninja pkg-config patchelf ];
    buildInputs = runtimeLibs;
    enableParallelBuilding = true;
    cmakeFlags = [
      "-D${info.plugFlag}=ON"
      "-D${info.testFlag}=OFF"
      "-DBUILD_TESTING=OFF"
      "-DFETCHCONTENT_SOURCE_DIR_JUCE=${juceSource}"
      "-DFETCHCONTENT_FULLY_DISCONNECTED=ON"
      "-DFETCHCONTENT_UPDATES_DISCONNECTED=ON"
      "-DOPENAM_BUILD_CLAP=OFF"
      "-DOPENAM_ENABLE_JACK=OFF"
      "-DOPENAM_ASIO_SDK_DIR="
      "-DOPENAM_CLAP_DIR="
      "-DASIO_SDK_DIR="
      "-DJUCE_BUILD_EXAMPLES=OFF"
      "-DJUCE_BUILD_EXTRAS=OFF"
      "-DJUCE_COPY_PLUGIN_AFTER_BUILD=OFF"
      "-DCMAKE_BUILD_TYPE=Release"
    ] ++ lib.optional (name == "openFruit") "-DOF_BUILD_TOOLS=OFF";
    preConfigure = ''
      unset ASIO_SDK_DIR
    '';
    # Only the original plugin's native VST3 target; no test/demo/audio capture executable.
    buildPhase = ''
      runHook preBuild
      cmake --build . --target ${info.target}_VST3 --parallel "$NIX_BUILD_CORES"
      runHook postBuild
    '';
    dontPatchELF = true;
    installPhase = ''
      runHook preInstall
      bundle="${info.target}_artefacts/Release/VST3/${name}.vst3"
      plugin="$bundle/Contents/x86_64-linux/${name}.so"
      test -d "$bundle" && test -f "$plugin" || { echo "Unexpected VST3 layout for ${name}" >&2; exit 1; }
      patchelf --add-rpath "${lib.makeLibraryPath runtimeLibs}" "$plugin"
      mkdir -p "$out/lib/vst3" "$out/share/licenses/${name}"
      cp -ar "$bundle" "$out/lib/vst3/"
      ${lib.concatMapStringsSep "\n" (path: ''install -Dm644 "$src/${path}" "$out/share/licenses/${name}/${path}"'') info.noticePaths}
      ${lib.concatMapStringsSep "\n" (path: ''install -Dm644 "${juceSource}/${path}" "$out/share/licenses/${name}/JUCE/${path}"'') juceNotices}
      for leaf in "${projections."alan-effects-${name}-notices"}"/*; do
        if test -f "$leaf"; then install -Dm644 "$leaf" "$out/share/licenses/${name}/supplemental/$(basename "$leaf")"; fi
      done
      runHook postInstall
    '';
    doCheck = false; # runtime/host QA deliberately separate from qualification build
    meta = {
      description = "Alan Marcero ${name}, exact pinned source with Linux-only packaging patch";
      homepage = "https://github.com/alanmarcero/${name}";
      license = [ lib.licenses.agpl3Only ] ++ lib.optional info.mpl lib.licenses.mpl20;
      platforms = [ "x86_64-linux" ];
    };
    passthru = { originalCommit = info.commit; expectedPluginCode = info.code; expectedBundleId = info.expectedId; };
  };
in
if !allowPrivateHeld then {} else
assert pkgs.stdenv.hostPlatform.system == "x86_64-linux";
lib.mapAttrs mk products
