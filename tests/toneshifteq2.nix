{ runCommand, stdenv, python3, toneshifteq, toneshifteq2 }:

assert toneshifteq.version == "1.3.0";
assert toneshifteq2.version == "2.0.0-unstable-2026-10-12";
runCommand "toneshifteq2-coexistence" {
  nativeBuildInputs = [ stdenv.cc (python3.withPackages (p: [ p.rdflib ])) ];
} ''
  set -eu
  export HOME="$TMPDIR/session"
  mkdir "$HOME"
  old=${toneshifteq}
  new=${toneshifteq2}
  python3 ${./toneshifteq2.py} "$old" "$new"

  for spec in '${toneshifteq.src}:128' '${toneshifteq2.src}:0'; do
    src="''${spec%:*}/EQ12"
    c++ -std=c++17 -O2 -msse2 -I"$src/AudioFFT" -I"$src/Convolver" \
      -DDELAY="''${spec#*:}" ${./toneshifteq2-fir.cpp} "$src/AudioFFT/AudioFFT.cpp" -o fir
    ./fir
  done

  c++ -std=c++17 -O2 -I${toneshifteq2.src}/EQ12/clap/clap -I${toneshifteq2.src}/EQ12/clap \
    ${./toneshifteq2-host.cpp} -ldl -pthread -o host
  # Fresh process, direct paths only: no v2 loaded or visible in the first scan.
  v1="$old/lib/clap/toneshifteq.clap"
  v2="$new/lib/clap/toneshifteq2.clap"
  timeout -k 5 30 ./host "$v1"

  # Each diagnostic gets a fresh process. Collect failures without skipping
  # later cases or letting a successful combined session erase a failure.
  failed=0
  probe() {
    echo "case $*"
    timeout -k 5 30 ./host case "$@" || failed=1
  }
  for rate in 44100 48000 96000; do
    for offset in 0 127; do
      probe "$v1" Master "$rate" 0 "$offset"
      probe "$v1" Live "$rate" 1 "$offset"
      for mode in 0 1 2; do
        probe "$v2" v2 "$rate" "$mode" "$offset"
      done
    done
  done
  timeout -k 5 60 ./host "$v1" "$v2"
  timeout -k 5 30 ./host "$v1" "$v2" reopen
  test "$failed" = 0
  touch "$out"
''
