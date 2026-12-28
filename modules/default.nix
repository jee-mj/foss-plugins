{ packageSetFor }:
{ config, lib, pkgs, ... }:

let
  cfg = config.programs."foss-plugins";
  packageSet = packageSetFor pkgs;
  selected = cfg.packages ++ cfg.unfreePackages;
  providers = [
    [ "intersect" "intersect-cuda12" "intersect-migraphx" ]
    [ "audio-restoration-vst" "audio-restoration-vst-cuda" ]
  ];

  # Reject conflicting selectors before evaluating either provider closure.
  validSelection =
    assert lib.assertMsg (lib.allUnique selected)
      "foss-plugins: duplicate package selection";
    assert lib.assertMsg (builtins.all (group:
      builtins.length (lib.intersectLists group selected) <= 1
    ) providers) "foss-plugins: choose only one provider per product";
    assert lib.assertMsg (cfg.unfreePackages == [ ] || (config.nixpkgs.config.allowUnfree or false))
      "foss-plugins: conditional package selection also requires nixpkgs.config.allowUnfree = true";
    true;
  installedPackages =
    assert validSelection;
    map (name: packageSet.freePackages.${name}) cfg.packages
    ++ map (name: packageSet.unfreePackages.${name}) cfg.unfreePackages;

  targets = cfg.linkUsers ++ cfg.cleanupUsers;
  accountName = "[a-zA-Z_][a-zA-Z0-9_.-]*";
  validTarget = name:
    let user = config.users.users.${name} or null;
    in user != null && name != "root" && user.name == name
      && user.isNormalUser && !user.isSystemUser
      && (user.uid == null || (user.uid >= 1000 && user.uid != 65534))
      && user.group != "root" && builtins.match accountName user.group != null
      && builtins.isString user.home && builtins.match "/home/${accountName}" user.home != null;

  factory = import ../lib/factory-presets.nix { inherit lib; };
  presetPlans = assert validSelection; factory.plans {
    inherit validTarget;
    inherit (cfg) plugins;
    accounts = config.users.users;
    selected = cfg.packages;
    packages = packageSet.freePackages;
    # Intentionally empty until recipe, rights AND runtime review. Never
    # infer support from package selection, extension or passthru presence.
    adapters = { };
  };
  policies = lib.mapAttrs (name: plan:
    pkgs.writeText "foss-presets-${name}.json" (builtins.toJSON plan)
  ) presetPlans;
  linkPresets = name: policy:
    let user = config.users.users.${name};
    in lib.escapeShellArgs [
      "${lib.getBin pkgs.util-linux}/bin/setpriv"
      "--no-new-privs" "--clear-groups" "--reset-env"
      "--reuid=${name}" "--regid=${user.group}"
      "${pkgs.python3}/bin/python3" "-I" "-B" "${./link-presets.py}"
      "nixos" name (toString policy)
    ];

  linkUser = name:
    let user = config.users.users.${name};
    in lib.escapeShellArgs ([
      "${lib.getBin pkgs.util-linux}/bin/setpriv"
      "--no-new-privs" "--clear-groups" "--reset-env"
      "--reuid=${name}" "--regid=${user.group}"
      "${pkgs.python3}/bin/python3" "-I" "-B" "${./link-plugins.py}"
      "nixos" name user.home
    ] ++ (if builtins.elem name cfg.cleanupUsers || installedPackages == [ ]
          then [ "--cleanup" ] else map toString installedPackages));
in
{
  options.programs."foss-plugins" = {
    enable = lib.mkEnableOption "FOSS audio plugin packages";

    plugins = lib.mkOption {
      default = { };
      description = ''
        Per-product preset settings. No adapters are enabled by package or
        bundle selection. Unsupported requests fail before activation.
      '';
      apply = plugins:
        assert lib.assertMsg (builtins.all factory.productName (builtins.attrNames plugins))
          "foss-plugins: invalid preset product name";
        plugins;
      type = lib.types.attrsOf (lib.types.submodule ({ name, ... }: {
        options = {
          overridePresetsFolder = {
            enable = lib.mkEnableOption "the reviewed factory preset folder adapter";
            path = lib.mkOption {
              type = lib.types.addCheck lib.types.str (s: !builtins.hasContext s);
              default = "~/.cache/jee-mj/foss-plugins/${name}/";
              defaultText = lib.literalExpression ''"~/.cache/jee-mj/foss-plugins/<plugin_Name>/"'';
              description = ''
                Literal ~/ path or absolute private subdirectory of the target
                home. The default cache is evictable; keep persistent saves
                outside it. Existing user files are never migrated.
              '';
            };
          };
          presetUsers = lib.mkOption {
            type = lib.types.listOf (lib.types.strMatching accountName);
            default = [ ];
            description = "Explicit normal accounts for this adapter, independent of linkUsers.";
          };
          presetCleanupUsers = lib.mkOption {
            type = lib.types.listOf (lib.types.strMatching accountName);
            default = [ ];
            description = "Explicit retirement audits only; live links require manual review, not deletion.";
          };
        };
      }));
    };

    packages = lib.mkOption {
      type = lib.types.listOf (lib.types.enum packageSet.freePackageNames);
      default = [ ];
      description = "Free plugin package names to install.";
    };

    unfreePackages = lib.mkOption {
      type = lib.types.listOf (lib.types.enum packageSet.unfreePackageNames);
      default = [ ];
      description = "Explicit conditional selections with separately authorised local inputs; does not grant rights or consent to external services.";
    };

    linkUsers = lib.mkOption {
      type = lib.types.listOf (lib.types.strMatching accountName);
      default = [ ];
      description = ''
        Normal users to receive links to the selected VST3, LV2 and CLAP bundles.
        Homes must be real, user-owned directories directly under /home.
        An empty package selection removes previously managed links for these users.
      '';
    };

    cleanupUsers = lib.mkOption {
      type = lib.types.listOf (lib.types.strMatching accountName);
      default = [ ];
      description = ''
        Remove only module-managed links for these normal users. Move users here
        from linkUsers before dropping them or disabling the module.
      '';
    };
  };

  config = lib.mkIf cfg.enable {
    environment.systemPackages = builtins.seq presetPlans installedPackages;

    # Only installed bindings have a current system policy. Revocation does
    # not depend on activating a cleanup command or reading an absent home.
    environment.etc = lib.mapAttrs' (name: policy:
      lib.nameValuePair "foss-plugins/presets/${name}.json" { source = policy; }
    ) (lib.filterAttrs (name: _: presetPlans.${name}.bindings != { }) policies);

    system.activationScripts.fossPluginPresets = lib.mkIf (presetPlans != { }) {
      deps = [ "users" "etc" ];
      text = lib.concatStringsSep "\n" (lib.mapAttrsToList linkPresets policies);
    };

    system.activationScripts.fossPlugins = lib.mkIf (targets != [ ]) {
      deps = [ "users" ];
      text =
        assert lib.assertMsg (builtins.all validTarget targets)
          "foss-plugins: require named normal users with safe homes and primary groups";
        assert lib.assertMsg (lib.allUnique (map (name: config.users.users.${name}.home) targets))
          "foss-plugins: duplicate user, shared home or overlapping link/cleanup targets";
        lib.concatMapStringsSep "\n" linkUser targets;
    };
  };
}
