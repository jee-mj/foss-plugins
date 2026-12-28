# PeakEater

[Upstream](https://github.com/vvvar/PeakEater) ·
[Version source](https://github.com/vvvar/PeakEater/tree/a99b8db4e67a125216634fdcab663050f7cc3add)

Native x86-64 Linux VST3, LV2 and CLAP clipper. The recipe pins the JUCE 7
security branch and a compatible CLAP wrapper; the Linux dispatch and
artifact layout are reviewed separately from upstream platform support.

Build the individual selector (no installation):

```sh
nix build --no-link --no-update-lock-file github:jee-mj/foss-plugins/v1.0.0#peakeater
```

Check the exact format's host loading, clipping response, bypass, parameter
changes and state recall in a disposable test project. A load test is not
exhaustive DSP or project acceptance. See [dependencies](release/DEPENDENCIES.md)
and [verification](release/VERIFICATION.md).
