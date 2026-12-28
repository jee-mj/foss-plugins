{ lib, runCommand, packageSet, unfreeOptIn }:
let
  # Cover consumers without dedicated artifact checks. Never execute a plugin.
  expected = {
    amsynth = [ "bin/amsynth" "lib/lv2/amsynth.lv2" ];
    modal-synth = [ "bin/Modal synthesiser" "lib/vst3/Modal synthesiser.vst3" ];
    ripplerx = [ "lib/vst3/RipplerX.vst3" "lib/lv2/RipplerX.lv2" ];
    setekh = [ "lib/vst3/Setekh.vst3" "lib/lv2/Setekh.lv2" "lib/clap/Setekh.clap" ];
    space-dust-synthesizer = [ "bin/Space Dust" "lib/vst3/Space Dust.vst3" ];
    ultramaster-kr106 = [ "bin/Ultramaster KR-106" "lib/vst3/Ultramaster KR-106.vst3"
      "lib/lv2/Ultramaster KR-106.lv2" "lib/clap/Ultramaster KR-106.clap" ];
  } // lib.optionalAttrs (unfreeOptIn && builtins.getEnv "FOSS_PLUGINS_NEURALNOTE_CHECK" == "1") {
    neuralnote = [ "bin/NeuralNote" "lib/vst3/NeuralNote.vst3" ];
  };
  packages = packageSet.freePackages // packageSet.unfreePackages;
in
lib.mapAttrs' (name: paths: lib.nameValuePair "${name}-artifacts" (runCommand "${name}-artifacts" ({
  plugin = packages.${name};
} // lib.optionalAttrs (name == "neuralnote") {
  allowSubstitutes = false;
  preferLocalBuild = true;
}) ''
  shopt -s nullglob
  for path in ${lib.escapeShellArgs paths}; do
    case "$path" in
      *.vst3) files=("$plugin/$path/Contents/x86_64-linux/"*.so)
              test "''${#files[@]}" -ge 1 && test -s "''${files[0]}" || exit 1 ;;
      *.lv2) test -s "$plugin/$path/manifest.ttl" ;;
      *.clap) test -s "$plugin/$path" ;;
      bin/*) test -x "$plugin/$path" ;;
    esac
  done
  actual=("$plugin"/bin/* "$plugin"/lib/{lv2,vst,vst3,clap,dssi,ladspa}/*)
  test "''${#actual[@]}" -eq ${toString (builtins.length paths)}
  touch "$out"
'')) expected
