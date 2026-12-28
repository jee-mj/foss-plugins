# Offline source-projection materializer

This optional tool constructs or checks a narrowly reviewed local projection. It
does not fetch anything, invoke builds, install anything, change public
admission, or establish redistribution rights. The initial manifests cover only
the 13 Alan effects **supplemental notice overlays**. Seven are empty; the
other six reference exact permitted local notice files. Empty means no
supplemental files, not that the product has no licensing obligations. No
notice text or source/media payload is stored here.

Requirements: Python 3.10+ and Nix with `nix hash path --sri`. Use a fresh
disposable, user-owned directory whose parent already exists. All paths supplied
to the tool refer to local ordinary files or directories; symlinks, special
nodes and unsafe path components are not supported. Do not run this as root or
in a shared directory subject to concurrent modification. It is a deterministic
reproduction helper, not an arbitrary untrusted filesystem sandbox.

A manifest records a stable projection ID, exact NAR (SHA-256 SRI), a sorted
list of positively reviewed leaves (relative destination, logical input ID,
byte length, SHA-256, executable flag and origin), and explicit empty directories.
`inputExecutable` optionally declares the source executable bit if different
from the destination. Directory modes and executable/non-executable file modes
are canonicalized on generation to 0755 and 0755/0644. NAR covers content,
path structure and executable bits; full Unix ownership, timestamps and
permission metadata are not a part of NAR. Existing Nix store paths can be
checked read-only.

From this directory, reproduce an empty overlay using an **external** empty JSON
local-input mapping:

```sh
printf '{}\n' > "$scratch/inputs.json"
python3 materialize.py manifests/alan-effects-openBassSpace-notices.json \
  "$scratch/empty-notices" --local-inputs "$scratch/inputs.json"
python3 materialize.py manifests/alan-effects-openBassSpace-notices.json \
  "$scratch/empty-notices"
```

For non-empty overlays, the caller must give an exact JSON object mapping
logical input IDs from the chosen manifest to absolute, regular, locally
available files. Do not commit that map, disclose private paths, or obtain
unreviewed files to satisfy it. A missing input, byte/mode mismatch, extra
path, duplicate destination, wrong NAR, or symlink is a failure, not a reason
to substitute content. No existing output is overwritten. Keep generated
trees outside the repository.

Tests (no upstream files required):

```sh
PYTHONDONTWRITEBYTECODE=1 python3 test-materialize.py
```

The synthetic suite checks exact NAR, mode, traversal, duplicate/prefix
collisions, positively reviewed disposition, size/digest, links, exact mapping,
existing output preservation, and extra leaves/directories. The manifest
crosswalk checks all 13 IDs and exact NARs against the Alan effect candidate
registry; the seven empty overlays can also be replayed directly. External input maps and actual source/notice text are not included.

Full source replay requires complete positive inputs. Full stock
and composite code projections require separate exact leaf provenance, rights
review, local authored patch/generator receipts, dependency closure, and clean
machine reproducibility testing. No automatic acquisition or public enablement
is wired into the package interface.
