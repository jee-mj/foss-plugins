# Platform, format and host compatibility

The pinned native baseline is **NixOS 26.11 stable, x86-64 Linux**. A different
distribution, architecture, host or ABI needs independent verification.
The public interface is the actual evaluated package set, not the entire
catalogue or all upstream targets.

| Format | Practical considerations |
| --- | --- |
| Native VST3 | Host and plugin must have compatible architecture and versions; check editor opening, bypass, automation, state and note release. |
| Native LV2 | Host must discover the complete bundle, including manifest and extension files. Preset/program support may vary. |
| Native CLAP | Install only into a CLAP-capable host; a VST3 test is not CLAP evidence. |
| Native DSSI / VST2 | Legacy host support varies. Keep separate exact-output tests; do not infer from the LV2 or VST3 result. |
| Standalone apps | Not automatically plugin entries. Audio/MIDI driver and device setup is a separate check. |
| Windows VST3 / CLAP via Wine | Separate delivery, architecture, runtime and host. A Wine pass is not native Windows support. [Source-only Windows recipes](WINDOWS-SOURCE.md) remain gated. |

The [verification matrix](VERIFICATION.md) records tested hosts and format
boundaries. Mixbus and REAPER are relevant native test hosts; coverage applies to exact
selected outputs, not every configuration. Clara (a separate Carla-derived
host) is a useful audition option but is not a blanket compatibility
certificate: editor rendering and host lifecycle issues require separate
checks. Keep original Carla installations intact. No host activation or
installation is implied by this repository.

## Shared identities and experimental versions

- CPU and GPU provider variants of INTERSECT and Audio Restoration VST
  are alternatives, not additive installations.
- ToneShift EQ 1.3 Live/Master and independent EQ 2 should be treated
  according to their exact plugin IDs and state formats, not their names.
- Downstream ports, format additions and hotfixes are not necessarily
  official upstream platform support. Use upstream documentation for
  officially supported systems.
- A firmware-dependent candidate must remain out unless the selected
  software mode demonstrably works without that firmware. Optional
  hardware control is a separate qualification.

Read [before installing](../before-you-install.md), then verify the exact
selected files and test project. Do not change host production profiles
or replace existing presets merely to run a qualification check.
