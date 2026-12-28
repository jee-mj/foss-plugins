# Native notice and delivery ledger

FOSS-Plugins' repository licence does not relicense upstream code, assets, SDKs, or installers. This is a notice and delivery review register, not a complete bill of materials or binary redistribution approval. The current release targets NixOS stable 26.11, locked nixpkgs revision `6aa7b2cef3e53e8098d6f01a7dc8f54b350f4957`. Bind every decision to the exact source pin, package attribute, format and delivery channel.

## Decision channels

| Channel | Required evidence |
| --- | --- |
| Recipe and patch source | Review original/copyrighted hunks, attribution, modification notices, source links and precise terms; no third-party payload follows merely from publishing a recipe. |
| Acquisition and store import | Confirm authority for exact inputs and transformations before acquisition/import. An available URL, digest or unfree option is not authority. Restricted inputs remain outside shared builders and caches. |
| Local build, installation and use | Preserve explicit conditional, manual input and prerelease gates; review service/device state and model permissions separately. |
| Binary, bundle or standalone copy | Match actual installed linked/embedded code, generated resources and assets to corresponding source and notices. A copied plugin directory alone can omit required sibling `share/licenses` files. |
| Cache, closure, mirror, ZIP or installer | Independently review every included component, runtime, archive transformation, installer and extra library, plus all required notices, sources, relink materials and permissions. |

Check exact licence texts and copyright statements, changes, exceptions, corresponding source (including installation/build scripts where required), offers and installation information. Determine any LGPL replacement/relink route, font and share-alike obligations and AGPL network obligations where applicable. Unresolved items remain held.

## Notice components

- For JUCE, record the actual selected revision and applicable GPLv3/AGPLv3 route; project licence notices do not replace SDK or dependency notices. No commercial entitlement is assumed. Review PNG/JPEG, VST3 SDK, LV2 SDK, graphical resources, fonts, Unicode, compression and codec terms as applicable.
- CLAP/JUCE extensions require distinct wrapper, CLAP and helper texts from exact selected source. MTS-ESP versions in amsynth and RipplerX require independent notices.
- DPF/travesty, libxputty, AudioFFT and related source components require their respective terms, including copyright and attribution, rather than being relicensed by repository GPL.
- For Rust projects record all actually selected locked compiled crates, Git dependencies, UI bindings, wrapper/SDK and asset licences; a crate manifest alone does not establish full notice compliance. Preserve source and exact build graph.

## Product-level notice review

These are review requirements, not blanket clearance. The selected source and build recipes are the definitive inputs for notice verification. The eight stock instruments have a separate [whole-product opt-in register](STOCK-REVIEW.md).

| Product | Project/component records to preserve | Specific review |
| --- | --- | --- |
| amsynth | Release COPYING, MTS-ESP and JUCE | Reconcile GPLv2 text, GPL-2.0-or-later application headers, combined GPL-3.0-only metadata, factory banks and skins. |
| Audio Restoration VST | MIT project, JUCE, runtime texts | Exact ONNX runtime archive and third-party, codec, logo, model and GPU provider terms. |
| Downspout | MIT, DPF/travesty ISC, Pugl, stb fallback, DejaVu, HTTP/JSON and Hedley CC0 | Preserve all 19 notices, exact source-bundled DrumGen template provenance and actual 40-format-bundle inventory. Campione/Sidecar not admitted. |
| InstaWidth | Project and JUCE notices | Confirm complete Rajdhani OFL and attribution. |
| INTERSECT | Project GPLv3, JUCE and selected runtime texts | Signalsmith, Bungee, VelociLoops, fonts, model and runtime scope. |
| Modal Synth | Project licence declaration, randutils, Melatonin Inspector and JUCE | Confirm full GPL text and actual embedded components. |
| NeuralNote | Apache text, installer attribution, RTNeural BSD, JUCE | Separate manual Basic Pitch conversion, four CNNs, weights and model rights. |
| Peakeater | Project GPLv3, JUCE, distinct CLAP wrapper | Nested SDKs, Linux port and exact format coverage. |
| REEV-R | GPLv3 and selected JUCE | Embedded Hall Quad IR provenance, actual generated resource scope. |
| RipplerX | GPLv3, MTS-ESP and JUCE | Embedded assets and per-format source. |
| Setekh | GPLv3, JUCE, CLAP extension | Font rights and nested SDK/header coverage. |
| Space Dust Synthesizer | GPLv3, upstream third-party notices and JUCE | Glitch Goblin OFL, fonts, preset scope and selected framework route. |
| SquelchBox | GPLv3, selected NIH-plug ISC, clap-sys MIT/Apache, vst3-com MIT | COM is not the entire VST3 binding; audit lock graph, UI, assets and source. |
| Sub Orbit | Project MIT, PxPlus IBM VGA attribution, JUCE | CC BY-SA 4.0 terms and modifications, combined source requirements. |
| ToneShift EQ (both editions) | BSD, libxputty, AudioFFT, travesty, Roboto, NanoSVG and xdgmime | Exact distinct revision, b64_encode.c, stb and actual dependencies; preserve patch attribution. |
| Ultramaster KR106 | GPLv3, THIRD_PARTY_LICENSES, OFL, JUCE, CLAP extension | Nested gitlinks, fonts, resources and marks. |
| Vaporizer2 | GPLv3, muFFT, AnaMark, JUCE, CLAP extension | Selected FFT/FFTW inputs, fonts, samples and presets. |
| Wolf Shaper | Exact source GPL and DPF terms | Verify actual legacy format grants, complete notices and resources. |
| Alan expansion products | AGPL-3.0 effects / MPL-2.0 synths with selected framework | Factory/graphic resource provenance, complete corresponding source and compatible JUCE route. |
| Myzel, Højte and other expansion | Exact upstream and dependency terms from each source pin | Review graphics/cursor provenance, selected crate or JUCE closure, source correspondence and exact resource permissions. |

## Conditional and held inputs

See [Factory content](FACTORY-CONTENT.md). MT Power Drum Kit is vendor EULA/manual-input only; DrumCloud is discovery only. MechanOdd and RdPiano lack established complete project grant; OpenKick README MIT claim is incomplete evidence; Lumen's MIT text does not establish full resource and submodule scope. For INTERSECT/Audio Restoration provider alternatives, verify exact ORT archives and all CUDA/cuDNN or ROCm/MIGraphX libraries actually shipped, provider ABI and applicable producer notices; do not substitute notice files from other archive versions. NeuralNote and external model terms remain distinct. Gunk's demo IR rights and exact asset/source scope require separate clearance.

Windows delivery requires GNU runtime/SDK and any LGPL relinking, installer terms and, where applicable, Microsoft SDK/CRT/WebView2 permissions. Reconcile ToneTwist's GPL-2.0 headers with zita GPL-3.0-or-later and FogPad's exact VST3 SDK/VSTGUI/resource terms. No real Windows or macOS package right follows from a Linux host test.

## Release verification requirement

Materialize the notice inventory in the exact selected output, preserving the upstream text and copyright/attribution. Check generated resources and closure as well as file paths; the mere presence of a notice filename is not sufficient. Separately confirm lawful clean-machine acquisition and full corresponding source, including any required modifications, build/install material and relink route. No source-only delivery implies approval of a binary, cache or mirror.
