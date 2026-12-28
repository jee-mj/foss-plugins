# Exact local source projections

Nineteen source and notice projections bind explicit paths, byte hashes,
executable modes and NARs for Myzel, Højte, PitchLab, Acoustic Loom and
AM08 Scalar. All current projections use source attribution notices;
required upstream licence texts remain applicable.

The included byte-addressed metadata is limited to screened Cargo graph
metadata and current source-modification attribution text. Other input
bytes must be explicitly supplied by the caller as approved local regular
files. No upstream source archive, sample, recording, binary, firmware,
factory sequence or automatic acquisition is included.

```sh
python3 -B replay.py myzel-galena "$scratch/new-source" --local-inputs "$LOCAL_INPUT_MAP"
python3 -B replay.py myzel-galena "$scratch/new-source"
python3 -B test-index.py
```

Use the exact positive input IDs specified by the manifest; the external
JSON map is not a directory search instruction. Included metadata is
resolved only by its exact hash. Source leaves must match the declared
byte/hash/mode and complete projection NAR. Missing, additional, changed
and symlink paths fail. Output must be new and under controlled scratch.

These source identities require independent native build verification.
Complete preferred and corresponding source, actual applicable rights and
linked notices remain separate public distribution conditions. No public
or default package export is provided.
