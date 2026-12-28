{ pkgs, source, noticeSupplement }:
let
  lib = pkgs.lib;
  deps = names: map (n: builtins.getAttr n pkgs) names;
  libraries = [ "libx11" "libxcb" "libxkbcommon" "libxcursor" "libxext" "libxrandr" "libxfixes" "libxau" "libxdmcp" "xorgproto" ];
  runtimePath = lib.makeLibraryPath (deps libraries);
in pkgs.stdenv.mkDerivation {
  pname = "asd4op-stock-vst3-local-source";
  version = "0.1.0";
  src = source;
  strictDeps = true;
  nativeBuildInputs = deps [ "cargo" "rustc" "pkg-config" "patchelf" ];
  buildInputs = deps libraries;
  enableParallelBuilding = true;
  dontConfigure = true;
  doCheck = false;
  buildPhase = ''
    runHook preBuild
    export HOME="$TMPDIR/home" XDG_CONFIG_HOME="$TMPDIR/config" XDG_DATA_HOME="$TMPDIR/data" CARGO_HOME="$TMPDIR/cargo"
    export XDG_CACHE_HOME="$TMPDIR/cache" XDG_STATE_HOME="$TMPDIR/state" XDG_RUNTIME_DIR="$TMPDIR/run"
    mkdir -m 700 "$HOME" "$XDG_CONFIG_HOME" "$XDG_DATA_HOME" "$CARGO_HOME" "$XDG_CACHE_HOME" "$XDG_STATE_HOME" "$XDG_RUNTIME_DIR"
    unset DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS SSH_AUTH_SOCK GIT_DIR
    export CARGO_NET_OFFLINE=true SOURCE_DATE_EPOCH=1798060800 TZ=UTC LC_ALL=C CARGO_INCREMENTAL=0
    cargo build --offline --locked --release --lib -p asd4op-vst3 -j "$NIX_BUILD_CORES"
    runHook postBuild
  '';
  installPhase = ''
    runHook preInstall
    f="target/release/libasd4op_vst3.so"
    test -s "$f"
    mkdir -p "$out/lib/vst3/asd.4op.vst3/Contents/x86_64-linux" "$out/share/licenses/asd4op"
    cp "$f" "$out/lib/vst3/asd.4op.vst3/Contents/x86_64-linux/asd.4op.so"
    L="$out/share/licenses/asd4op"
    cp LICENSE "$L/"
    cp -a qualification-notices/. "$L/"
    mkdir -p "$L/sealed-notices"
    cp -a "${noticeSupplement}/." "$L/sealed-notices/"
    cp -a crates/asd4op-ui/fonts/*-OFL.txt "$L/"
    mkdir -p "$L/dependencies"
    ( cd vendor; find . -type f \( -iname 'license*' -o -iname 'licensing*' -o -iname 'copying*' -o -iname 'notice*' -o -iname 'copyright*' -o -iname 'OFL*' -o -iname 'UFL*' \) -exec cp --parents {} "$L/dependencies/" \; )
    mkdir -p "$L/native-bridge"
    ( cd deps/clap-wrapper; find . -type f \( -iname 'license*' -o -iname 'licensing*' -o -iname 'copying*' -o -iname 'notice*' -o -iname 'copyright*' -o -path './qualification-notices/*' \) -exec cp --parents {} "$L/native-bridge/" \; )
    runHook postInstall
  '';
  postFixup = ''
    elf="$out/lib/vst3/asd.4op.vst3/Contents/x86_64-linux/asd.4op.so"
    patchelf --add-rpath '${runtimePath}' "$elf"
    patchelf --print-rpath "$elf"
  '';
  meta = { description = "asd.4op original stock Linux plug-in (explicit local input)"; license = lib.licenses.gpl3Plus; platforms = [ "x86_64-linux" ]; };
}
