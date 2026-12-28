# FOSS-Plugins inventory

The source interface is pinned to NixOS 26.11 on x86-64 Linux. The package
set is separate from the discovery catalogue and from optional local-source
expansion recipes. All installation is explicitly selected.

| Class | Selectors and scope |
| --- | --- |
| Standard source recipes | amsynth, audio-restoration-vst (CPU), downspout, instawidth, modal-synth, peakeater, reevr, ripplerx, setekh, space-dust-synthesizer, squelchbox, sub-orbit, toneshifteq, ultramaster-kr106, vaporizer2, wolf-shaper |
| Conditional local input | neuralnote (independently authorised exact model; no bundled or substitute model) |
| Separate prerelease | toneshifteq2 (explicit opt-in, separate identity) |
| Withheld catalogue / recipe review | intersect, intersect-cuda12, intersect-migraphx, audio-restoration-vst-cuda, gunk, mechanodd, rdpiano, openkick, lumen, mt-power-drum-kit |
| Expansion | [43-product native target catalogue](day-zero/README.md); [explicit stock local-source recipes](../../pkgs/stock-expansion/README.md). Inputs are not shipped or automatically acquired. |

No firmware-dependent product or external model is implicitly selected.
Source-only availability is not a binary redistribution or DAW certification.
The [verification scope](VERIFICATION.md), [dependency map](DEPENDENCIES.md)
and [notice and rights ledger](NOTICE-LEDGER.md) define separate requirements.

## Held candidates

A catalogue name is not a package export. A missing input, uncertain source
or asset license, or unsupported format/runtime ABI remains a hold even
with unfree enabled. Do not build a different upstream release or substitute
content merely to make a selector available. For alternate provider builds
choose only one variant with the shared plugin identity after qualification.
