# Windows source compilation

The separate `pkgs/windows-source` interface defines x86-64 GNU/MinGW source-only compilation for Oiko (Inton, Weft, Wow), TRACT and 0xFX (VST3 and CLAP). It is not a default selector, installer, bridge, Wine runtime or distribution channel. The Rust recipes use exact Cargo locks and locally supplied hash-checked dependency objects; 0xFX uses an exact locally supplied source tree and SDL2 pin, with source patches applied without fuzz or offset.

Independent source, dependency, asset and notice clearance remains required before enabling these compile recipes. They fail closed before local input inspection, require an exact selector, explicit authorized local inputs and `allowUnfree`, and do not fetch restricted material. The 0xFX compile recipe does not distribute cabinet IRs or factory content. Corresponding-source and third-party notice review is required for any distributable package.

A separate isolated Wine 12 host qualification observed synthetic audio processing, same-version state recall and teardown passing on 62/62 physical modules (64/64 logical classes: 32 VST3 modules/33 classes and 30 CLAP modules/31 classes). This is not a fresh clean build or exact artifact binding for this source interface, nor a claim of real Windows, macOS, all editors or factory presets. Inton MTS-ESP and complete live CLAP audition remain separate checks.

Gunk, unqualified or unavailable MSVC toolchain targets, and other unsupported graphs are not available selectors. Existing native packages remain independent of this interface.
