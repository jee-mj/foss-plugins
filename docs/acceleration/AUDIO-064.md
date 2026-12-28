# AUDIO-064 — PeakEater

Assessment: **complete; none; not-applicable** (2026-10-17).
Pinned source: `vvvar/PeakEater` at `a99b8db4e67a125216634fdcab663050f7cc3add`, identical to the catalog's existing source package revision.

- [Clipper.cpp](https://github.com/vvvar/PeakEater/blob/a99b8db4e67a125216634fdcab663050f7cc3add/source/processor/Clipper.cpp): upsampling, IIR prefilter, pre-gain, selected analytic sigmoid/waveshaping, post-gain/filter and downsampling. Sigmoid/tanh here are transfer functions, not a neural network.
- [CMakeLists.txt](https://github.com/vvvar/PeakEater/blob/a99b8db4e67a125216634fdcab663050f7cc3add/CMakeLists.txt): JUCE, CLAP extensions and plugin artifacts; no model runtime integration.

The native `peakeater` recipe is documented in [PeakEater](../peakeater.md).
There is no recorded inference route. Ordinary source-build and scoped
artifact checks do not establish an acceleration backend or Windows/Wine
runtime compatibility.
