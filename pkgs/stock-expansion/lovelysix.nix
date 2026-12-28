{ pkgs, src, bank, deps, registryVendor, notices }:
let
  lib=pkgs.lib;
  libraries=with pkgs;[libx11 libxcb libxext libxcursor libxrandr libxinerama libxrender libxfixes libxi libxkbcommon libglvnd fontconfig freetype];runtime=lib.makeLibraryPath libraries;
in pkgs.stdenv.mkDerivation {
  pname="lovelysix-stock-local-source";version="0.2.0";inherit src;
  strictDeps=true;nativeBuildInputs=with pkgs;[cargo rustc pkg-config patchelf python3];buildInputs=libraries;
  postPatch=''
    python3 -B ${./verify-lovelysix-bank.py} ${bank} ${./lovelysix-factory.json}
    test ! -e crates/lovelysix-plugin/presets
    cp -r ${bank} crates/lovelysix-plugin/presets
    ln -s ${deps} deps; ln -s ${registryVendor} registry-vendor
  '';
  dontConfigure=true;dontStrip=true;
  buildPhase=''
    export HOME="$TMPDIR/home" CARGO_HOME="$TMPDIR/cargo" CARGO_NET_OFFLINE=true
    export XDG_CONFIG_HOME="$TMPDIR/config" XDG_DATA_HOME="$TMPDIR/data" XDG_CACHE_HOME="$TMPDIR/cache"
    mkdir -m 700 "$HOME" "$CARGO_HOME" "$XDG_CONFIG_HOME" "$XDG_DATA_HOME" "$XDG_CACHE_HOME"
    unset DISPLAY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS SSH_AUTH_SOCK GIT_DIR
    export CARGO_BUILD_JOBS="$NIX_BUILD_CORES" CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER="$CC"
    cargo metadata --offline --frozen --format-version 1 --filter-platform x86_64-unknown-linux-gnu > "$TMPDIR/metadata.json"
    cargo build --offline --frozen --release -p lovelysix-plugin --lib --target x86_64-unknown-linux-gnu --jobs "$NIX_BUILD_CORES"
  '';
  installPhase=''
    so=target/x86_64-unknown-linux-gnu/release/liblovelysix_plugin.so
    test -s "$so"
    mkdir -p "$out/lib/vst3/LovelySix.vst3/Contents/x86_64-linux" "$out/lib/clap" "$out/share/licenses/lovelysix"
    cp "$so" "$out/lib/vst3/LovelySix.vst3/Contents/x86_64-linux/LovelySix.so"
    cp "$so" "$out/lib/clap/LovelySix.clap"
    cp LICENSE "$out/share/licenses/lovelysix/PROJECT-GPL.txt"
    cp -r ${notices}/. "$out/share/licenses/lovelysix/"
    for dir in ${registryVendor}/*; do name=$(basename "$dir"); find "$dir" -type f \( -iname '*license*' -o -iname '*copying*' -o -iname '*notice*' -o -iname '*copyright*' -o -iname 'attribution.md' \) -print0 | while IFS= read -r -d "" f; do rel=$(realpath --relative-to="$dir" "$f"); dest="$out/share/licenses/lovelysix/registry/$name/$rel"; mkdir -p "$(dirname "$dest")"; cp "$f" "$dest"; done; done
  '';
  postFixup=''
    for elf in "$out/lib/vst3/LovelySix.vst3/Contents/x86_64-linux/LovelySix.so" "$out/lib/clap/LovelySix.clap"; do patchelf --add-rpath '${runtime}' "$elf"; done
  '';
  meta={license=lib.licenses.gpl3Plus;platforms=["x86_64-linux"];};
}
