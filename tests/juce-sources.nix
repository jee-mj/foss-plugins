{ runCommand, packageSet, juce7, juce8, unfreeOptIn }:
let
  seven = [ "amsynth" "peakeater" ];
  eight = [
    "audio-restoration-vst" "instawidth" "modal-synth"
    "reevr" "ripplerx" "setekh" "space-dust-synthesizer" "sub-orbit"
    "ultramaster-kr106" "vaporizer2"
  ];
  gated = [ "neuralnote" ];
  matches = packages: input: builtins.all (name: packages.${name}.juceSource.outPath == input.outPath);
  free = packageSet.freePackages;
  conditional = packageSet.unfreePackages;
in
assert juce7.rev == "f64b6ee3b5db2f6fd0b280392e71909559383c32";
assert juce8.rev == "e929d107f59a7d14d826236bbe66fcc4ee46fdc8";
assert builtins.length (seven ++ eight ++ gated) == 13;
assert matches free juce7 seven && matches free juce8 eight;
assert !(free ? cavey) && !(conditional ? cavey);
assert builtins.all (name: conditional ? ${name} && !(free ? ${name})) gated;
assert !unfreeOptIn || matches conditional juce8 gated;
assert free.amsynth.version == "2.0.1" && free.space-dust-synthesizer.version == "1.0.18";
assert free.downspout.version == "0.16.2";
assert builtins.elem "neuralnote" packageSet.unfreePackageNames;
assert free.toneshifteq.version == "1.3.0" && !(free ? toneshifteq2) && !(conditional ? toneshifteq2);
runCommand "foss-plugins-juce-sources" { } ''touch "$out"''
