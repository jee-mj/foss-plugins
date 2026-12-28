# FOSS-Plugins v1.0.0 release notes

- Support the Nixpkgs 26.11 stable baseline on x86-64 Linux, with pinned
  compatible shared dependencies and explicit package-specific exceptions.
- Individual package selectors, default-disabled optional installation,
  explicit conditional selections and ownership-aware linking/rollback.
- Downspout curated plugin suite and selected compatibility fixes: Lifeform
  and Luma clock/Clear behavior, Magneto held-note gate, MIDI, state and
  lifecycle fixes, preserving original plugin identities where appropriate.
- Retain upstream source attribution and independently document bundled
  files, preset/model dependencies and unresolved content permissions.
- Source catalogue and format notes distinguish installable recipes,
  gated packages, experimental downstream support and held candidates.
- Clarify verification scope, safe audition and repeat-build limitations.
  Windows/Wine, legacy formats, tuning, models and acceleration have their
  own compatibility checks.

See [compatibility](COMPATIBILITY.md), [verification](VERIFICATION.md),
[dependencies](DEPENDENCIES.md) and [notices](NOTICE-LEDGER.md). Source
recipes do not establish binary redistribution rights.
