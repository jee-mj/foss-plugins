# Native package selection and per-user links

Importing `nixosModules.default` does nothing by default. `enable` defaults to
`false`; `packages`, `unfreePackages`, `linkUsers` and `cleanupUsers` all default
to `[]`. Enabling the module with packages still adds them to
`environment.systemPackages`. This is system-wide, **not** per-user isolation.
Hosts that scan system paths may already see them. Leave `linkUsers` empty if
that is sufficient. There is no home-directory sweep.

```nix
programs.foss-plugins = {
  enable = true;
  packages = [ "amsynth" "toneshifteq" ];
  unfreePackages = [ ];
  linkUsers = [ "alice" ]; # existing users.users.alice, not a path
};
```

Each named user receives the same selection under `~/.vst3`, `~/.lv2` and
`~/.clap` for the formats present. This does not link standalone applications,
VST2, DSSI, Windows builds or the independent ToneShift 2 prerelease. System
packages and home links can appear twice to a host. Check its search paths.

## Selection and permissions

- `packages` accepts standard names. `unfreePackages` separately selects
  conditional names subject to the consumer's Nixpkgs policy. Neither list
  supplies manual inputs or opens held recipes. The module does not use the
  direct flake or overlay environment gates.
- Provider variants are alternatives if separately qualified. Choose at most one of `intersect`, `intersect-cuda12`, `intersect-migraphx`
  and at most one of `audio-restoration-vst`, `audio-restoration-vst-cuda`.
  The held GPU and INTERSECT variants are not package selectors. The module rejects conflicts even without links. The variants share plugin
  identities. Check separately installed copies before changing provider;
  link checks do not inspect factory IDs, host caches or external profiles.
- [Downspout](downspout.md) excludes Campione and Sidecar. Existing unmanaged
  links and earlier generations are **not** automatically migrated. Before
  scanning, review existing search paths for both excluded bundles and for
  directories not owned by the current account. Do not assume a package
  update or a rollback makes those locations safe.
- Humus remains held.

## Factory preset overrides

The per-product option plugins.<selector>.overridePresetsFolder.enable defaults
to false. Its path defaults to ~/.cache/jee-mj/foss-plugins/<selector>/.
presetUsers and presetCleanupUsers are explicit account lists. The adapter set
is currently empty; enabling an unqualified adapter fails closed, rather
than inferring a destination or rewriting a custom preset. No automatic
factory migration or replacement of user materials is performed.

## Ownership, migration and rollback

Only configured normal accounts with a real home directly under `/home` are
supported. Names and home basenames use letters, digits, `_`, `.` and `-`,
starting with a letter or `_`. Use an existing, mounted home at activation.
The module drops privileges and supplementary groups before the helper runs;
the actual user, account home and primary group must match. UID 0, system UIDs
below 1000, UID 65534 and primary GID 0 are rejected. Symlinked homes and plugin
directories, foreign ownership and group/world-writable directories fail closed.
No `chown`, forced replacement or adoption of legacy entries is performed.

The helper locks the home and checks all destinations for that user before
changing links. Existing files, directories, dangling links and even unmanaged
links pointing to the same output block the operation. Case variants of a
requested or managed name (including its extension) block reconciliation,
even during cleanup of managed names. Any Campione or Sidecar bundle or link
in the VST3, LV2 or CLAP directories, regardless of case, blocks linking.
Cleanup leaves unrelated legacy entries alone. Resolve conflicts independently;
do not clear an entire plugin directory.

`~/.foss-plugins-nixos` stores a second hard link to each managed **symlink**,
not to plugin files. Leave this private directory intact and outside scan
paths. All these directories must be on one filesystem supporting Linux
symlink hard links, directory locks and no-follow opens. A replaced link is
not removed, even if its target string still matches. Reapplying the same
selection is idempotent. Dropped packages lose only their managed links.

- To stop managing one user, move their name from `linkUsers` to
  `cleanupUsers` for an enabled configuration before dropping the name,
  deleting or moving the account, or disabling the module. For all named
  users, emptying both package lists also requests cleanup. Empty directories
  are left alone. Disabled or unlisted means **no access**, not cleanup.
- For rollback, reapply a previous reviewed selection with explicit targets.
  Avoid rollback to configurations that overwrite unmanaged links. Keep required outputs available. Restoring links does
  not restore plugin state or guarantee session compatibility.
- Reconciliation attempts to undo changes on ordinary errors, per user, not
  across users or the system switch. A crash or an unrelated writer can
  interrupt it. Stop concurrent changes to plugin directories, review conflicts
  and rerun the intended selection. If `.retiring` remains in the private
  directory, stop and inspect it: it may contain a displaced entry requiring
  manual recovery. Never delete the registry to force adoption.

## Standalone helper

`link-plugins.sh` no longer builds anything or selects packages implicitly.
Use Bash and Python 3 as the target user with `HOME` equal to the account
home. Supply the **complete** desired set of trusted, already-built, direct
Nix store output paths, not a `result` symlink, selector or profile. Only the
existing standard Setekh 0.0.1 and RipplerX 1.5.19 layouts are supported.
Names and layouts are checked, not binary provenance. Retain a profile or
other GC root for the outputs.

```sh
./link-plugins.sh "$setekh_output" "$ripplerx_output"
./link-plugins.sh "$setekh_output"  # drop only this helper's RipplerX links
./link-plugins.sh --cleanup
```

The same protection and reconciliation rules apply. Standalone state lives
in `~/.foss-plugins-standalone`; neither manager takes over the other's links.
Clean up using the original manager before changing managers. To roll back,
pass the previous reviewed output set again.

For a disposable fixture check without activation, run
`python3 -I -B tests/test_link_plugins.py` as a normal user with Python 3.11+.
The module option check also exercises the fixture. Neither fixture simulates
a system switch, loads plugins or verifies DAW behavior.
