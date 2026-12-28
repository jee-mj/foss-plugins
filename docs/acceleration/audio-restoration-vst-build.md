# Audio Restoration VST: CPU and experimental provider boundaries

[Upstream](https://github.com/flarkflarkflark/AudioRestorationVST)

The native package is CPU-default, compiling plugin source against an
explicitly pinned binary ONNX Runtime and shared JUCE baseline. Optional
external models are separate, not included or automatically downloaded.
Source, model and runtime licences remain independent.

The CPU selector can be built individually with no installation:

```sh
nix build --no-link --no-update-lock-file github:jee-mj/foss-plugins/v1.0.0#audio-restoration-vst
```

Library loading and provider API checks do not establish inference,
audio quality, resource use or hardware acceptance. A CUDA variant is
held pending exact provider, runtime, driver, model and distribution
checks; choose only one identity-compatible provider variant if one is
subsequently admitted. No automatic GPU or model route is implied.

[Source capability assessment](AUDIO-013.md) · [Dependencies](../release/DEPENDENCIES.md)
· [Verification](../release/VERIFICATION.md)
