# Linux source-only checks

Use an offline namespace, private empty HOME and private absolute TMPDIR on a
local filesystem. Run as an ordinary user at the checkout root. Supply only
resident, reviewed inputs: `archive` = amsynth release-2.0.1 tarball,
`verifiedSource` = Space Dust 708714eb48762bd45dfbc7c8729536b8b162d365,
`locked` = the Nixpkgs source matching the lock. Do not fetch missing inputs.

```sh
python3 -IB tests/presets/check-patches.py "$archive" "$verifiedSource"
python3 -IB tests/presets/amsynth/check.py --source "$archive"
python3 -IB tests/presets/space-dust/check.py "$verifiedSource" --scratch "$TMPDIR"
python3 -IB -m unittest discover -s tests -p 'test_link_*.py'
NIX_PATH='' nix-instantiate --eval --strict --store dummy:// \
  --option allow-import-from-derivation false --option builders '' --option substituters '' \
  --restrict-eval -I "$PWD" -I "$locked" tests/presets/recipes.nix --arg locked "$locked"
```

The first command verifies both source pins before copying only the necessary
code to scratch. It requires Python 3.11+, Nix, GNU patch and a C++17 g++.
It applies both preset patch pairs without offsets or fuzz, checks legacy
source invariants and runs two file-only programs on synthetic bytes. Requires
Linux `renameat2`, `O_TMPFILE` and `/proc/self/fd`. An unsupported scratch
filesystem is a failed prerequisite, not a skip or permission to overwrite.
No plugin, app, DSP, JUCE, upstream tests, installer or audio device runs.
The recipe test uses inert fetchers and derivation constructors; it is not
a derivation, install test or proof of an immutable output.

The link tests replace account, policy, store and registry inputs only in the
fixture. They include real individual links to **synthetic** leaves shaped
like the two inventories (28 banks, no skin; 52 presets). They do not qualify
an adapter. Both product registries are empty: no package selection implies
preset management. The per-plugin `overridePresetsFolder.enable` default is
false and `.path` defaults to the literal `~/.cache/jee-mj/foss-plugins/<plugin_Name>/`.
There is no runtime consumer of the system policy and committed link proofs.
Enabling either override with the module active must fail before activation.

See [amsynth](amsynth/README.md) and [Space Dust](space-dust/README.md) for
pinned checks and separate, **not run**, artifact and legacy test requirements.
Keep release checks and independent content/notice review separate.

## REEV-R factory programs (native 1.4.0)

With the same offline precautions, supply the resident Nixpkgs REEV-R source
with submodules, the locked JUCE 8 security source and locked Nixpkgs:

```sh
python3 -IB tests/presets/reevr/check.py "$reevr" "$juce8" "$locked"
```

This checks the 11 original XML digests and program/menu mappings, evaluates
the override with inert inputs and runs only the post-copy patch commands on
three scratch source files (Bash, GNU patch, sed and coreutils). The Python
fixtures model explicit writes versus controller sync and project restore.
They do not run C++, emulate JUCE serialization, or prove audio or host recall.
No external presets, folder adapter or rights clearance are involved.
