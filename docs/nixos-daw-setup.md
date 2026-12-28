# Set up FOSS-Plugins in a NixOS music-production flake

[Back to the README](../README.md) · [Plugin guide](release/PLUGIN-GUIDE.md) ·
[Before you install](before-you-install.md)

FOSS-Plugins selects native virtual instruments and effects for a NixOS digital
audio workstation. It does not install or configure a DAW, audio server,
audio interface or MIDI controller. Keep your existing music-production
setup and select only the tools you want.

The reviewed baseline is x86-64 Linux, NixOS 26.11 stable. An existing
consumer flake should use the same stable package set for this build scope.
The module uses the consumer's `pkgs`; `follows` aligns the FOSS-Plugins input's
Nixpkgs with your own. A different Nixpkgs revision can produce different
outputs; it is not automatically qualified.

## 1. Add the flake input and module

In an existing NixOS flake, merge these definitions into your real
`inputs`, `outputs` and host module list. Do not replace your configuration,
hardware settings or existing account definitions with this example.

A complete minimal flake structure (assuming `configuration.nix` already
defines the existing host and normal account):

```nix
{
  description = "My NixOS music workstation";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.11";
    foss-plugins.url = "github:jee-mj/foss-plugins/v1.0.0";
    foss-plugins.inputs.nixpkgs.follows = "nixpkgs";
  };

  outputs = inputs@{ nixpkgs, ... }: {
    nixosConfigurations.your-host = nixpkgs.lib.nixosSystem {
      system = "x86_64-linux";
      modules = [
        ./configuration.nix
        inputs.foss-plugins.nixosModules.default
        {
          programs.foss-plugins = {
            enable = true;
            packages = [
              "amsynth"
              "modal-synth"
              "reevr"
              "toneshifteq"
            ];
            unfreePackages = [ ];
            linkUsers = [ "your-user" ];
            cleanupUsers = [ ];
          };
        }
      ];
    };
  };
}
```

Replace `your-host` with your actual flake host attribute and
`your-user` with an existing normal NixOS account. The module supports
explicit named normal accounts with real, owned homes directly under
`/home`. If your DAW already scans system paths, leave `linkUsers = [ ];`.
No account is selected or created automatically.

Review the evaluated actual exports before adding more plugins. A
catalogue product or expansion candidate may not be a module selector.

## 2. Keep the source selection pinned

Use the `v1.0.0` release branch in your input URL. The `main` branch
initially matches this release; use release branches rather than an
unqualified default branch for installation. For a new input, Nix may
resolve its pinned sources and update the consumer's lock. Review and retain the resulting `flake.lock` alongside
the configuration. Do not update unrelated inputs just to add FOSS-Plugins.
This repository follows 26.11 stable; later stable-channel updates should
be tested against the affected package and format selections.

```sh
# Run from the Git root of your NixOS configuration.
nix flake lock
nixos-rebuild build --flake .#your-host --no-update-lock-file
```

A successful build is a package/system build check, not DAW acceptance.
If a package is held or a required input is unavailable, stop and review
its stated requirements; do not substitute an unrelated archive or model.

## 3. Activate only after reviewing the build

Save your work, back up presets and close production sessions before
changing the plugin selection.

```sh
sudo nixos-rebuild switch --flake .#your-host --no-update-lock-file
```

Open the DAW you normally use and review its plugin search settings.
With `linkUsers` explicitly selected, the module links supported bundles
into the account's `~/.vst3`, `~/.lv2` and `~/.clap` directories.
Standalone applications, VST2 and DSSI do not gain these managed links.
The system-wide installation may still be visible through your host's
other scan paths. Avoid duplicate versions sharing the same plugin ID.

Open a separate test project first. Try controls, sound/MIDI,
automation, bypass and the interface, then save, close and reload to
check recall. See [compatibility](release/COMPATIBILITY.md) and
[verification](release/VERIFICATION.md).

## 4. Conditional and experimental selections

For the checkout-based commands below, use the release branch:

```sh
git clone --branch v1.0.0 https://github.com/jee-mj/foss-plugins.git
cd foss-plugins
```

Standard `packages` accept only the supported standard selectors.
A conditional `unfreePackages` selection additionally requires
`nixpkgs.config.allowUnfree = true` in your consumer NixOS configuration.

For example, NeuralNote is an independently authorised model-dependent
selection:

```nix
{
  nixpkgs.config.allowUnfree = true;
  programs.foss-plugins.unfreePackages = [ "neuralnote" ];
}
```

Do not add this until the recipe's exact authorised local
`features_model.ort` requirement is satisfied. It is not included or
downloaded automatically. The unfree flag does not authorise a model
or override an independent source/rights hold.

ToneShift EQ 2 is a separate experimental flake package, not a standard
module selector:

```sh
# From the v1.0.0 checkout; build, do not install.
FOSS_PLUGINS_TONESHIFTEQ2=1 nix build --impure --no-link .#toneshifteq2
```

EQ 2 uses different identities. Keep EQ 1.3 for existing projects.

The [additional native product catalogue](release/day-zero/README.md) and
[stock local-source recipes](../pkgs/stock-expansion/README.md) require
explicit, independently authorised inputs and selection gates; they do
not become standard module options by turning unfree on.
Windows-format source compilation has its own
[separate interface](release/WINDOWS-SOURCE.md).

## 5. Linking, presets and rollback

The module never takes over an existing unmanaged file or link. If a
destination already exists, including an unmanaged symlink pointing to
the desired output, review the conflict and keep the original projects
and presets intact. Do not delete a complete plugin directory to make a
new scan work.

The factory-preset configuration is an explicit separate option:

- `programs.foss-plugins.plugins.<selector>.overridePresetsFolder.enable`:
  defaults to `false`.
- `programs.foss-plugins.plugins.<selector>.overridePresetsFolder.path`:
  defaults to `~/.cache/jee-mj/foss-plugins/<selector>/`.
- `presetUsers` and `presetCleanupUsers`: separately explicit accounts.

Unsupported adapters refuse rather than replacing another preset
folder. The currently exposed standard module does not register an
automatic factory preset adapter. Keep author-created presets and
persistent saves outside an evictable cache.

To stop module-managed linking for a normal user, keep the module enabled,
move the name from `linkUsers` to `cleanupUsers`, and apply that selection
before removing the name or disabling the module. Dropping a package
removes only its managed links. Disabling the module is not automatic
cleanup; it also does not restore original plugin state.

For rollback, reapply a previous reviewed selection with explicit targets
and retain required package outputs. Back up project/preset data
separately, because a NixOS rollback does not roll back user session data.
Review the detailed [linking and rollback guide](linking.md).

## Build a package without installing the module

From the `v1.0.0` release branch:

```sh
nix eval --json github:jee-mj/foss-plugins/v1.0.0#packages.x86_64-linux --apply builtins.attrNames
nix build --no-update-lock-file --no-link --print-out-paths github:jee-mj/foss-plugins/v1.0.0#amsynth
```

This realises the chosen package output, not a host installation. Inspect
the actual plugin format directories and retain any outputs you depend on.
A direct conditional selector additionally uses
`NIXPKGS_ALLOW_UNFREE=1` with `--impure`, subject to the independent manual
input/rights gates described above.

For explicit compatibility investigation:

```sh
nix run github:jee-mj/foss-plugins/v1.0.0#compatibility -- --list
nix run github:jee-mj/foss-plugins/v1.0.0#compatibility -- --selector instawidth --format vst3
```

The app reports recipe and format eligibility without building or running
a plugin. Its own interpreter/metadata may need to be realised by Nix.
It is not a replacement for a controlled live test in your actual DAW.
