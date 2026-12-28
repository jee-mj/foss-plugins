# Only the hash-matched local lock and its exact dependency closure. No IFD.
{ pkgs, selector }:
let
  spec = import ../rust-pins.nix selector;
  inherit (spec) recipe pin gitHashes;
  inherit (import ../toolchain.nix { inherit pkgs selector recipe; }) local;
  tract = spec.family == "tract";
  lockFile = local { name = "Cargo.lock"; sha256 = pin.lockSha256; };
  deps = builtins.filter (p: p ? source) (builtins.fromTOML (builtins.readFile lockFile)).package;
  registry = builtins.filter (p: p.source == "registry+https://github.com/rust-lang/crates.io-index") deps;
  git = builtins.filter (p: pkgs.lib.hasPrefix "git+" p.source) deps;
  nih = "6d31da0207a4ab537779f29db69fee66c5519ffc";
  # Preserve Cargo source IDs. Use only the reviewed recursive trees, not git clones.
  importLock = pkgs.rustPlatform.importCargoLock.override {
    fetchurl = args:
      let
        sha256 = args.sha256 or args.hash;
        digest = builtins.convertHash { hash = sha256; hashAlgo = "sha256"; toHashFormat = "base16"; };
      in assert builtins.any (p: p.checksum == digest) registry;
         local { name = args.name or (baseNameOf args.url); inherit sha256; };
    fetchgit = { url, rev, sha256 }:
      let
        tree = local { name = "source"; inherit sha256; hashMode = "recursive"; };
        framework = pkgs.lib.removeSuffix ".git" url == "https://github.com/xxx/nih-plug";
      in assert tract && builtins.elem sha256 (builtins.attrValues gitHashes);
         assert builtins.match "[a-f0-9]{40}" rev != null && framework == (rev == nih);
         if framework then pkgs.applyPatches {
           name = "nih-plug-windows-visibility";
           src = tree;
           patches = spec.framework;
           patchFlags = [ "-p1" "--fuzz=0" ];
           preferLocalBuild = true;
           allowSubstitutes = false;
         } else tree;
  };
in
assert import ../gate.nix selector recipe;
assert builtins.hashFile "sha256" lockFile == pin.lockSha256;
assert builtins.length deps == builtins.length registry + builtins.length git;
assert builtins.length registry == (if tract then 325 else 383);
assert builtins.length git == (if tract then 7 else 0);
assert builtins.length (builtins.attrNames gitHashes) == (if tract then 5 else 0);
assert !tract || builtins.any (p: p.name == "nih_plug" && pkgs.lib.hasSuffix "#${nih}" p.source) git;
assert builtins.all (p: builtins.match "[0-9a-f]{64}" p.checksum != null) registry;
assert builtins.any (p: p.name == "vst3" && p.version == "0.3.0" &&
  p.checksum == "e31e3fe7a6f028ded8c5a9984cf283319e6dc63572c9b71da1d4ee9d71d3b6bf") registry;
assert !builtins.any (p: p.name == "vst3-sys") deps;
importLock { inherit lockFile; outputHashes = gitHashes; }
