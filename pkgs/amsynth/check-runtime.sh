# Compare the entire staged data tree (or the final package data directory)
# with the reviewed amsynth 2.0.1 list. No plugins or image decoders involved.
set -euo pipefail
export LC_ALL=C
manifest=$1
root=$2

# Both arguments are absolute paths in the builder. Do not dereference even
# an intermediate link in the staging tree, or a link to identical bytes.
if [[ $(realpath -e -- "$root") != "$root" ]]; then
    echo "Missing or indirect amsynth data directory: $root" >&2
    exit 1
fi
cd "$root"
for dir in banks skins skins/default; do
    [[ -d $dir && ! -L $dir ]] || { echo "Invalid amsynth directory: $dir" >&2; exit 1; }
done

shopt -s nullglob dotglob
top=(*)
skins=(skins/*)
banks=(banks/*)
assets=(skins/default/*)
if (( ${#top[@]} != 2 || ${#skins[@]} != 1 || ${#banks[@]} != 28 || ${#assets[@]} != 17 )); then
    echo 'Unexpected amsynth data layout (expected 28 banks and 17 skin files)' >&2
    exit 1
fi
# Reconstruct all three columns from the actual members, not from the list.
for leaf in "${banks[@]}" "${assets[@]}"; do
    [[ ! -L $leaf && -f $leaf && $leaf =~ ^(banks|skins/default)/[A-Za-z0-9_.-]+$ ]] || exit 1
    digest=$(sha256sum < "$leaf")
    size=$(stat -c %s -- "$leaf")
    printf '%s\t%s\t%s\n' "${digest%% *}" "$size" "$leaf"
done | diff -u "$manifest" -
