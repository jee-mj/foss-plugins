"""Validate exact frozen files; copy only explicit, hash-verified paths in build sandbox."""
from collections import Counter
import hashlib
import pathlib
import re
import stat
import sys

COUNTS = {"classic": 12, "latin": 10, "world": 28}
LIMIT = 65536

def manifest(path):
    rows = {}
    folded = set()
    for line in pathlib.Path(path).read_text(encoding="ascii").splitlines():
        rel, size, sha = line.split("\t")
        if not re.fullmatch(r"(classic|latin|world)/[a-z0-9][a-z0-9._-]*\.dg-pattern", rel):
            raise ValueError("unexpected manifest path: " + rel)
        n = int(size)
        if not 0 < n <= LIMIT or not re.fullmatch(r"[0-9a-f]{64}", sha):
            raise ValueError("invalid manifest metadata: " + rel)
        if rel.casefold() in folded:
            raise ValueError("duplicate manifest path: " + rel)
        folded.add(rel.casefold())
        rows[rel] = (n, sha)
    if Counter(r.split("/")[0] for r in rows) != COUNTS:
        raise ValueError("manifest category count differs")
    return rows

def directory(p):
    if not stat.S_ISDIR(p.lstat().st_mode):
        raise ValueError("indirect or non-directory path: " + str(p))

def validate(root, rows):
    root = pathlib.Path(root)
    directory(root)
    if {p.name for p in root.iterdir()} != set(COUNTS):
        raise ValueError("unexpected category tree")
    result = {}
    for cat in sorted(COUNTS):
        base = root / cat
        directory(base)
        expected = {r.split("/")[1] for r in rows if r.startswith(cat + "/")}
        if {p.name for p in base.iterdir()} != expected:
            raise ValueError("category members differ: " + cat)
        for name in sorted(expected):
            p = base / name
            rel = cat + "/" + name
            n, sha = rows[rel]
            st = p.lstat()
            if not stat.S_ISREG(st.st_mode) or st.st_size != n:
                raise ValueError("wrong type or length: " + rel)
            data = p.read_bytes()
            if hashlib.sha256(data).hexdigest() != sha:
                raise ValueError("wrong hash: " + rel)
            result[rel] = data
    return result

def install(source, target, rows):
    data = validate(source, rows)
    target = pathlib.Path(target)
    # New package destination only; refuse existing or indirect folder.
    if target.exists() or target.is_symlink():
        raise ValueError("destination already exists")
    directory(target.parent)
    target.mkdir()
    for cat in COUNTS:
        (target / cat).mkdir()
    for rel, blob in sorted(data.items()):
        with (target / rel).open("xb") as f:
            f.write(blob)
    validate(target, rows)

def main(argv):
    if argv[0] == "check" and len(argv) == 3:
        validate(argv[2], manifest(argv[1]))
    elif argv[0] == "install" and len(argv) == 4:
        install(argv[2], argv[3], manifest(argv[1]))
    else:
        raise ValueError("usage: check MANIFEST ROOT | install MANIFEST SOURCE DEST")

if __name__ == "__main__":
    main(sys.argv[1:])
