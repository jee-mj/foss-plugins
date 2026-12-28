# Acceleration and inference validation

The [generated acceleration matrix](acceleration-matrix.md) and its source
[catalogue](../catalog/audio-104.json) distinguish source capabilities from
available package exports. A conventional DSP plugin, SIMD path, neural
inference, external service and GPU backend are separate concepts.
"AI-assisted development" does not prove inference or rights in code/assets.

| Stage | What is established |
| --- | --- |
| Source assessment | An implemented or documented route; not actual GPU execution. |
| Build/linked library check | A particular package can build or load required interfaces. |
| Provider API check | Runtime/provider interface is available; not that model nodes run on it. |
| Model inference | Specific independently authorised model and test inputs execute. |
| Hardware/host test | Exact hardware, driver, model, host and workload measured; do not generalise. |

Native source-package delivery and optional provider routes are distinct.
The CPU-default Audio Restoration VST uses pinned binary ONNX Runtime,
not a claim to compile ONNX Runtime from source. External models remain
separate. INTERSECT, CUDA and MIGraphX routes remain held; Wine is not
native Windows GPU acceptance.

Check the catalogue and generated view without building:

```sh
python3 -B tests/audio-catalog.py --require-assessed
python3 -B scripts/render-acceleration-matrix.py --check
```

The renderer reads local metadata, not audio files, models or runtime
hardware. See [dependencies](release/DEPENDENCIES.md) and
[verification](release/VERIFICATION.md) before selecting a recipe.
