{ lib, juce, juceSource, reevr, vaporizer2 }:
let
  notices = import ../lib/native-notices.nix { inherit lib juceSource; };
  # Keep the Nixpkgs patches, propagated dependencies and juceaide version
  # check. The security tag includes a suffix; the reported version does not.
  systemJuce = juce.overrideAttrs {
    version = "8.0.18";
    src = juceSource;
  };
  withFramework = package: package.overrideAttrs (old: {
    passthru = (old.passthru or { }) // { inherit juceSource; };
    meta = old.meta // {
      license = lib.toList old.meta.license ++ [ lib.licenses.agpl3Only ];
    };
  });
in
{
  reevr = withFramework (reevr.overrideAttrs (old: {
    postInstall = (old.postInstall or "") + notices.reevr;
    postPatch = (old.postPatch or "") + ''
      grep -Fq 'add_subdirectory(libs/JUCE)' CMakeLists.txt
      test -f libs/JUCE/CMakeLists.txt
      rm -rf libs/JUCE
      cp -r ${juceSource} libs/JUCE

      # Pin both sides of the program handoff, only in REEV-R's private tree.
      (
        test "$version" = 1.4.0
        client=libs/JUCE/modules/juce_audio_plugin_client
        sha256sum --strict --check <<EOF
      8024ca294c0f39635ec19f6c488713a5825379f522aa36a915d82a63a2ba8398  src/PluginProcessor.h
      d4a537e1aa071c47df188e0fc91dfa921ce248b22fc8d335796bd388bc8ab463  src/PluginProcessor.cpp
      6203366774756d49b4b49daa3654f07a32f80d2ba3c0dae071ea5b00efc6abd2  $client/juce_audio_plugin_client_VST3.cpp
      EOF
        chmod u+w "$client" "$client/juce_audio_plugin_client_VST3.cpp"
        # Only the final file (JUCE) uses CRLF. Preserve its line endings.
        sed '/^--- a\/libs\/JUCE\//,$s/$/\r/' ${./reevr/factory-program.patch} |
          patch -p1 --binary --batch --forward --fuzz=0
      )
    '';
  }));
  vaporizer2 = withFramework ((vaporizer2.override { juce = systemJuce; }).overrideAttrs (old: {
    postInstall = (old.postInstall or "") + notices.vaporizer2 old.passthru.clapJuceExtensions;
    postPatch = (old.postPatch or "") + ''
      patch -p1 --fuzz=0 --batch --forward < ${./vaporizer2/juce-font-width.patch}
    '';
  }));
}
