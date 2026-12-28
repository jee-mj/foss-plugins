# Additional native product catalogue

The expansion catalogue describes 43 products across 52 native Linux format
identities (43 VST3 and 9 CLAP). It describes the source-only release scope: no binary
downloads, factory bank payloads, recordings, firmware or user data are
included. Source pins identify immutable upstream revisions, not permission
to retrieve an unreviewed archive or redistribute every asset.

Eight original stock products have explicit opt-in local-source recipes in
[`pkgs/stock-expansion`](../../../pkgs/stock-expansion/README.md), preserving
their original hosted identities, stock factory data and editor code.

| Product | Native formats | Stock factory scope |
|---|---|---|
| OpenAM-K3 | VST3 | 100 scalar timbres and additive harmonic waves |
| OpenAM-CZ1 | VST3 | 64 embedded and 64 scalar Studio Classics |
| OpenAM-R2 | VST3 | 128 publisher program records |
| openVanguard | VST3 | 128 fixed 96-float records |
| asd.4op | VST3 + CLAP | 63 OPAL parameter/harmonic records |
| OpenAM-NL3 0.3.8 | VST3 | 256 fixed SysEx tone records |
| LovelySix | VST3 + CLAP | 96 publisher-authored factory records |
| openZeta | VST3 | 128 active records (640 padding records not presets) |

Stock local-source recipes require explicit whole-product unfree opt-in and
lawfully supplied exact inputs. This is not a content-rights grant or public
binary distribution permission. No firmware or ROM is needed for the
software synthesis paths; hardware-dependent variants are excluded.
Additional expansion products have their [local-source recipes](../../../pkgs/source-candidates/expansion/README.md), licence and format scopes
recorded in the catalogue, including independent derivatives whose IDs are
not interchangeable with upstream originals.

## Release gates

- Complete independently reproducible source acquisition and corresponding
  source/notice coverage, including applicable stock branding and factory
  content terms. Migrate and retest the historical JUCE framework separately.
- Qualify graphical workflows, project state, editor, factory preset
  selection, transport and teardown for the specific native formats.
  Linux results do not establish Windows/macOS support.
- Verify product-specific obligations: AM08 Scalar requires complete MIT
  attribution; PitchLab requires exact model preferred source/exporter and
  independent historical training-data rights review.
- No default installation or public binary export is implied by source
  presence. The catalogue's per-product issues state acceptance criteria,
  not a claim that a GitHub issue was filed.

Run `python3 docs/release/day-zero/test-catalogue.py` for the offline
metadata invariants. It downloads, builds and installs nothing.
