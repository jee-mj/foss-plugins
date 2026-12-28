{ lib, packageSet, unfreeOptIn, toneShiftOptIn }:
let
  # Recipe output formats, not upstream claims from the discovery catalogue.
  # Keep this table aligned with the corresponding install phase and
  # tests/nixpkgs-audio.nix for the three Nixpkgs-derived packages.
  formats = {
    amsynth = [ "lv2" "standalone" ];
    audio-restoration-vst = [ "vst3" ];
    downspout = [ "vst3" ];
    instawidth = [ "vst3" "lv2" ];
    modal-synth = [ "vst3" "standalone" ];
    peakeater = [ "vst3" "lv2" "clap" ];
    reevr = [ "vst3" "lv2" ];
    ripplerx = [ "vst3" "lv2" ];
    setekh = [ "vst3" "lv2" "clap" ];
    space-dust-synthesizer = [ "vst3" "standalone" ];
    squelchbox = [ "vst3" "clap" "standalone" ];
    sub-orbit = [ "vst3" ];
    toneshifteq = [ "vst3" "lv2" "clap" ];
    toneshifteq2 = [ "vst3" "lv2" "clap" ];
    ultramaster-kr106 = [ "vst3" "lv2" "clap" "standalone" ];
    vaporizer2 = [ "vst3" "lv2" "clap" "standalone" ];
    wolf-shaper = [ "vst2" "lv2" "dssi" "standalone" ];
    neuralnote = [ "vst3" "standalone" ];
  };
  versionFor = package:
    let value = package.version or null;
    in assert value == null || (builtins.isString value && !builtins.hasContext value);
      value;
  record = name: status: available: package: {
    inherit name status available;
    version = versionFor package;
    formats = formats.${name};
    platform = "x86_64-linux";
  };
  free = map (name: record name "free-recipe" true packageSet.freePackages.${name})
    packageSet.freePackageNames;
  conditional = map (name:
    (record name "conditional-local-input" unfreeOptIn packageSet.unfreePackages.${name}) // {
      reason = "Explicit unfree opt-in and separately authorised local input required; this report does not check input presence.";
    }) packageSet.unfreePackageNames;
  experimental = [
    ((record "toneshifteq2" "experimental-opt-in" toneShiftOptIn packageSet.toneshifteq2) // {
      reason = "Explicit pre-release experimental selector; separate from the NixOS module.";
    })
  ];
  held = map (name: {
    inherit name;
    status = "held";
    available = false;
    version = null;
    formats = null;
    platform = null;
    reason = "Not a public runnable selector; see the documented source, rights and verification gates.";
  }) packageSet.heldPackageNames;
  expansion = builtins.fromJSON (builtins.readFile ../pkgs/source-candidates/expansion/registry.json);
  candidates = map (p: {
    name = p.id;
    displayName = p.name;
    status = "source-candidate";
    available = false;
    version = null;
    formats = builtins.attrNames p.formats;
    platform = "x86_64-linux";
    reason = "Source candidate only; not admitted as a public runnable selector.";
  }) expansion.products;
  catalogueOnly = map (p: {
    name = p.id;
    displayName = p.name;
    status = "catalogue-only";
    available = false;
    version = null;
    formats = null;
    platform = null;
    reason = p.reason;
  }) expansion.catalogueOnly;
  stockRegistry = builtins.fromJSON (builtins.readFile ../pkgs/stock-expansion/registry.json);
  dayZero = builtins.fromJSON (builtins.readFile ../docs/release/day-zero/qualification-catalogue.json);
  stockPackageAttrs = {
    asd = { clap = "asd4op-clap"; vst3 = "asd4op-vst3"; };
    cz1 = { vst3 = "openam-cz1"; };
    k3 = { vst3 = "openam-k3"; };
    lovelysix = { clap = "lovelysix"; vst3 = "lovelysix"; };
    nl3 = { vst3 = "openam-nl3"; };
    r2 = { vst3 = "openam-r2"; };
    vanguard = { vst3 = "openvanguard"; };
    zeta = { vst3 = "openzeta"; };
  };
  stock = lib.mapAttrsToList (key: p:
    let
      declared = stockPackageAttrs.${key};
      entries = builtins.filter (entry: entry.lane == "stock-original" && entry.product == p.product)
        dayZero.products;
    in assert lib.assertMsg (
      builtins.length entries == 1
      && (builtins.head entries).version == p.version
      && (builtins.head entries).formats == p.formats
      && (builtins.head entries).publicAdmission == false
      && builtins.attrNames declared == lib.sort builtins.lessThan (map (f: f.format) p.formats)
    ) "stock compatibility metadata mismatch";
    {
      name = "stock-${key}";
      displayName = p.product;
      callerProductKey = key;
      packageAttrs = declared;
      aliases = lib.unique (builtins.attrValues declared);
      status = "stock-local-source-opt-in";
      available = false;
      version = p.version;
      formats = map (f: f.format) p.formats;
      platform = "x86_64-linux";
      reason = "Caller-supplied authorized fixed-NAR projections, whole-product unfree opt-in and any required historical framework opt-in; not a public runnable selector or default installation.";
    }) stockRegistry.products;
  all = free ++ conditional ++ experimental ++ held ++ candidates ++ stock ++ catalogueOnly;
  expectedRecipeNames = packageSet.freePackageNames ++ packageSet.unfreePackageNames ++ [ "toneshifteq2" ];
in
assert lib.assertMsg (lib.sort builtins.lessThan expectedRecipeNames == builtins.attrNames formats)
  "compatibility metadata format table must match all runnable recipe names";
assert lib.assertMsg (builtins.attrNames stockPackageAttrs == builtins.attrNames stockRegistry.products)
  "stock compatibility metadata must list every stock product";
assert lib.assertMsg (lib.allUnique (lib.concatMap (entry: [ entry.name ] ++ (entry.aliases or [])) all))
  "compatibility metadata contains duplicate names";
{
  schema = 1;
  supportedPlatforms = [ "x86_64-linux" ];
  selectors = all;
  dayZeroProductCount = builtins.length dayZero.products;
  dayZeroFormatIdentityCount = lib.foldl' (count: p: count + builtins.length p.formats) 0 dayZero.products;
  catalogueEntryCount = builtins.length (builtins.fromJSON
    (builtins.readFile ../catalog/audio-104.json)).entries;
}
