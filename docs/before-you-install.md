# Before you install a plugin

[Back to the README](../README.md) · [Compatibility](release/COMPATIBILITY.md)
· [Notices and asset origins](release/NOTICE-LEDGER.md)

This project provides Nix build instructions for individual instruments and
effects. It is not a ready-to-install binary release. The discovery catalogue
includes projects that are not available to install. Nothing is installed
by default. Install from the `v1.0.0` release branch using the
[NixOS setup guide](nixos-daw-setup.md).

## What has been tested?

| Check | What it tells you |
| --- | --- |
| Source reviewed | Specific parts of the code, changes or included files were examined. Check the stated scope; it is not an audit of every line. |
| Built from source | The code compiled and produced files. It does not establish working audio or controls. |
| Package-file checked | Expected files, layout or identifiers were found. This may not open a plugin. |
| Isolated host checked | A controlled test loaded the plugin and exercised specified functions. This is narrower than using the plugin in your music app. |
| Tested in a music app | A particular version and format was opened or used in a named app. Check whether sound, interface, controls and project save/reopen were actually exercised. |

**Passed** means the test met its stated criterion; **failed** means it found
a problem; **not run** means there is no result. An inconclusive result is
not a pass. Results for a different version, format, operating system or
host do not automatically apply to yours.

See the [verification matrix](release/VERIFICATION.md) for concrete examples,
including previously observed failures and whether a fix was rechecked.
Some Linux ports and added formats are downstream work rather than claims
of official platform support. The separate Windows work and [parked draft
PR #1](https://github.com/jee-mj/foss-plugins/pull/1) are experimental, not
ready-to-use releases.

## Repeat builds and included files

The lock fixes dependency identities; the recipe itself does not prove that
two machines produce identical binaries. Prior exact-output tests refer to
the tested files, not every future rebuild. A reused build output is not an
independent rebuild. The [release checklist](release/CHECKLIST.md) requires a
clean-machine replay and separately checked outputs before publication.

Code may be licensed differently from included samples, presets, fonts,
images, models or other files. See the [notice ledger](release/NOTICE-LEDGER.md)
and [dependency guide](release/DEPENDENCIES.md) for origin, terms and
unresolved requirements. The repository is GPL-3.0-or-later; its
[LICENSE](../LICENSE) contains GNU GPL v3. That does not replace upstream
or bundled-file licences. A public source repository or free download is
not by itself permission to redistribute every file.

## Try a plugin without losing your work

1. Save projects and back up presets/settings before replacing a version.
   Keep an older version if an existing project depends on it.
2. Build one selected package at a time. A `--no-link` build does not
   change your host's search paths. Only link trusted, intended output
   files. Check for existing copies and shared IDs before scanning.
3. If using the optional NixOS module, select packages explicitly. System
   package installation is not per-user isolation; home links need separate
   opt-in. Review [conflicts and rollback](linking.md). Do not assume an
   update replaces or migrates your custom presets.
4. Open a separate test project at a comfortable monitoring level. Try the
   functions you rely on, including bypass, controls and save/reopen, before
   using the version in important work.

If a plugin does not work as expected, preserve the original project and
presets. A useful bug report identifies the exact plugin version, format,
operating system, host, steps and observed result. Do not attach private
projects, recordings, credentials or third-party assets.
