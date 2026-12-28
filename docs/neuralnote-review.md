# NeuralNote: explicit model input

[Upstream](https://github.com/DamRsn/NeuralNote)

NeuralNote is an audio-to-MIDI transcription instrument/application. The
native recipe uses the pinned plugin source, a compatible JUCE framework
and ONNX Runtime. Its required `features_model.ort` model is an independent
manual input; it is neither included nor downloaded by this repository.

The conditional selector requires explicit unfree opt-in and a separately
authorised exact model. The NixOS module also requires the consumer to
enable the applicable Nixpkgs unfree policy. Follow the input contract in
the recipe; a random file, substitute download, or unfree flag alone must
not be accepted. Source-code licensing does not establish model or bundled
asset terms. Do not publicly cache or redistribute a model merely because
it works.

A successful package layout check is not transcription quality, inference
or model-license evidence. Check input validation, offline behavior,
resource limits, output notes and saved-state recall separately.
[Dependency map](release/DEPENDENCIES.md) · [Notice ledger](release/NOTICE-LEDGER.md)
