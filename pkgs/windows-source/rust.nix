# Neutral GNU attributes shared by the two workspaces; no Linux product recipe.
{ pkgs, selector }:
let
  spec = import ./rust-pins.nix selector;
  inherit (spec) recipe pin family;
  inherit (import ./toolchain.nix { inherit pkgs selector recipe; }) cross compileOnly local;
  inherit (cross.stdenv) cc;
  inherit (cross.windows) mcfgthreads pthreads;
  rust = cross.buildPackages.rustc.unwrapped;
  target = "x86_64-pc-windows-gnu";
  bin = "${cc}/bin/${cc.targetPrefix}";
  tools = "${cc.bintools}/bin";
  oiko = ./oiko;
  products = builtins.dirOf recipe + "/windows-products.json";
  check = "python3 -I ${oiko + "/windows-check.py"} ${family} ${products}";
  locked = import ./oiko/windows-cargo.nix { inherit pkgs selector; };
  flags = "--sysroot=${rust} -Lnative=${mcfgthreads.out}/lib -Lnative=${pthreads}/lib";
  manifest = pin // {
    inherit target selector;
    inherit (spec) gitHashes patchDigests;
    recipeSha256 = builtins.hashFile "sha256" recipe;
  };
in
assert import ./gate.nix selector recipe;
{
  inherit target flags;
  base = compileOnly // {
    inherit (pin) version;
    inherit (spec) patches;
    patchFlags = [ "-p1" "--fuzz=0" ];
    src = local {
      name = pin.name or "oiko-${builtins.substring 0 8 pin.rev}.tar.gz";
      inherit (pin) sha256;
    };
    nativeBuildInputs = [ pkgs.cargo rust pkgs.pkg-config pkgs.python3 ]
      ++ pkgs.lib.optional (family == "tract") pkgs.cmake;
    dontConfigure = true;
    strictDeps = true;
    CARGO_NET_OFFLINE = "true";
    CARGO_INCREMENTAL = "0";
    RUSTC = "${rust}/bin/rustc";
    CARGO_TARGET_X86_64_PC_WINDOWS_GNU_LINKER = "${bin}gcc";
    CC_x86_64_pc_windows_gnu = "${bin}gcc";
    CXX_x86_64_pc_windows_gnu = "${bin}g++";
    CXXFLAGS_x86_64_pc_windows_gnu = "-isystem ${mcfgthreads.dev}/include";
    AR_x86_64_pc_windows_gnu = "${tools}/${cc.targetPrefix}ar";
    preBuild = compileOnly.preBuild + ''
      echo "${pin.lockSha256}  Cargo.lock" | sha256sum -c
      cmp Cargo.lock ${locked}/Cargo.lock
      ${check} --source . > identities.json
      export PATH="${tools}:$PATH" CARGO_HOME="$TMPDIR/cargo-home" HOME="$TMPDIR/home"
      mkdir -p "$CARGO_HOME" "$HOME"
      python3 -I ${./tract/vendor-config.py} Cargo.lock \
        ${locked}/.cargo/config.toml ${locked} > "$CARGO_HOME/config.toml"
      test -x "${bin}gcc"
      test -x "${bin}g++"
      test "$(command -v x86_64-w64-mingw32-dlltool)" = "${tools}/x86_64-w64-mingw32-dlltool"
      test -d ${mcfgthreads.dev}/include
      test -d ${mcfgthreads.out}/lib
      test -d ${pthreads}/lib
      targetlib=$("$RUSTC" --sysroot "${rust}" --print target-libdir --target ${target})
      test -n "$(find "$targetlib" -maxdepth 1 -name 'libstd-*.rlib' -type f -print -quit)"
      { "$RUSTC" --version --verbose; cargo --version; ${bin}gcc --version; } > toolchain.txt
    '';
    postBuild = ''echo "${pin.lockSha256}  Cargo.lock" | sha256sum -c'';
    postInstall = ''
      cp Cargo.lock identities.json toolchain.txt "$docs/"
      printf '%s\n' '${builtins.toJSON manifest}' > "$docs/source.json"
      cargo metadata --frozen --format-version 1 ${pkgs.lib.optionalString (family == "tract") "--filter-platform ${target}"} > "$TMPDIR/metadata.json"
      python3 -I ${oiko + "/windows-notices.py"} ${family} identities.json "$docs" < "$TMPDIR/metadata.json"
      ${check} --out "$out" --raw target/${target}/release \
        --readobj ${pkgs.llvmPackages_21.llvm}/bin/llvm-readobj > "$TMPDIR/windows.json"
      install -m644 "$TMPDIR/windows.json" "$docs/windows.json"
      (cd "$out"; find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum) > "$docs/SHA256SUMS"
    '';
  };
}
