# Coordinated private source-candidate interface. No default/public package
# export, automatic acquisition, or implicit rights-held admission.
{ pkgs ? throw "Supply caller-pinned stable 26.11 pkgs"
, projections ? {}
, alanEffectsJuceSource ? projections."alan-effects-juce8-security-8.0.18"
, alanSynthJuceSource ? projections."alan-synths-juce8-8.0.9"
, enablePrivateQA ? false
, allowRightsHeld ? false
}:
if !enablePrivateQA then {} else
let
  lanes = [
    (import ./alan-effects {
      inherit pkgs projections;
      juceSource = alanEffectsJuceSource;
      allowPrivateHeld = true;
    })
    (import ./alan-synths {
      inherit pkgs projections;
      juceSource = alanSynthJuceSource;
      allowPrivateHeld = allowRightsHeld;
    })
    (import ./myzel { inherit pkgs projections; allowPrivateHeld = true; })
    (import ./rust { inherit pkgs projections; allowPrivateHeld = allowRightsHeld; })
    (import ./other { inherit pkgs projections; allowPrivateHeld = true; })
  ];
  allNames = builtins.concatLists (map builtins.attrNames lanes);
  result = builtins.foldl' (acc: lane: acc // lane) {} lanes;
in
assert builtins.length allNames == builtins.length (builtins.attrNames result);
(import ./unfree-selection.nix { inherit pkgs; }) result
