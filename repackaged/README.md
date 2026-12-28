# Repackaged assets

This is not a staging directory. Keep vendor archives, samples, IRs, models and personal files outside the checkout. Do not rely on Git ignoring them.

No model is included. [NeuralNote 1.1.0](../pkgs/neuralnote/default.nix) requires an [authorized manual input](../docs/release/dependencies/neuralnote-model.md) and uses shared ONNX Runtime from Nixpkgs. Do not add a model or runtime archive here.

[MT Power Drum Kit 2.1.5.0](../pkgs/mt-power-drum-kit/default.nix) is a held name only. Archive overrides are disabled. No vendor archive is included or verified. Follow the [manual input policy](../docs/release/FACTORY-CONTENT.md); other versions and native runtime compatibility require separate review.
