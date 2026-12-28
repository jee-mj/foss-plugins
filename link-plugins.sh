#!/usr/bin/env bash
# Only explicitly supplied, already-built standard outputs. See docs/linking.md.
set -euo pipefail

if (( EUID == 0 )); then
  printf 'Run as the target user, not root.\n' >&2
  exit 1
fi
if (( $# == 0 )); then
  printf 'Usage: %s STORE_OUTPUT [STORE_OUTPUT] | --cleanup\n' "$0" >&2
  exit 2
fi
unset CDPATH
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
exec python3 -I -B "$root/modules/link-plugins.py" standalone "$@"
