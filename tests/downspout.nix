{ lib, runCommand, packageSet, python3 }:

let
  downspout = packageSet.freePackages.downspout;
in
assert packageSet.freePackages ? downspout;
assert downspout.pname == "downspout";
assert downspout.version == "0.16.2";
assert builtins.length downspout.bundles == 40 && lib.allUnique downspout.bundles;
assert builtins.all (held: !(builtins.elem held downspout.bundles)
  && builtins.elem "-DDOWNSPOUT_BUILD_${lib.toUpper held}=OFF" downspout.cmakeFlags
) [ "campione" "sidecar" ];
assert downspout.omittedBundles == [ "drift" "guardian" "e_mix" "tuney_vst" ];
assert builtins.all (name: !(builtins.elem name downspout.bundles)) downspout.omittedBundles;
assert builtins.all (switch: builtins.elem "-DDOWNSPOUT_BUILD_${switch}=OFF" downspout.cmakeFlags)
  [ "DRIFT" "GUARDIAN" "EMIX" "TUNEY_VST" ];
runCommand "foss-plugins-downspout-registration" {
  inherit downspout;
  nativeBuildInputs = [ python3 ];
} ''
  root="$downspout/lib/vst3"
  for held in campione sidecar drift guardian e_mix tuney_vst; do
    test ! -e "$root/$held.vst3"
    test ! -L "$root/$held.vst3"
  done
  shopt -s nullglob dotglob globstar
  entries=("$root"/*)
  test "''${#entries[@]}" -eq 40
  bundles=("$root"/**/*.vst3)
  test "''${#bundles[@]}" -eq 40
  for name in ${lib.escapeShellArgs downspout.bundles}; do
    bundle="$root/$name.vst3"
    binary="$bundle/Contents/x86_64-linux/$name.so"
    test -d "$bundle" && test ! -L "$bundle" || exit 1
    test -f "$binary" && test -s "$binary" && test ! -L "$binary" || exit 1
  done
  python3 ${../pkgs/downspout/drumgen-patterns.py} check ${../pkgs/downspout/drumgen-patterns.tsv} \
    "$root/drumgen.vst3/Contents/Resources/patterns"
  cmp ${../pkgs/downspout/drumgen-patterns-provenance.txt} \
    "$downspout/share/doc/downspout/DrumGen-template-provenance.txt"
  test ! -e "$downspout/bin"
  test ! -e "$downspout/lib/clap"
  test ! -e "$downspout/lib/lv2"

  notices="$downspout/share/licenses/downspout"
  for name in Downspout-MIT Tuney-MIT DPF-ISC DPF-format-licenses \
    DPF-file-notices travesty-ISC Pugl-ISC Pugl-file-notices \
    NanoVG-zlib fontstash-zlib fontstash-UTF8-MIT stb_image-public-domain stb_truetype-MIT \
    DejaVuSans-font libSOFD-MIT cpp-httplib-MIT nlohmann-json-MIT \
    nlohmann-Hedley-CC0 CC0-1.0; do
    test -s "$notices/$name.txt"
  done
  test "$(ls -1 "$notices" | wc -l)" -eq 19
  grep -Fq 'Copyright (c) 2026 Danny Ayers' "$notices/Downspout-MIT.txt"
  grep -Fq 'Copyright (c) 2025 Tom Ritchford' "$notices/Tuney-MIT.txt"
  grep -Fq 'Permission to use, copy, modify' "$notices/DPF-ISC.txt"
  grep -Fq 'travesty' "$notices/DPF-format-licenses.txt"
  grep -Fq 'Jean Pierre Cimalando' "$notices/DPF-file-notices.txt"
  grep -Fq 'Copyright (C) 2013 Raw Material Software Ltd.' "$notices/DPF-file-notices.txt"
  grep -Fq 'ISC DISCLAIMS ALL WARRANTIES' "$notices/DPF-file-notices.txt"
  grep -Fq 'Permission to use, copy' "$notices/travesty-ISC.txt"
  grep -Fq 'David Robillard' "$notices/Pugl-ISC.txt"
  grep -Fq 'Robin Gareus' "$notices/Pugl-file-notices.txt"
  grep -Fq 'Copyright (c) 2013 Mikko Mononen' "$notices/NanoVG-zlib.txt"
  grep -Fq 'Altered source versions' "$notices/fontstash-zlib.txt"
  grep -Fq 'Copyright (c) 2008-2010 Bjoern Hoehrmann' "$notices/fontstash-UTF8-MIT.txt"
  grep -Fq 'Permission is hereby granted' "$notices/fontstash-UTF8-MIT.txt"
  grep -Fq 'AUTHORS OR COPYRIGHT HOLDERS BE LIABLE' "$notices/fontstash-UTF8-MIT.txt"
  grep -Fq 'perpetual, irrevocable license' "$notices/stb_image-public-domain.txt"
  grep -Fq 'Copyright (c) 2017 Sean Barrett' "$notices/stb_truetype-MIT.txt"
  grep -Fq 'Arev Fonts Copyright' "$notices/DejaVuSans-font.txt"
  grep -Fq 'Font Software may be sold as part of a larger software package' "$notices/DejaVuSans-font.txt"
  grep -Fq 'Copyright (C) 2014 Robin Gareus' "$notices/libSOFD-MIT.txt"
  grep -Fq 'Copyright (c) 2026 Yuji Hirose' "$notices/cpp-httplib-MIT.txt"
  grep -Fq 'Björn Hoehrmann' "$notices/nlohmann-json-MIT.txt"
  grep -Fq 'Florian Loitsch' "$notices/nlohmann-json-MIT.txt"
  grep -Fq 'MIT AND Apache-2.0' "$notices/nlohmann-json-MIT.txt"
  grep -Fq 'Evan Nemerson' "$notices/nlohmann-Hedley-CC0.txt"
  grep -Fq 'SPDX-License-Identifier: CC0-1.0' "$notices/nlohmann-Hedley-CC0.txt"
  grep -Fq '3. Public License Fallback.' "$notices/CC0-1.0.txt"
  grep -Fq 'Permission is hereby granted' "$notices/nlohmann-json-MIT.txt"
  touch "$out"
''
