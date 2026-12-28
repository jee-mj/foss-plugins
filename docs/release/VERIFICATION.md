# Verification and known limitations

The supported build baseline is x86-64 Linux with the committed Nixpkgs
26.11 stable lock. Results apply to the exact version, build, format, host
and functions checked. Source review, compilation, artifact inspection
and host behavior are different kinds of evidence.

## Checks and practical scope

| Check | Expected result / scope |
| --- | --- |
| Source and lock checks | Exact source and dependency pins; input guards and release selection checks. Does not establish runtime behavior. |
| Package build and layout | Expected library, bundle and entrypoint files; required notices and resources. Does not establish host acceptance. |
| Synthetic processing | Scoped audio/MIDI, finite output, state recall, lifecycle or automation, depending on the test. No unrelated music used. |
| Native host audition | Scoped exact-output testing in applicable Linux hosts, including Mixbus or REAPER. Not a guarantee for another host or project. |
| Windows-format compatibility | Wine on Linux is distinct from native Windows. [Windows source compilation](WINDOWS-SOURCE.md) is separate from native package exports. |
| Repeat-build evidence | Compare independently reconstructed inputs and outputs. A reused store result does not establish independently rebuilt byte equality. |

## Current source-selection verification

The committed stable lock evaluates the standard source selectors and
conditional gates offline. This is not a completed clean-machine build.
Only the following retained Linux outputs have exact module-level basic
host evidence; other package versions, formats and independent local-source
projections require their own build and host verification.

| Plugin or workflow | Scoped result and limit |
| --- | --- |
| RipplerX 1.5.19, native VST3 and LV2 | Basic exact-output host passes; comprehensive controls and project recall remain separate. |
| Space Dust 1.0.18, native VST3 | Basic exact-output host pass; 52 factory presets present. Exhaustive state/controls remain separate. |
| Wolf Shaper 1.0.2, native LV2 | Basic exact-output host pass; DSSI/VST2 scoped headless checks are not live acceptance. |
| Downspout 0.16.2 | Selected source recipes and targeted clock, release, state and lifecycle corrections; build and retest against this lock before making exact-output claims. |
| ToneShift EQ 1.3 and optional EQ 2 | Separate package/processor identities; verify state, latency and host behavior for selected outputs. |
| Native expansion | Local-source recipes or catalogue entries with explicit content and notice gates. Requalify the exact public source projections rather than transferring another build's result. |
| Inton / tuning workflows | Dedicated tuning-client/MTS tests; loading does not establish retuning interoperability. |
| Inference and acceleration | Model and hardware-specific validation; library loads do not establish inference correctness or real-time capacity. |
| Windows-format testing | 62/62 physical modules and 64/64 logical classes passed isolated Wine 12 processing, same-version state recall and teardown; public source binding is pending. Do not infer native Windows or live editor acceptance. |

No universal compatibility, independent clean-machine reconstruction or
binary redistribution claim is made simply by publishing source recipes.
The [content and notice ledger](NOTICE-LEDGER.md) is separate from technical
testing.

## Reproduce a scoped check

Use a clean checkout and committed lock; ensure approved inputs are local
for an offline run. Test in a disposable project with synthetic audio/MIDI.
Record plugin version/source pin, format, binary digest, applicable host
version, sample rate, buffer, actions and result. Keep passed, failed,
inconclusive and not-run results separate. Do not publish private project
files or third-party assets.

```sh
nix flake check --no-build --no-update-lock-file
python3 -B tests/audio-catalog.py
python3 -B scripts/render-acceleration-matrix.py --check
```

Inspect available check attributes before selecting applicable package
checks. The commands above do not install or activate anything. A
separate machine replay comparing the intended outputs is required to
make a repeat-build claim.
