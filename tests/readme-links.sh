#!/usr/bin/env bash
set -euo pipefail

readme_path="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/README.md"

guide_path="$(dirname "$readme_path")/docs/release/PLUGIN-GUIDE.md"
setup_path="$(dirname "$readme_path")/docs/nixos-daw-setup.md"

for upstream_url in \
  https://github.com/amsynth/amsynth \
  https://github.com/crispinha/modal-synth \
  https://github.com/gadalleore/Space_Dust_Synthesizer \
  https://github.com/Hornfisk/squelchbox \
  https://kayrock.org/kr106 \
  https://github.com/odoare/Mechanodd \
  https://github.com/giulioz/rdpiano; do
  grep -Fqx "$upstream_url" <(grep -o 'https://[^)]*' "$guide_path")
done

for doc in "$readme_path" "$setup_path"; do
  grep -Fq 'foss-plugins.url = "github:jee-mj/foss-plugins/v1.0.0";' "$doc"
  grep -Fq 'nix run github:jee-mj/foss-plugins/v1.0.0#compatibility -- --list' "$doc"
done

grep -Fq '(docs/release/PLUGIN-GUIDE.md)' "$readme_path"
grep -Fq '(docs/nixos-daw-setup.md)' "$readme_path"
grep -Fq 'Withheld: `mechanodd`' "$guide_path"
grep -Fq 'Withheld: `rdpiano`' "$guide_path"

if grep -Eq '/home/|hosts/' "$readme_path"; then
  printf '%s\n' "README contains a prohibited external configuration reference." >&2
  exit 1
fi
