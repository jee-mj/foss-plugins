{ pkgs, source, noticeSupplement, product, entry, lampPatch ? null }:
let
  lib = pkgs.lib;
  deps = names: map (n: builtins.getAttr n pkgs) names;
  libraries = [ "libglvnd" "libx11" "libxcb" "libxcursor" "libxext" "libxrandr" "libxfixes" "libxau" "libxdmcp" "libxi" "xorgproto" ];
  runtimePath = lib.makeLibraryPath (deps libraries);
in pkgs.stdenv.mkDerivation ({
  pname = entry.name + "-qualification";
  version = "0.10.0";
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
    export CARGO_NET_OFFLINE=true SOURCE_DATE_EPOCH=1798329600 TZ=UTC LC_ALL=C
    cargo build --offline --locked --release --lib -p '${product}' -j "$NIX_BUILD_CORES"
    runHook postBuild
  '';
  installPhase = ''
    runHook preInstall
    f="target/release/lib${product}.so"
    test -s "$f"
    mkdir -p "$out/lib/clap" "$out/lib/vst3/${entry.bundle}.vst3/Contents/x86_64-linux" "$out/share/licenses/${entry.name}"
    cp "$f" "$out/lib/clap/${entry.bundle}.clap"
    cp "$f" "$out/lib/vst3/${entry.bundle}.vst3/Contents/x86_64-linux/${entry.bundle}.so"
    L="$out/share/licenses/${entry.name}"
    cp LICENSE NOTICE.md "$L/"
    cp -a source-notices/. "$L/"
    mkdir -p "$L/sealed-notices"
    cp -a "${noticeSupplement}/." "$L/sealed-notices/"
    cp -a crates/suite_common/assets/fonts/*-OFL.txt "$L/"
    for d in vendor/* deps/*; do
      n="$(basename "$d")"
      mkdir -p "$L/dependencies/$n"
      find "$d" -maxdepth 1 -type f \( -iname 'license*' -o -iname 'copying*' -o -iname 'notice*' -o -iname 'copyright*' \) -exec cp -a {} "$L/dependencies/$n/" \;
    done
    for d in deps/nih/nih_plug_derive deps/nih/nih_plug_egui deps/vst3-sys/com deps/vst3-sys/com/macros deps/vst3-sys/com/macros/support; do
      n="$(echo "$d" | tr '/' '_')"
      mkdir -p "$L/dependencies/$n"
      find "$d" -maxdepth 1 -type f \( -iname 'license*' -o -iname 'copying*' -o -iname 'notice*' -o -iname 'copyright*' \) -exec cp -a {} "$L/dependencies/$n/" \;
    done
    runHook postInstall
  '';
  postFixup = ''
    for elf in "$out/lib/clap/${entry.bundle}.clap" "$out/lib/vst3/${entry.bundle}.vst3/Contents/x86_64-linux/${entry.bundle}.so"; do
      patchelf --add-rpath '${runtimePath}' "$elf"
      patchelf --print-rpath "$elf"
    done
  '';
  meta = { description = "Independent local-audio derivative of Højte DSP"; license = lib.licenses.gpl3Plus; platforms = [ "x86_64-linux" ]; };
} // lib.optionalAttrs (lampPatch != null) { patches = [ lampPatch ]; })
