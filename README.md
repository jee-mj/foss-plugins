# FOSS-Plugins
**A NixOS music-production module for musicians using virtual instruments
and effects on PCs.** Build a digital audio workstation (DAW) environment
with the synths, MIDI tools and audio processors you choose, and keep that
selection in the same flake as the rest of your NixOS configuration.

FOSS-Plugins targets **x86-64 Linux with NixOS 26.11 stable**. It provides source
recipes and a NixOS module, not a DAW installer or a universal plugin
compatibility guarantee. Nothing is installed automatically.

[Get started](#add-to-your-nixos-flake) ·
[Explore instruments and effects](#choose-your-plugins) ·
[Check compatibility](#check-compatibility-before-installing) ·
[Full setup guide](docs/nixos-daw-setup.md)

## Add to your NixOS flake

**1. Add the input** inside the existing `inputs` of your `flake.nix`:

```nix
foss-plugins.url = "github:jee-mj/foss-plugins/v1.0.0";
foss-plugins.inputs.nixpkgs.follows = "nixpkgs";
```

Use the **`v1.0.0` release branch** for this setup. The `main` branch
initially matches this release, but release branches are the recommended
installation targets. Use `github:NixOS/nixpkgs/nixos-26.11` for the
reviewed build baseline, and retain your `flake.lock` so later rebuilds
use the selected revisions.

**2. Import the module** in your existing NixOS host's module list and
choose the plugins you want. Replace `your-user` with your existing normal
login account, or leave `linkUsers = [ ];` to use system-wide paths only.

```nix
modules = [
  ./configuration.nix
  inputs.foss-plugins.nixosModules.default
  {
    programs.foss-plugins = {
      enable = true;
      packages = [ "amsynth" "modal-synth" "reevr" "toneshifteq" ];
      linkUsers = [ "your-user" ];
    };
  }
];
```

Your `outputs` function must bind `inputs`, for example
`outputs = inputs@{ nixpkgs, ... }: { ... };`.

**3. Build and inspect, then activate when ready:**

```sh
# From your NixOS configuration repository; replace your-host.
nixos-rebuild build --flake .#your-host
# After reviewing the build and saving your projects:
sudo nixos-rebuild switch --flake .#your-host
```

Open your DAW and rescan only the formats it supports. The module adds
selected packages system-wide and optionally creates managed VST3, LV2
and CLAP links for explicitly named users. It does not replace your DAW,
existing unmanaged plugin installations or personal presets.

[Full setup, conditional packages, safe linking and rollback →](docs/nixos-daw-setup.md)

## Choose your plugins

Start with a few instruments and effects that suit your music. The
[plugin guide](docs/release/PLUGIN-GUIDE.md) describes the complete selection, including
the individual Downspout products and separate expansion candidates.

| Package selector | What it brings to your music |
| --- | --- |
| `amsynth` | Classic subtractive synthesis: shape basses, leads and pads with oscillators, filters and envelopes. |
| `audio-restoration-vst` | Restore vinyl recordings and reduce unwanted noise; CPU-default, with optional independently supplied models. |
| `downspout` | A suite of 40 MIDI, instrument and effect tools for algorithmic composition, rhythm, harmony and sound experimentation. |
| `instawidth` | Shape stereo width and placement in a mix. |
| `modal-synth` | Resonant physical-model-style tones, from struck and percussive textures to evolving pitched sounds. |
| `peakeater` | Waveshaping clipping for controlled peaks, saturation and creative distortion. |
| `reevr` | Reverb for adding space, depth and atmosphere to instruments or a mix. |
| `ripplerx` | Physical modelling synthesis for plucked, struck and resonant textures. |
| `setekh` | Distortion for colouring instruments, drums and sound-design layers. |
| `space-dust-synthesizer` | Polyphonic synthesis for expressive leads, layered pads and evolving timbres. |
| `squelchbox` | Acid-style bass synthesis and sequencing for electronic grooves. |
| `sub-orbit` | Control low-band stereo width and sidechain ducking to give the bass and kick space. |
| `toneshifteq` | Twelve-band EQ for recording and mixing, with spectrum analysis and impulse-response matching. |
| `ultramaster-kr106` | Juno-inspired subtractive synthesis for warm chords, basses and retro electronic textures. |
| `vaporizer2` | Deep wavetable synthesis and modulation for animated, layered sounds. |
| `wolf-shaper` | Draw and shape waveshaping curves for custom saturation and distortion. |

Two additional selections are separate opt-ins: **NeuralNote** converts
audio into MIDI and requires an independently authorised exact local model,
while **ToneShift EQ 2** is an independent experimental EQ with different
identities. [Formats, exact versions and requirements](docs/release/PLUGIN-GUIDE.md).

Explore the [additional native product catalogue](docs/release/day-zero/README.md), including
43 native product targets, and [stock local-source recipes](pkgs/stock-expansion/README.md).
These require individually supplied, reviewed inputs and are not the
standard module's automatic package list. The wider [discovery catalogue](docs/audio-catalog.md)
is a reference for other projects, not an installation list.

## Check compatibility before installing

Try the compatibility app directly from the release branch to inspect
available selectors and recipe/format eligibility:

```sh
nix run github:jee-mj/foss-plugins/v1.0.0#compatibility -- --list
nix run github:jee-mj/foss-plugins/v1.0.0#compatibility -- --selector instawidth --format vst3
```

This is a read-only compatibility report, not a plugin audition. It does
not build or launch the plugin, change your DAW paths or validate sound,
editor behavior or saved-project recall. Nix may realise the reporting
app's own interpreter and metadata. For a musical compatibility check,
use the appropriate exact output in a separate test project, try the
functions you need, then save, close and reopen it.

[Compatibility and formats](docs/release/COMPATIBILITY.md) ·
[Verification and limitations](docs/release/VERIFICATION.md)

## Individual packages without the module

You can also build an individual package from the release branch without
installing it system-wide:

```sh
nix eval --json github:jee-mj/foss-plugins/v1.0.0#packages.x86_64-linux --apply builtins.attrNames
nix build --no-update-lock-file --no-link --print-out-paths github:jee-mj/foss-plugins/v1.0.0#amsynth
```

`--no-link` leaves the output in the Nix store without creating a result
symlink or changing your plugin search paths. Inspect the actual format
directories and keep any output you rely on through an appropriate
persistent reference. See the [linking guide](docs/linking.md).

## Before you install

- Save projects and back up presets. Two builds can share a plugin ID;
  do not scan both variants if they conflict.
- Check platform, format and version. Windows-format loading through
  Wine on Linux is not native Windows testing; [Windows source compilation](docs/release/WINDOWS-SOURCE.md)
  is a separate gated interface.
- Review extra inputs and licences. An unfree setting does not authorise
  acquisition or distribution of a model, sound bank, firmware or artwork.
  [Before you install](docs/before-you-install.md) explains the practical
  checks and their limits.

Keep your flake lock pinned, and review affected outputs when updating the
stable baseline. Source recipes do not guarantee byte-identical builds
between different systems or permission to redistribute binaries.

[Package inventory](docs/release/INVENTORY.md) ·
[Dependency map](docs/release/DEPENDENCIES.md) ·
[Notices and asset origins](docs/release/NOTICE-LEDGER.md) ·
[Release and update checklist](docs/release/CHECKLIST.md)

The [GPL-3.0-or-later licence of this repository](LICENSE) does not
relicense upstream plugins, presets, artwork, sound banks or dependencies.

## Support

If you find this project useful, you can [support its maintenance on Ko-fi](https://ko-fi.com/jeemj).
