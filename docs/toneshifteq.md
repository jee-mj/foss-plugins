# ToneShift EQ 1.3 and separate EQ 2

[Upstream](https://github.com/brummer10/ToneShiftEQ)

The native x86-64 Linux recipes select VST3, LV2 and CLAP. The standard
1.3.0 recipe retains the original source pin
`2c9798ded641988d59e6d5e79fa88feb2d9ff13c` and plugin identities with
scoped shutdown and state-recall fixes. Live and Master processing modes
should be tested according to their actual latency behavior and identities.

EQ 2 is an independent experimental version
(`64f4d7f2f704cbd2f90c5733d5dabc835061f45b`). Its CLAP/VST3 identities
differ and the downstream LV2 namespace is distinct. It is not an in-place
upgrade for 1.3 sessions. Keep 1.3 installed for existing projects.

```sh
nix build --no-link --no-update-lock-file github:jee-mj/foss-plugins/v1.0.0#toneshifteq
FOSS_PLUGINS_TONESHIFTEQ2=1 nix build --impure --no-link --no-update-lock-file github:jee-mj/foss-plugins/v1.0.0#toneshifteq2
```

Scoped lifecycle and state fixtures cover corrected shutdown/coexistence
behavior; they do not prove every host, every graph or latency setting.
Test automation, response and project reopen separately. Keep the
vendored libxputty, AudioFFT, travesty, fonts and other applicable notices.
See [dependencies](release/DEPENDENCIES.md), [verification](release/VERIFICATION.md)
and [notices](release/NOTICE-LEDGER.md).
