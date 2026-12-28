# SD1 — Space Dust 1.0.18, native Linux VST3 and standalone

## Offline source check

From the repository root with the **already verified** `gadalleore/Space_Dust_Synthesizer` source at `708714eb48762bd45dfbc7c8729536b8b162d365` (NAR `sha256-5wPXgGtLzZEdeg1PhUIchvxuv9MVVWoooQiIHGf+lpE=`):

```
python3 -IB tests/presets/space-dust/check.py "$verifiedSource" --scratch "$scratchParent"
```

This is not a fetcher, a build or a host test. `--scratch` is optional; give it an absolute disposable parent. Only synthetic text is staged there. Test cases cover exact staging and rejection of existing destinations, short/duplicate/case-alias/traversal tables, extra/missing/changed leaves, symlink leaves and linked parents on both sides. `--output "$verifiedOutput"` is a separate read-only inventory check for a later approved real output, not evidence of discovery.

`pkgs/space-dust-synthesizer/factory-presets.tsv` is the exact allowlist: one SHA-256, decimal byte length and case-sensitive filename per line, tab separated. Its digest is fixed independently in `check.py`. Compare `installer/Files/Presets` (only additional source entry: `README.md`) with `share/space-dust-synthesizer/Presets` (no additional entries). Expect 52 distinct regular files, 508,903 bytes, unchanged XML, mode 0444 in the store. The staging README identifies this public factory set; it does not grant permission for an independent sound pack. Do not use installer actions, a local preset directory or external downloads to fill gaps.

## Expected state

`sparse-profiles.json` assigns every exact filename to both an absent-ID set and a set of present `PARAM` nodes **without** a `value` attribute. These are different cases. There are 45 files with 206 IDs, six with 201, and `Sleepy Bells.sdpreset` with 202. Across all files expect 10,462 explicit values, 34 absent IDs and 216 valueless nodes. Five files have valueless MPE fields. Do not assume that a 206-ID tree has 206 values.

Use the pinned `Source/PluginProcessor.cpp` `createParameterLayout()` as the oracle, not current live values. Denormalised defaults for the nine fields affected:

| ID | Default | Source lines |
| --- | ---: | --- |
| `noiseType` | 0 (White) | 3200–3202 |
| `filterOversample` | 1 | 3253 |
| `filterKeyTrack` | 0 | 3260 |
| `modFilter1KeyTrack` | 0 | 3663 |
| `modFilter2KeyTrack` | 0 | 3691 |
| `mpeMode` | 0 (Legacy) | 4371–4373 |
| `mpePitchBendRange` | 48 | 4379–4381 |
| `mpePressureDepth` | 100 | 4387–4389 |
| `mpeTimbreDepth` | 100 | 4395–4397 |

The check is specific to the hashed 206-ID processor. It checks names, XML shape, omission profiles and finite in-range float32 values, including integral Bool/Choice indices. It does not run JUCE. For actual recall, normalise and snap explicit values per the pinned parameter's range. Compare discrete indices exactly, float values in normalised units within 1e-6, and verify the nine defaults separately. Keep a per-ID difference report, including apparently inactive or linked parameters. The new completion rules cover only factory files (the reviewed 201/202 absent-ID shapes, the 206-ID layout and known valueless fields). No source file is repaired on disk. Do not impose these rules on older user files, partial external edits or JUCE state chunks.

## Target fixtures — specifications, not test results

Require separate authorisation, integrated outputs and disposable unprivileged users with isolated HOME, XDG, config and scratch storage. No user content, network, production devices or host state. Use synthetic notes, silence and generated parameter/XML data only, in addition to the reviewed factory bank. Use two distinct disposable home basenames. Capture file type, identity, permissions, link target and hashes before and after each test, plus exact class/format, output hash, host version, selections, parameter maps and skip reasons. Run both customer entry points independently.

1. **Inventory and first run.** Verify `bin/Space Dust` and `lib/vst3/Space Dust.vst3/Contents/x86_64-linux/Space Dust.so`, original JUCE/MPE, RPATH, dependencies and notice texts. Require both to reference the same absolute output root. Test direct and linked host layouts from an unrelated working directory with a decoy `Presets` directory. First run and restart: Init/defaults unchanged; 52 distinct `Factory:` rows, no automatic preset selection, user preset copy, symlink, migration or override access. Separately account for the existing app-data live `current.sdpreset` mirror and restore marker, not factory inventory.
2. **Recall.** For every exact leaf on each target, compare all 206 parameters after clean load, load from opposite-valued legal endpoints and an explicit re-pick after edits. Dirty every omitted or valueless field, including MPE. Compare to the oracle above; effect of ID order must be nil. Exercise Init, new user save, close, fresh reload, host state round trip and inactive resave. Old host snapshots with no source label must restore by value, never by name on disk. Check that tab/activation fields remain host metadata. Verify finite, bounded synthetic response and latency against clean recall; record deterministic seeds or tolerances for noisy voices before comparing.
3. **Ordinary discovery.** Use normal JUCE Documents/`Space Dust/Presets`, then an existing real absolute folder with spaces selected through the native folder chooser. Test config persistence, failed config write and fallback on unavailable config. Never accept the factory root as a user folder. Add a generated user state named `Space Dust.sdpreset` with different values and misleading XML `presetName`, a mixed-case suffix variant and an `Init.sdpreset`. Both origins and exact filenames must be distinguishable; selecting by popup snapshot must never substitute a same-named row or a freshly sorted index. Insert/remove/rename while open, cancel, refresh, change folders, close and reopen. A disappeared file must fail without changing state. Factory and host snapshots must not watch a same-named user file. Only an explicit user load/save arms the watcher; after its baseline tick, test valid and invalid external edits and balanced gestures.
4. **Bounds and errors.** Exercise unreadable/missing roots independently, ignored subdirectories, FIFO, empty/oversize (>65,536 bytes for factory data), invalid UTF-8 and symlink (including dangling leaf or linked ancestor). Test a missing factory leaf with a disposable fixture root only, never by altering the store. Try generated truncated, duplicate-ID, unknown-ID, unsupported missing-ID, wrong-root/child, nested, DTD, empty-value, nonnumeric, nonfinite, fractional Choice, out-of-range and trailing-data XML. Rejected factory reads must not change parameters, selection or preset bytes. Keep legacy regression probes: valid older/larger user files, 4,096 vs 4,097 user entries without an artificial cutoff, partial watcher edits and old host chunks. Vary JUCE magic, length and terminating NUL. Record invalid input, alias, timing or partial-application failures as open holds. This patch does not replace those legacy parsers, bound user listing, or prove safe concurrent reads.
5. **Save.** On a supporting filesystem, save an edited factory state as a new user leaf, including a factory basename not already used in that user root. Require a complete 206-value XML, no-replace publication, `User:` selection and fresh readback. Retry the same name, race two writers and test collisions with regular files, directories, hard links and symlinks. Exercise empty, padded, `.`/`..`, slash, backslash, tilde prefix, control and overlong names. Try read-only/full roots, 4,096 existing entries, write/fsync failure, no `O_TMPFILE` and unavailable `/proc/self/fd`. Failed save must report failure, leave selection and existing objects unchanged and publish no partial file. Upstream may create the default user folder on editor initialization; only explicit save should publish a named preset there. Check both users and a second instance; never delete a user object to retry.
6. **Lifecycle and rollback.** Exercise automation, rapid switches, bypass, editor close during dialogs, repeated restore, unload and multiple instances at 44.1/48/96 kHz, small, variable and large blocks. Instrument for callback I/O, allocation, waits, stale state and races. Inspect the upstream shared app-data mirror and crash marker separately. Compare baseline alone → candidate alone → retained baseline alone using copies of synthetic saves; never overwrite originals or co-load same-class variants. Record any unsupported old shape or filesystem as a limitation, not success.

This lane has **no** `overridePresetsFolder` adapter, policy or link installer. Disabled discovery must work without them. Enabled-path, owner-proof, collision, upgrade and retirement tests (52 individual links on a clean opt-in; no duplicate factory rows) require the separate approved integration. Do not run the upstream hot-reload harness on a real account: it writes and deletes a fixed filename in the configured folder.
