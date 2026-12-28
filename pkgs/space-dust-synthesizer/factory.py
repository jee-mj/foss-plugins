"""Space Dust 1.0.18: verify or stage only the reviewed factory leaves."""

import hashlib
from pathlib import Path
import re
import stat
import sys


SOURCE = Path('installer/Files/Presets')
ROOT = Path('share/space-dust-synthesizer/Presets')


def manifest(path):
    leaves = {}
    folded = set()
    for row in path.read_text(encoding='ascii').splitlines():
        digest, size, name = row.split('\t')
        if (not re.fullmatch(r'[a-f0-9]{64}', digest)
                or not re.fullmatch(r'[1-9][0-9]{0,4}', size)
                or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9 '-]*\.sdpreset", name)
                or name.casefold() in folded):
            raise ValueError(f'invalid factory manifest entry: {name!r}')
        leaves[name] = (int(size), digest)
        folded.add(name.casefold())
    if len(leaves) != 52:
        raise ValueError('expected 52 Space Dust 1.0.18 factory presets')
    return leaves


def directory(root, relative, create=False):
    if not stat.S_ISDIR(root.lstat().st_mode):
        raise ValueError(f'not a directory: {root}')
    for i, part in enumerate(relative.parts):
        root /= part
        if create:
            root.mkdir(exist_ok=i < len(relative.parts) - 1)
        if not stat.S_ISDIR(root.lstat().st_mode):
            raise ValueError(f'not a directory: {root}')
    return root


def verify(root, leaves, *, source=False):
    # The staging README documents the public set; it is not a preset.
    expected = set(leaves) | ({'README.md'} if source else set())
    if {p.name for p in root.iterdir()} != expected:
        raise ValueError(f'unexpected factory inventory: {root}')
    for name in sorted(expected):
        path = root / name
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode):
            raise ValueError(f'not a regular file: {path}')
        if name in leaves:
            size, digest = leaves[name]
            if (info.st_size != size or hashlib.sha256(path.read_bytes()).hexdigest() != digest
                    or (not source and stat.S_IMODE(info.st_mode) != 0o444)):
                raise ValueError(f'factory preset mismatch: {path}')


def stage(src, out, leaves):
    # src is the immutable fetch, not the writable source or a build tree.
    source = directory(src, SOURCE)
    verify(source, leaves, source=True)
    target = directory(out, ROOT, create=True)
    for name in leaves:
        with (target / name).open('xb') as dest:
            dest.write((source / name).read_bytes())
        (target / name).chmod(0o444)
    verify(target, leaves)


if __name__ == '__main__':
    table, src, out = map(Path, sys.argv[1:])
    stage(src, out, manifest(table))
