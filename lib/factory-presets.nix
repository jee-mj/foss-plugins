# Pure inventory and policy constructors. No directory enumeration or input imports.
{ lib }:
let
  fail = message: throw "foss-plugins presets: ${message}";
  check = condition: message: value: if condition then value else fail message;
  plain = s: builtins.isString s && !builtins.hasContext s;
  matches = pattern: s: plain s && builtins.match pattern s != null;
  productName = matches "[a-z][a-z0-9-]{0,63}";
  digest = matches "[0-9a-f]{64}";
  fingerprint = value: builtins.hashString "sha256" (builtins.toJSON value);
  fields = names: value: builtins.isAttrs value && builtins.attrNames value == lib.sort builtins.lessThan names;
  parts = lib.splitString "/";
  component = s: matches "[a-zA-Z0-9_+.'(), -]+" s && builtins.stringLength s <= 255
    && !(lib.hasPrefix "." s || lib.hasPrefix " " s || lib.hasSuffix " " s || lib.hasSuffix "." s);
  relative = s: plain s && builtins.stringLength s <= 1024 && builtins.length (parts s) <= 16
    && builtins.all component (parts s);
  validFile = f: fields [ "path" "kind" "size" "sha256" "notice" ] f
    && relative f.path && builtins.elem f.kind [ "bank" "preset" "template" ]
    && builtins.isInt f.size && f.size > 0 && f.size <= 67108864
    && digest f.sha256 && relative f.notice;

  # The stable identity is (product, publisher-relative path). Reject both
  # directory aliases and leaf/ancestor conflicts, not just duplicate leaves.
  uniqueTree = paths:
    let
      parents = lib.unique (lib.concatMap (path:
        map (n: lib.concatStringsSep "/" (lib.take n (parts path)))
          (lib.range 1 (builtins.length (parts path) - 1))) paths);
    in lib.allUnique (map lib.toLower (paths ++ parents));

  validate = m:
    check (fields [ "schema" "product" "selector" "formats" "root" "files" ] m
      && m.schema == 1 && builtins.isInt m.schema && productName m.product && productName m.selector
      && relative m.root && builtins.isList m.formats && m.formats != [ ] && lib.allUnique m.formats
      && builtins.all (f: builtins.elem f [ "LV2" "VST3" "CLAP" "Standalone" ]) m.formats
      && builtins.isList m.files && m.files != [ ] && builtins.length m.files <= 1024
      && builtins.all validFile m.files && uniqueTree (map (f: f.path) m.files))
      "invalid or ambiguous factory manifest" m;

  scanRoot = s: builtins.match "(.*[.])?(vst|vst3|lv2|clap|ladspa|dssi)" (lib.toLower s) != null;
  destination = home: path:
    let
      prefix = if lib.hasPrefix "~/" path then "~/" else "${home}/";
      rest = lib.removeSuffix "/" (lib.removePrefix prefix path);
      subdir = lib.removePrefix ".cache/" rest;
    in check (plain path && lib.hasPrefix prefix path && relative subdir
      && builtins.all (s: !(scanRoot s)) (parts subdir))
      "expected a safe subdirectory of the declared home" rest;

  # adapters is a private source-reviewed selector + exact manifest digest
  # table, NOT a config option. A package passthru alone never authorizes it.
  plans = { plugins, adapters, selected, packages, accounts, validTarget }:
    let
      requested = lib.filterAttrs (_: p: p.overridePresetsFolder.enable || p.presetCleanupUsers != [ ]) plugins;
      targets = p: lib.optionals p.overridePresetsFolder.enable p.presetUsers ++ p.presetCleanupUsers;
      validRequest = product: p:
        let enabled = p.overridePresetsFolder.enable;
        in check (productName product && adapters ? ${product}) "unsupported preset adapter: ${product}"
          (check (!enabled || (p.presetUsers != [ ] && builtins.elem adapters.${product}.selector selected))
            "select the adapter package and explicit presetUsers"
            (check (lib.allUnique (p.presetUsers ++ p.presetCleanupUsers))
              "duplicate or overlapping preset users" true));
      uniqueAccount = name:
        let user = accounts.${name};
        in validTarget name && builtins.all (other: other == name || (
          lib.toLower accounts.${other}.home != lib.toLower user.home
          && (user.uid == null || accounts.${other}.uid != user.uid)
        )) (builtins.attrNames accounts);
      binding = user: product: p:
        let
          adapter = adapters.${product};
          package = packages.${adapter.selector};
          manifest = validate (package.factoryPresets.${product} or (fail "missing factory manifest"));
          data = { inherit manifest; output = toString package; inherit (p.overridePresetsFolder) path; };
        in check (manifest.product == product && manifest.selector == adapter.selector
          && fingerprint manifest == adapter.sha256
          && builtins.match "/nix/store/[0-9a-df-np-sv-z]{32}-[a-zA-Z0-9+._?=-]+" data.output != null)
          "unreviewed preset inventory or invalid store output"
          (data // { generation = fingerprint { inherit user product data; }; });
      forUser = name:
        let
          user = { inherit name; inherit (accounts.${name}) home uid group; };
          installs = lib.filterAttrs (_: p: p.overridePresetsFolder.enable && builtins.elem name p.presetUsers) requested;
          cleanup = builtins.attrNames (lib.filterAttrs (_: p: builtins.elem name p.presetCleanupUsers) requested);
          roots = lib.mapAttrsToList (_: p: destination user.home p.overridePresetsFolder.path) installs;
          bindings = lib.mapAttrs (binding user) installs;
        in check (uniqueAccount name) "require an unambiguous declared normal account"
          (check (uniqueTree roots) "overlapping or ambiguous preset roots"
            { schema = 1; inherit user bindings cleanup; });
      result = lib.genAttrs (lib.unique (lib.concatMap targets (builtins.attrValues requested))) forUser;
    in builtins.deepSeq (lib.mapAttrsToList validRequest requested) (builtins.deepSeq result result);
in
{
  inherit productName validate fingerprint plans;
}
