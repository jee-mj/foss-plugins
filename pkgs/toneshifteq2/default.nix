{
  cairo,
  fetchFromGitHub,
  freetype,
  lib,
  libsndfile,
  libX11,
  lv2,
  pkg-config,
  pluginArtifacts,
  stdenv,
  which,
  xxd,
}:

stdenv.mkDerivation {
  pname = "toneshifteq2";
  version = "2.0.0-unstable-2026-10-12";

  src = fetchFromGitHub {
    owner = "brummer10";
    repo = "ToneShiftEQ";
    rev = "64f4d7f2f704cbd2f90c5733d5dabc835061f45b";
    fetchSubmodules = true;
    hash = "sha256-zOLHyYEhHNvhL60BGWRKBm3G94c2ayo6xedi8+ZUd0E=";
  };

  # Engine queues output analysis even on the last block. Join before freeing
  # FFT buffers or replacing the callback target; no DSP or priority change.
  patches = [ ./join-before-cleanup.patch ./clap-state.patch ];
  patchFlags = [ "-p1" "--fuzz=0" "--forward" ];

  nativeBuildInputs = [ pkg-config which xxd ];
  buildInputs = [ cairo freetype libsndfile libX11 lv2 ];

  # Upstream changed CLAP/VST3 IDs but reused 1.3's LV2 identity. This
  # downstream plugin, UI and atom namespace must NOT restore 1.3 sessions.
  postPatch = ''
    for file in EQ12/lv2/{manifest.ttl,toneshifteq.ttl,ToneShiftEQ.h,ToneShiftEQ_ui.cpp}; do
      substituteInPlace "$file" --replace-fail \
        'urn:brummer:toneshifteq' 'urn:jee-mj:foss-plugins:toneshifteq2'
    done
    if grep -rF 'urn:brummer:toneshifteq' EQ12; then exit 1; fi
    for file in EQ12/{clap/ToneShiftEQClap.cpp,vst3/PluginDescriptor.h,lv2/toneshifteq.ttl,GUI/SpectrumViewer.h}; do
      substituteInPlace "$file" --replace-fail '"ToneShift-EQ12"' '"ToneShift EQ 2.0"'
    done
    for file in EQ12/clap/{ToneShiftEQ.cc,ToneShiftEQClap.cpp}; do
      substituteInPlace "$file" --replace-fail 'title = "ToneShiftEQ"' 'title = "ToneShift EQ 2.0"'
    done
    # All three get_class_info callbacks reject idx != 0 in this snapshot.
    substituteInPlace EQ12/vst3/ToneShiftEQVST3.cpp --replace-fail \
      'num_classes(void*) { return 2; }' 'num_classes(void*) { return 1; }'
    substituteInPlace EQ12/GUI/SpectrumViewer.h --replace-fail \
      'ToneShiftEQ - set instance name:' 'ToneShift EQ 2.0 - set instance name:'
  '';

  # Select the three actual plugin targets; the default also builds a JACK app.
  # Override upstream's /proc/cpuinfo probe with baseline x86_64 instructions.
  makeFlags = [ "STRIP=true" "TERM=" "VST3_NAME=ToneShiftEQ2" ];
  preBuild = ''
    makeFlagsArray+=("SSE_CFLAGS=-msse2 -mfpmath=sse -mfxsr -DUSE_SSE=1")
  '';
  buildFlags = [ "clap" "vst3" "lv2" ];
  enableParallelBuilding = true;

  installPhase = ''
    runHook preInstall
    ${pluginArtifacts.install {
      sourceRoot = "bin";
      artifacts = [
        {
          format = "clap";
          source = "toneshifteq.clap";
          type = "file";
          destination = "toneshifteq2.clap";
        }
        {
          format = "vst3";
          source = "ToneShiftEQ2.vst3";
          type = "directory";
          destination = "ToneShiftEQ2.vst3";
        }
        {
          format = "lv2";
          source = "ToneShiftEQ.lv2";
          type = "directory";
          destination = "ToneShiftEQ2.lv2";
        }
      ];
    }}
    install -Dm644 LICENSE "$out/share/licenses/toneshifteq2/LICENSE"
    install -Dm644 libxputty/LICENSE "$out/share/licenses/toneshifteq2/libxputty-LICENSE"
    install -Dm644 EQ12/AudioFFT/COPYING.txt "$out/share/licenses/toneshifteq2/AudioFFT-COPYING.txt"
    install -Dm644 EQ12/vst3/travesty/LICENSE "$out/share/licenses/toneshifteq2/travesty-LICENSE"
    install -Dm644 libxputty/xputty/resources/LICENSE.txt "$out/share/licenses/toneshifteq2/Roboto-Apache-2.0.txt"
    # Preserve the embedded notices without installing the complete vendor code.
    sed -n '1,/^ \*\//p' libxputty/xputty/header/nanosvg.h > "$out/share/licenses/toneshifteq2/NanoSVG.txt"
    sed -n '1,/^ \*\//p' libxputty/xputty/xdgmime/xdgmime.h > "$out/share/licenses/toneshifteq2/xdgmime.txt"
    runHook postInstall
  '';

  meta = {
    description = "ToneShift EQ 2.0 experimental pre-release with downstream LV2 identity";
    homepage = "https://github.com/brummer10/ToneShiftEQ";
    # xdgmime: choose the AFL-2.0 alternative; Roboto: Apache-2.0.
    license = with lib.licenses; [ bsd3 bsd0 mit isc zlib afl20 asl20 ];
    platforms = [ "x86_64-linux" ];
  };
}
