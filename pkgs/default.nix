{ callPackage, juce7SecuritySource, juce8SecuritySource, reevr, wolf-shaper, vaporizer2 }:

let
  pluginArtifacts = callPackage ../lib/plugin-artifacts.nix { };
  juceRuntime = callPackage ../lib/juce-runtime.nix { };

  juce8Args = { inherit pluginArtifacts juceRuntime; juceSource = juce8SecuritySource; };
  scoped = callPackage ./juce-overrides.nix {
    inherit reevr vaporizer2;
    juceSource = juce8SecuritySource;
  };
in
rec {
  # Independent pre-release gate; not a module option or an unfree dependency.
  toneshifteq2 = callPackage ./toneshifteq2 { inherit pluginArtifacts; };

  # Source license classification, not clearance for assets or combined outputs.
  freePackages = {
    inherit wolf-shaper;
    inherit (scoped) reevr vaporizer2;
    instawidth = callPackage ./instawidth juce8Args;
    sub-orbit = callPackage ./sub-orbit juce8Args;
    amsynth = callPackage ./amsynth { inherit pluginArtifacts; juceSource = juce7SecuritySource; };
    modal-synth = callPackage ./modal-synth juce8Args;
    space-dust-synthesizer = callPackage ./space-dust-synthesizer juce8Args;
    squelchbox = callPackage ./squelchbox { inherit pluginArtifacts; };
    downspout = callPackage ./downspout { inherit pluginArtifacts; };
    ultramaster-kr106 = callPackage ./ultramaster-kr106 juce8Args;

    # Phase 1 accept-source: GPL-3.0 / Apache-2.0, complete source, reviewed.
    setekh = callPackage ./setekh juce8Args;
    ripplerx = callPackage ./ripplerx juce8Args;
    peakeater = callPackage ./peakeater (juce8Args // { juceSource = juce7SecuritySource; });
    toneshifteq = callPackage ./toneshifteq { inherit pluginArtifacts; };
    audio-restoration-vst = callPackage ./audio-restoration-vst juce8Args;
  };

  # Explicitly selected, separately authorised local model. No bundled model
  # or remote artifact download is permitted by the recipe's requireFile.
  unfreePackages = {
    neuralnote = callPackage ./neuralnote juce8Args;
  };

  # Discovery metadata only. Neither the unfree flag nor a historical local
  # audition establishes redistribution rights, source completeness or runtime ABI.
  # These names are absent from runnable selectors until their individual gates clear.
  heldPackageNames = [
    "intersect" "intersect-cuda12" "intersect-migraphx" "audio-restoration-vst-cuda"
    "gunk" "mechanodd" "rdpiano" "openkick" "lumen" "mt-power-drum-kit"
  ];

  freePackageNames = builtins.attrNames freePackages;
  unfreePackageNames = builtins.attrNames unfreePackages;
}
