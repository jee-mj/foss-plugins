# Explicit local source recipes; never a default or automatic downloader.
{ pkgs, projections ? {}, products ? [], allowUnfreeStock ? false
, authorizeLocalInputs ? false, allowHistoricalFramework ? false }:
let
  registry = builtins.fromJSON (builtins.readFile ./registry.json);
  get = key:
    let path = projections.${key} or (throw "Missing authorized stock projection: ${key}");
    in builtins.path { path = if builtins.isPath path then path else /. + path;
      name = "stock-${key}"; sha256 = registry.inputNarHashes.${key}; };
  alan = product: key: import ./alan-cmake.nix {
    inherit pkgs product; source = get (key + "-source"); juce = get "juce";
  };
  asd = format: import (./. + "/asd4op-${format}.nix") {
    inherit pkgs; source = get "asd-source"; noticeSupplement = get ("asd-notices-" + format);
  };
  packages = {
    k3 = { openam-k3 = alan "K3" "k3"; };
    cz1 = { openam-cz1 = alan "CZ1" "cz1"; };
    r2 = { openam-r2 = alan "R2" "r2"; };
    vanguard = { openvanguard = alan "Vanguard" "vanguard"; };
    nl3 = { openam-nl3 = alan "NL3-v038" "nl3"; };
    zeta = { openzeta = import ./zeta.nix {
      inherit pkgs; src = get "zeta-source"; juce = get "juce"; exactProcessor = get "zeta-processor";
    }; };
    asd = { asd4op-vst3 = asd "vst3"; asd4op-clap = asd "clap"; };
    lovelysix = { lovelysix = import ./lovelysix.nix {
      inherit pkgs; src = get "lovelysix-source"; bank = get "lovelysix-bank";
      deps = get "lovelysix-deps"; registryVendor = get "lovelysix-registry-vendor"; notices = get "lovelysix-notices";
    }; };
  };
  # Force presence of all product inputs on selection (hash verification occurs
  # when the corresponding derivation forces the fixed-hash path).
  complete = key: builtins.all (input: builtins.hasAttr input projections)
    registry.products.${key}.inputKeys;
in if products == [] then {} else
  assert allowUnfreeStock && (pkgs.config.allowUnfree or false) && authorizeLocalInputs;
  assert allowHistoricalFramework || builtins.all (key: !(builtins.elem key [ "k3" "cz1" "r2" "vanguard" "nl3" "zeta" ])) products;
  assert builtins.length products == builtins.length (pkgs.lib.unique products);
  assert builtins.all (key: builtins.hasAttr key registry.products && complete key) products;
  builtins.foldl' (acc: key: acc // packages.${key}) {} products
