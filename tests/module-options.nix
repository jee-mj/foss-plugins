{ lib, python3, runCommand, system, nixosSystem, fossPluginsModule }:

let
  homeFor = name: "/home/${name}";
  evalModule = settings: evalWithUnfree false settings;
  evalWithUnfree = allowUnfree: settings:
    (nixosSystem {
      inherit system;
      modules = [
        fossPluginsModule
        {
          system.stateVersion = "26.11";
          nixpkgs.config.allowUnfree = allowUnfree;
          users.users = {
            alice.isNormalUser = true;
            bob = { isNormalUser = true; home = homeFor "custom"; };
            other.isNormalUser = true;
            shared = { isNormalUser = true; home = homeFor "alice"; };
            service = { isSystemUser = true; group = "users"; home = homeFor "service"; };
            protected = { isNormalUser = true; home = "/etc"; };
          };
          programs."foss-plugins" = settings;
        }
      ];
    }).config;

  forceSystemPackages = config:
    builtins.all (package: builtins.seq package true) config.environment.systemPackages;

  defaults = evalModule { };
  packagesOnly = evalModule {
    enable = true;
    packages = [ "amsynth" ];
  };
  conditional = [ "neuralnote" ];
  rejectsPackages = selection: !(builtins.tryEval (forceSystemPackages
    (evalModule ({ enable = true; } // selection)))).success;
  invalidSelections = [
    { packages = [ "not-a-plugin" ]; }
    { packages = [ "downspout" "downspout" ]; }
    { packages = [ "cavey" ]; }
    { unfreePackages = [ "cavey" ]; }
    { packages = [ "gunk" ]; }
    { unfreePackages = [ "amsynth" ]; }
    { unfreePackages = [ "humus" ]; }
    { packages = [ "toneshifteq2" ]; }
    { packages = [ "intersect" ]; unfreePackages = [ "intersect-cuda12" ]; }
    { packages = [ "intersect" ]; unfreePackages = [ "intersect-migraphx" ]; }
    { unfreePackages = [ "intersect-cuda12" "intersect-migraphx" ]; }
    { packages = [ "audio-restoration-vst" ]; unfreePackages = [ "audio-restoration-vst-cuda" ]; }
  ];

  script = settings: (evalModule ({ enable = true; } // settings)).system.activationScripts.fossPlugins;
  linked = script {
    packages = [ "downspout" ];
    linkUsers = [ "alice" ];
    cleanupUsers = [ "bob" ];
  };
  rejectsUsers = settings: !(builtins.tryEval (script settings).text).success;

  # Generic options are visible; neither a package nor a bundle user opts
  # anyone into an adapter. Not even a reviewed-looking passthru is a gate.
  pluginNames = [ "amsynth" "space-dust-synthesizer" "downspout-drumgen" "vaporizer2" "unknown" ];
  off = evalModule {
    enable = true;
    packages = [ "downspout" ];
    linkUsers = [ "bob" ];
    plugins = lib.genAttrs pluginNames (_: { });
  };
  inert = config: !(config.system.activationScripts ? fossPluginPresets)
    && !(builtins.any (lib.hasPrefix "foss-plugins/presets/") (builtins.attrNames config.environment.etc));
  badType = config: !(builtins.tryEval (builtins.deepSeq
    (evalModule { plugins.fixture = config; }).programs.foss-plugins.plugins true)).success;

  # Exercise positive policy construction only on a synthetic inventory.
  # No adapter injection point is exported by the NixOS module.
  factory = import ../lib/factory-presets.nix { inherit lib; };
  leaf = {
    path = "Kit/A's.bank";
    kind = "bank";
    size = 1;
    sha256 = builtins.hashString "sha256" "x";
    notice = "LICENSE";
  };
  inventory = {
    schema = 1;
    product = "fixture";
    selector = "suite";
    formats = [ "LV2" "Standalone" ];
    root = "share/fixture/banks";
    files = [ leaf ];
  };
  invalid = value: !(builtins.tryEval (builtins.deepSeq value true)).success;
  account = home: uid: { inherit home uid; group = "users"; };
  accounts = { alice = account (homeFor "alice") 1001; bob = account (homeFor "custom") null; };
  opts = {
    overridePresetsFolder = { enable = true; path = "~/.cache/jee-mj/foss-plugins/fixture/"; };
    presetUsers = [ "alice" "bob" ];
    presetCleanupUsers = [ ];
  };
  inputs = {
    inherit accounts;
    validTarget = name: accounts ? ${name};
    adapters.fixture = { inherit (inventory) selector; sha256 = factory.fingerprint inventory; };
    selected = [ "suite" ];
    packages.suite = {
      outPath = "${builtins.storeDir}/${lib.concatStrings (lib.replicate 32 "0")}-suite";
      factoryPresets.fixture = inventory;
    };
    plugins.fixture = opts;
  };
  plan = delta: factory.plans (inputs // delta);
  both = plan { };
  single = delta: plan { plugins.fixture = opts // delta; };
  custom = single {
    presetUsers = [ "bob" ];
    presetCleanupUsers = [ "alice" ];
    overridePresetsFolder = { enable = true; path = "${homeFor "custom"}/Audio/Preset Banks/"; };
  };
in
assert !defaults.programs."foss-plugins".enable;
assert builtins.all (key: defaults.programs."foss-plugins".${key} == [ ])
  [ "packages" "unfreePackages" "linkUsers" "cleanupUsers" ];
assert !(defaults.system.activationScripts ? fossPlugins);
assert !((evalModule { linkUsers = [ "alice" ]; }).system.activationScripts ? fossPlugins);
assert forceSystemPackages packagesOnly && !(packagesOnly.system.activationScripts ? fossPlugins);
assert (evalWithUnfree true { enable = true; unfreePackages = conditional; })
  .programs."foss-plugins".unfreePackages == conditional;
assert builtins.all rejectsPackages invalidSelections;
assert rejectsPackages { unfreePackages = [ "gunk" ]; };
assert rejectsPackages { unfreePackages = [ "neuralnote" ]; };
assert linked.deps == [ "users" ] && !linked.supportsDryActivation;
assert builtins.length (lib.splitString "\n" linked.text) == 2;
assert builtins.all (part: lib.hasInfix part linked.text) [
  "/bin/setpriv --no-new-privs --clear-groups" "--reuid=alice" "--reuid=bob"
  "link-plugins.py nixos alice ${homeFor "alice"} " "-downspout-0.16.2"
  "link-plugins.py nixos bob ${homeFor "custom"} --cleanup"
];
assert builtins.all (part: !(lib.hasInfix part linked.text)) [ "other" "/home/*" "ln -sf" ];
assert lib.hasSuffix "--cleanup" (script { linkUsers = [ "alice" ]; }).text;
assert builtins.all (user: rejectsUsers { linkUsers = [ user ]; })
  [ "root" "missing" "service" "protected" "../alice" ];
assert rejectsUsers { linkUsers = [ "alice" "shared" ]; };
assert rejectsUsers { linkUsers = [ "alice" ]; cleanupUsers = [ "alice" ]; };
assert defaults.programs.foss-plugins.plugins == { };
assert builtins.all inert [ defaults packagesOnly off
  (evalModule { enable = true; plugins.fixture.presetUsers = [ "alice" ]; })
  (evalModule { plugins.fixture.overridePresetsFolder.enable = true; })
];
assert builtins.all (name:
  let p = off.programs.foss-plugins.plugins.${name};
  in !p.overridePresetsFolder.enable && p.presetUsers == [ ] && p.presetCleanupUsers == [ ]
    && p.overridePresetsFolder.path == "~/.cache/jee-mj/foss-plugins/${name}/"
    && rejectsPackages {
      packages = [ "amsynth" "downspout" "space-dust-synthesizer" "vaporizer2" ];
      plugins.${name} = opts // { presetUsers = [ "bob" ]; };
    }) pluginNames;
assert rejectsPackages { plugins.downspout-drumgen.presetCleanupUsers = [ "bob" ]; };
assert rejectsPackages { plugins."../unsafe" = { }; };
assert builtins.all badType [
  { overridePresetsFolder.enable = "true"; }
  { overridePresetsFolder.path = true; }
  { overridePresetsFolder.path = ./module-options.nix; }
  { presetUsers = "bob"; }
];
assert both.alice.bindings.fixture.path == opts.overridePresetsFolder.path;
assert both.alice.bindings.fixture.generation != both.bob.bindings.fixture.generation;
assert both.bob.bindings.fixture.output == inputs.packages.suite.outPath;
assert custom.alice.cleanup == [ "fixture" ] && custom.alice.bindings == { };
assert custom.bob.bindings.fixture.path == "${homeFor "custom"}/Audio/Preset Banks/";
assert (plan { plugins = { }; packages = abort "forced package"; }) == { };
assert invalid (plan { adapters = { }; packages = abort "forced package"; });
assert invalid (plan { selected = [ ]; packages = abort "forced package"; });
assert invalid (plan { accounts = accounts // { shared = accounts.alice; }; });
assert invalid (plan { packages.suite = inputs.packages.suite // { outPath = "/not/store"; }; });
assert invalid (plan { packages.suite.factoryPresets.fixture = inventory // { root = "another"; }; });
assert invalid (plan { plugins = inputs.plugins // { extra = opts; }; adapters = inputs.adapters // {
  extra = inputs.adapters.fixture; }; });
assert builtins.all (delta: invalid (single delta)) [
  { presetUsers = [ ]; } { presetUsers = [ "root" ]; } { presetUsers = [ "alice" "alice" ]; }
  { presetCleanupUsers = [ "bob" ]; }
];
assert builtins.all (path: invalid (single { overridePresetsFolder = { enable = true; inherit path; }; }))
  [ "~" "~other/audio" "~/../dir" "~/a//x" "~/x/./a" "~/a$HOME" "~/.vst3/x" "/etc/x" "${homeFor "alice"}/x" ];
assert builtins.all (files: invalid (factory.validate (inventory // { inherit files; }))) [
  [ ] [ leaf leaf ] [ leaf (leaf // { path = "kit/B.bank"; }) ] [ leaf (leaf // { path = "Kit"; }) ]
  [ (leaf // { path = "../file"; }) ] [ (leaf // { path = "*.bank"; }) ] [ (leaf // { kind = "skin"; }) ]
  [ (leaf // { size = 0; }) ] [ (leaf // { sha256 = "bad"; }) ] [ (leaf // { notice = ""; }) ]
];
runCommand "foss-plugins-module-options" { nativeBuildInputs = [ python3 ]; } ''
  mkdir modules tests
  cp ${../modules/link-plugins.py} modules/link-plugins.py
  cp ${../link-plugins.sh} link-plugins.sh
  cp ${./test_link_plugins.py} tests/test_link_plugins.py
  python3 -I -B tests/test_link_plugins.py
  touch "$out"
''
