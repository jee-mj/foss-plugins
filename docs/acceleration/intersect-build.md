# INTERSECT: source capability and runtime boundary

[Upstream source](https://github.com/tucktuckg00se/INTERSECT)

INTERSECT combines ordinary sampler/time-stretch DSP with optional
background stem inference. CPU, CUDA, MIGraphX, DirectML and CoreML are
distinct source/runtime routes, not interchangeable proof of acceleration.
The [source-backed assessment](AUDIO-065.md) records source provenance and
provider API distinctions. The current source package selection does not
expose INTERSECT or its provider variants. Required assets, provider ABI,
model terms and reconstruction remain independent gates.

Models are not distributed or automatically acquired here. CPU fallback
is not GPU success. Any future candidate must verify exact runtime/model
inputs, driver/ABI requirements, graph-node placement, finite output and
audio playback impact independently. Wine DirectML is not native Windows
evidence; GPU execution must be tested on relevant hardware.

[Dependencies](../release/DEPENDENCIES.md) · [Verification](../release/VERIFICATION.md)
