{
  description = "Source-only x86_64-linux Nix audio recipes; Windows comparisons and redistribution on hold";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.11";

  inputs.juce7 = {
    url = "github:juce-framework/JUCE/7.0.15-security";
    flake = false;
  };

  inputs.juce8 = {
    url = "github:juce-framework/JUCE/8.0.18-security";
    flake = false;
  };

  outputs =
    { self, nixpkgs, juce7, juce8 }:
    let
      supportedSystems = [ "x86_64-linux" ];
      forAllSystems = nixpkgs.lib.genAttrs supportedSystems;
      # Conditional local inputs are explicit choices, never source clearance.
      # Callers opt in via
      # NIXPKGS_ALLOW_UNFREE=1 together with --impure.
      unfreeOptIn = builtins.getEnv "NIXPKGS_ALLOW_UNFREE" == "1";

      toneShiftOptIn = builtins.getEnv "FOSS_PLUGINS_TONESHIFTEQ2" == "1";
      packageSetFor = pkgs: pkgs.callPackage ./pkgs {
        juce7SecuritySource = juce7;
        juce8SecuritySource = juce8;
      };
      exposed = set: set.freePackages
        // nixpkgs.lib.optionalAttrs unfreeOptIn set.unfreePackages
        // nixpkgs.lib.optionalAttrs toneShiftOptIn { inherit (set) toneshifteq2; };
    in
    {
      # Discovery metadata is independent of package availability and unfree opt-in.
      catalog = builtins.fromJSON (builtins.readFile ./catalog/audio-104.json);

      heldPackageNames = forAllSystems (system:
        (packageSetFor (import nixpkgs { inherit system; })).heldPackageNames);

      packages = forAllSystems (
        system:
        let
          pkgs = import nixpkgs { inherit system; };
          packageSet = packageSetFor pkgs;
        in
        exposed packageSet
      );

      # Small read-only report application. Does not depend on any plug-in
      # derivation output; metadata is evaluated as plain strings only.
      apps = forAllSystems (system:
        let
          pkgs = import nixpkgs { inherit system; };
          packageSet = packageSetFor pkgs;
          metadata = pkgs.writeText "foss-plugins-compatibility.json" (builtins.toJSON
            (import ./lib/compatibility-metadata.nix {
              inherit (pkgs) lib;
              inherit packageSet unfreeOptIn toneShiftOptIn;
            }));
          app = pkgs.writeShellScriptBin "foss-plugins-compatibility" ''
            exec ${pkgs.python3}/bin/python3 -I -B ${./scripts/compatibility.py} ${metadata} "$@"
          '';
        in {
          compatibility = {
            type = "app";
            program = "${app}/bin/foss-plugins-compatibility";
            meta.description = "Read-only source-recipe and native plug-in compatibility report";
          };
        });

      overlays.default = final: prev:
        let
          packageSet = packageSetFor final;
        in
        {
          fossPlugins = exposed packageSet;
        };

      nixosModules.default = import ./modules { inherit packageSetFor; };

      checks = forAllSystems (
        system:
        let
          pkgs = import nixpkgs { inherit system; };
          packageSet = packageSetFor pkgs;
          packageMetadata = pkgs.callPackage ./lib/package-metadata.nix { };
          pluginArtifacts = pkgs.callPackage ./lib/plugin-artifacts.nix { };
          moduleConfig =
            (nixpkgs.lib.nixosSystem {
              inherit system;
              modules = [
                self.nixosModules.default
                {
                  system.stateVersion = "26.05";
                }
              ];
            }).config;
        in
        {
          # The report app itself is a tiny interpreter/metadata closure,
          # never a dependency on any plug-in build or runtime input.
          compatibility-app = pkgs.runCommand "foss-plugins-compatibility-check" {
            nativeBuildInputs = [ pkgs.python3 ];
          } ''
            mkdir -p scripts tests
            cp ${./scripts/compatibility.py} scripts/compatibility.py
            cp ${./tests/test_compatibility.py} tests/test_compatibility.py
            python3 -B tests/test_compatibility.py -v
            ${self.apps.${system}.compatibility.program} --list --json > listing.json
            ${self.apps.${system}.compatibility.program} --selector instawidth --format vst3 --json > eligible.json
            if ${self.apps.${system}.compatibility.program} --selector gunk --format vst3 --json > held.json; then
              echo "held recipe was incorrectly accepted" >&2
              exit 1
            fi
            python3 - <<'PY'
            import json
            listing = json.load(open("listing.json"))
            assert listing["dayZeroProductCount"] == 43
            assert listing["dayZeroFormatIdentityCount"] == 52
            assert listing["catalogueEntryCount"] == 104
            stock = [x for x in listing["selectors"] if x["status"] == "stock-local-source-opt-in"]
            assert len(stock) == 8 and not any(x["available"] for x in stock)
            assert json.load(open("eligible.json"))["result"] == "recipe-eligible"
            assert json.load(open("held.json"))["result"] == "not-offered-with-current-selection"
            PY
            touch "$out"
          '';

          # Metadata validation does not build or execute upstream plugins.
          juce-sources = pkgs.callPackage ./tests/juce-sources.nix {
            inherit packageSet juce7 juce8 unfreeOptIn;
          };
          audio-catalog = pkgs.runCommand "foss-plugins-audio-catalog" {
            nativeBuildInputs = [ pkgs.python3 ];
          } ''
            mkdir -p lib tests/fixtures scripts catalog docs
            cp ${./lib/catalog_acceleration.py} lib/catalog_acceleration.py
            cp ${./tests/audio-catalog.py} tests/audio-catalog.py
            cp ${./tests/test_catalog_acceleration.py} tests/test_catalog_acceleration.py
            cp ${./tests/test_render_acceleration_matrix.py} tests/test_render_acceleration_matrix.py
            cp ${./tests/audio-catalog-identities.json} tests/audio-catalog-identities.json
            cp -R ${./tests/fixtures/acceleration} tests/fixtures/acceleration
            cp ${./scripts/merge-acceleration.py} scripts/merge-acceleration.py
            cp ${./scripts/render-acceleration-matrix.py} scripts/render-acceleration-matrix.py
            cp ${./catalog/audio-104.json} catalog/audio-104.json
            cp ${./docs/acceleration-matrix.md} docs/acceleration-matrix.md
            python3 tests/audio-catalog.py --require-assessed
            python3 -m unittest discover -s tests -p 'test_*acceleration*.py' -v
            python3 scripts/render-acceleration-matrix.py --check
            touch "$out"
          '';

          # This laziness preflight establishes a safe MechanOdd public interface
          # before the artifact-helper fixtures and real plugin derivations.
          free-package-set =
            assert packageSet ? freePackageNames;
            assert packageSet ? unfreePackageNames;
            assert !(builtins.elem "mechanodd" packageSet.freePackageNames);
            assert builtins.elem "mechanodd" packageSet.heldPackageNames;
            assert !(builtins.elem "gunk" packageSet.freePackageNames);
            assert builtins.elem "gunk" packageSet.heldPackageNames;
            assert packageSet.unfreePackageNames == [ "neuralnote" ];
            assert !(builtins.elem "neuralnote" packageSet.freePackageNames);
            pkgs.runCommand "foss-plugins-free-package-set" { } ''
              touch "$out"
            '';

          module-default =
            assert moduleConfig.programs."foss-plugins".enable == false;
            pkgs.runCommand "foss-plugins-module-default" { } ''
              touch "$out"
            '';

          package-metadata =
            let
              forceFreePackageAssertions = packages:
                builtins.all (package: builtins.seq package true) (
                  builtins.attrValues (packageMetadata.assertFreePackages packages)
                );

              assertRejected = license:
                !(builtins.tryEval (
                  forceFreePackageAssertions {
                    fixture = { meta.license = license; };
                  }
                )).success;
            in
            assert builtins.length (packageMetadata.normalizeLicenses pkgs.lib.licenses.mit) == 1;
            assert packageMetadata.isFreeLicense pkgs.lib.licenses.mit;
            assert assertRejected pkgs.lib.licenses.unfree;
            assert assertRejected { free = true; };
            assert assertRejected [ pkgs.lib.licenses.mit pkgs.lib.licenses.unfree ];
            assert forceFreePackageAssertions packageSet.freePackages;
            assert !(builtins.elem "mechanodd" packageSet.freePackageNames);
            assert !(builtins.elem "rdpiano" packageSet.freePackageNames);
            pkgs.runCommand "foss-plugins-package-metadata" { } ''
              touch "$out"
            '';

          instawidth = pkgs.callPackage ./tests/instawidth.nix {
            instawidth = packageSet.freePackages.instawidth;
          };

          sub-orbit = pkgs.callPackage ./tests/sub-orbit.nix {
            sub-orbit = packageSet.freePackages.sub-orbit;
          };

          nixpkgs-audio = pkgs.callPackage ./tests/nixpkgs-audio.nix {
            inherit packageSet;
          };

          module-options = pkgs.callPackage ./tests/module-options.nix {
            inherit system;
            nixosSystem = nixpkgs.lib.nixosSystem;
            fossPluginsModule = self.nixosModules.default;
          };

          plugin-artifacts = pkgs.callPackage ./tests/plugin-artifacts.nix {
            inherit pluginArtifacts;
          };

          downspout = pkgs.callPackage ./tests/downspout.nix {
            inherit packageSet;
          };

          toneshifteq = pkgs.callPackage ./tests/toneshifteq.nix {
            inherit packageSet;
          };

          peakeater = pkgs.callPackage ./tests/peakeater.nix {
            peakeater = packageSet.freePackages.peakeater;
          };

          audio-restoration-vst = pkgs.callPackage ./tests/audio-restoration-vst.nix {
            audio-restoration-vst = packageSet.freePackages.audio-restoration-vst;
          };

          audio-restoration-vst-provider = pkgs.callPackage ./tests/audio-restoration-vst-provider.nix {
            audio-restoration-vst = packageSet.freePackages.audio-restoration-vst;
          };
        } // nixpkgs.lib.optionalAttrs (builtins.getEnv "FOSS_PLUGINS_JUCE_CHECKS" == "1")
          (import ./tests/juce-artifacts.nix {
            inherit packageSet unfreeOptIn;
            inherit (pkgs) lib runCommand;
          })
        // nixpkgs.lib.optionalAttrs toneShiftOptIn {
          toneshifteq2 = pkgs.callPackage ./tests/toneshifteq2.nix {
            inherit (packageSet.freePackages) toneshifteq;
            inherit (packageSet) toneshifteq2;
          };
        }
      );
    };
}
