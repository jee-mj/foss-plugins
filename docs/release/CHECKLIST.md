# Release and dependency-update checklist

Use this checklist when selecting or updating a package.

1. Confirm intended package/format identities and platform support.
   Distinguish installable, conditional, experimental and held selections.
2. Review source and dependency pins; preserve existing features and
   original identities wherever possible. Keep patch scope explicit.
3. Verify all required input origins, licences and notices, including
   models, presets, artwork, fonts and generated resources. Unfree opt-in
   does not override a missing-input or distribution hold.
4. Test clean checkout/lock evaluation and reconstruct approved inputs
   without undisclosed local dependencies. Check independent hashes and
   compare intended outputs when making reproducibility claims.
5. Build affected package selectors. Inspect format layout, identifiers,
   complete required resources and notices. Exercise scoped audio/MIDI,
   editor/lifecycle, automation, state and failure behavior as applicable.
6. Test the actual selected version in a separate music-app project. Check
   duplicate identities, rollback, backup and explicit linking. Report
   passed, failed, inconclusive and not run separately per format/host.
7. Review dependency upgrades across affected packages and document
   ABI/format exceptions before advancing the shared stable baseline.
8. Review source contents for distribution rights, notice completeness
   and reproducible build inputs. Treat binary/cache distribution as a
   separate decision. Do not distribute proprietary vendor inputs or
   source material without an applicable grant.

See [dependencies](DEPENDENCIES.md), [verification](VERIFICATION.md) and
[notices](NOTICE-LEDGER.md).
