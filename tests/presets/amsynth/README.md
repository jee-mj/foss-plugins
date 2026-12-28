# amsynth 2.0.1 — Linux LV2 and standalone fixtures

## Source checks, no build or plugin execution

From the checkout, with Python 3.11+, Bash and a private scratch `TMPDIR`:

```sh
python3 -IB tests/presets/amsynth/check.py
# Optional: only an already authorized, local release-2.0.1 tarball.
python3 -IB tests/presets/amsynth/check.py --source "$archive"
```

The default fixture uses ordinary text even for `.png` paths. It tests the
same package guard with an independent synthetic TSV (SHA-256, bytes, path), including
negative cases. The optional check hashes the archive before reading members
in memory. It compares both Automake lists, bank headers and record counts,
`layout.ini` image references and every reviewed digest. The list is relative
to upstream `data/` and output `share/amsynth/`. Do not refresh it from a
build. Only `banks/` contains presets; no authoring file is a runtime asset.

## Deferred target tests (AM1, RECALL, MIG, V6)

These are specifications, not passing results or permission to run a host.
Use isolated disposable accounts, no real home, projects, media, audio device
or network. Use only generated notes, silence, dummy session state and test
files. Record the exact closure, generation, format, host, case ID, errors,
counts and before/after path, type, inode and byte hashes for each case.

1. **AM-path** — For each authorized generation, check the actual immutable
   output, not a staging tree or a bundle copy:

   ```sh
   bash pkgs/amsynth/check-runtime.sh "$PWD/pkgs/amsynth/runtime.tsv" "$out/share/amsynth"
   ```

   Expect only `bin/amsynth` and `lib/lv2/amsynth.lv2` on the application and
   plugin surfaces. Verify LV2 `manifest.ttl`, `amsynth.ttl`, plugin URI
   `http://code.google.com/p/amsynth/amsynth`, `amsynth_lv2.so` and
   `amsynth_lv2ui.so`. Verify release, MTS-ESP and JUCE 7 notices. Check all
   three ELF consumers for the selected generation's data root and no stale
   `/usr/share/amsynth` or build path. Trace opens via the direct app, LV2
   DSP plus editor, and authorized profile/bundle links from an unrelated
   working directory with no ambient factory files. Expect one shared set of
   28 immutable bank files and 17 skin files. With `AMSYNTH_SKIN` unset, both
   editors must render the default layout and its 16 images. A synthetic
   explicit skin must remain independent of bank lookup. Check missing-skin
   diagnostics only in an isolated negative fixture. Do not modify the store.
2. **AM-init** — Start twice with empty and unset XDG variables, a missing
   data parent, an existing `amsynth/` missing `banks/`, absolute custom XDG
   paths, no HOME, and a read-only data root. With no previous or legacy
   bank, expect Linux upstream's single writable `amsynth/banks/default`
   seed: byte-identical to `banks/amsynth_factory.bank` (26 programs), not
   a link. This is native startup, not an override or a library import.
   New named banks still start empty (`amSynth\nEOF\n`). Verify all data
   leaves under the output are mode 0444. Edit and name a slot, save, reopen, compare
   all values and verify the file remains in persistent storage. Where
   unwritable, require read-only factory discovery without redirection.
   Repeat with concurrent initializations, a pre-existing default, dangling
   default link, a directory collision, legacy `.amSynth.presets` and
   `.amsynth/` with and without existing modern destinations. Check upstream
   legacy migration separately from first creation. No replacing a user
   object, following a dangling leaf to create its target, or reseeding.
3. **AM-identity** — Generate a user bank named `BriansBank01.amSynth.bank`
   with a distinct slot value. Both sections must remain selectable. Save
   and reopen each LV2 selection and compare the actual bank and slot,
   including `factory/BriansBank01.amSynth.bank` versus the legacy user
   label. Test old unqualified values with and without a collision (original
   user-first order). Check normal user Save/Clear, denied factory Save/Clear,
   same-name new-bank rejection, and an explicit standalone `-b` user path.
   No writes to stock or to a user namesake when stock is selected.
4. **AM-slots** — Per format, enumerate by factory filename and zero-based
   record order, not display text or global list position. Expect 0–25 in
   `amsynth_factory.bank` and 0–127 in the other 27 banks: 3,482 records.
   Do not count padded empty slots or require an LV2 preset extension.
   Select each from both clean and dirty unlocked state, compare named
   parameters against the pinned parser/defaults, edit, save synthetic
   state, close, restore fresh, resave inactive and reselect. Test locked
   parameters separately. Repeat on a different output generation; test
   rollback with copies of old synthetic saves, never both versions at once.
5. **AM-MIDI** — Instrument CC0 and program changes, including same-slot
   switches, while another instance rescans after creating/saving a bank.
   Check index changes, editor open/close, unload, reload, multiple block
   sizes and 44.1/48/96 kHz. Require correct bounded selection with no
   callback file/stat work, allocation/free, lock waits, stale references,
   races, nonfinite output or lost user edits. The upstream mutable scan
   cache and MIDI bank-copy/mtime path remain open; do not pass this gate
   on delivery or syntax checks.

No folder override is implemented here. A separately approved adapter must
prove exactly 28 individual links on clean opt-in, no skin links, no stock
aliases in the menu, user collision retention, and safe disable/rollback.
