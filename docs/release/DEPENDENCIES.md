# Shared dependencies and coordinated upgrades

[Dependency matrix (TSV)](dependency-matrix.tsv) · [Verification](VERIFICATION.md)
· [Compatibility](COMPATIBILITY.md) · [Notice ledger](NOTICE-LEDGER.md)

The native x86-64 Linux package recipes follow Nixpkgs 26.11 stable,
locked in [flake.lock](../../flake.lock). The reviewed baseline is
`6aa7b2cef3e53e8098d6f01a7dc8f54b350f4957`. Shared system libraries and
compiler/build tools take their versions from this exact lock; consumers
using a different package set or the overlay may produce different outputs.

The TSV has one row per native selector or explicitly held candidate and
platform. It records direct recipe inputs and separately identified
framework/source constraints. Held rows are dependency research, not
selectable packages. This is not the full transitive closure, a complete
SBOM, or an independent audit of every embedded resource. Authoritative
per-package versions and patches are the committed build definitions.

## Shared baselines and exceptions

| Constraint | Scope and reason |
| --- | --- |
| JUCE 7.0.15-security | amsynth and PeakEater use scoped compatibility changes; no implicit major-version jump. |
| JUCE 8.0.18-security | Shared JUCE baseline for applicable native recipes. Preserve plugin IDs, font behavior, X11 dispatch, automation and preset recall when upgrading. |
| DPF / Pugl | Downspout and Wolf Shaper follow their pinned parent/vendor source; do not invent separate revisions where not established. |
| NIH-plug and Rust/Cargo | Squelchbox uses a pinned framework and locked build inputs. Recheck Linux dependency resolution and both CLAP/VST3 artifact contracts. |
| Vendored libxputty/AudioFFT/travesty | ToneShift EQ relies on the pinned source and distinct state/identity scheme for EQ 2. Preserve lifecycle fixes. |
| ONNX Runtime | CPU and provider binaries have explicit ABI and model boundaries. Shared names or matching version strings do not establish provider interchangeability. |

The [acceleration matrix](../acceleration-matrix.md) describes source
capabilities, not automatic installation or GPU acceptance. Distinguish
ordinary CPU DSP, SIMD, offline/background inference, external service use
and actual accelerator execution.

### Inference, external models and provider variants

Audio Restoration VST is a native CPU build with an optional separate
external model. NeuralNote requires an independently authorised exact
`features_model.ort` input; it is not included or downloaded by this
project. See [NeuralNote](../neuralnote-review.md).

INTERSECT and experimental CUDA/MIGraphX provider routes are held.
Vendor runtime, GPU driver and optional model terms are independent.
Do not install alternate providers with shared plugin IDs, or count
CPU fallback as GPU success. A matching library/SONAME and successful
load says nothing about actual accelerated graph-node execution.

## Coordinated update procedure

1. Review the proposed stable-channel or framework revision and identify
   consumers from the TSV and actual build definitions.
2. Compare direct input changes, generated resources, optional features,
   state/ID compatibility, bundled notices, external models and runtime ABI.
3. Build only affected selectors with the exact reviewed lock; preserve
   ordinary working features, use narrow source patches where needed and
   document an exception if an update cannot yet be shared.
4. Run applicable structural, isolated and actual host checks. Record
   prior/current version and the precise scope of pass, failure or not-run.
5. Update the dependency matrix with the changes and recheck the package
   export set. Maintain a machine-readable mapping; automated CI drift
   validation is a follow-up, not an established guarantee.

When a plugin needs a different framework or ABI, record the specific
reason and the condition that would retire the exception. Avoid silent
downgrades, substitutions or dropping functionality to make a build pass.
