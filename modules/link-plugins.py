"""Reconcile one user's links. Never run as root or follow home-directory links."""

from contextlib import ExitStack
import fcntl
import os
from pathlib import Path
import pwd
import re
import stat
import sys


HOMES = Path('/home')
STORE = Path('/nix/store')
FORMATS = {'vst3': stat.S_ISDIR, 'lv2': stat.S_ISDIR, 'clap': stat.S_ISREG}
STANDALONE = {
    'setekh-0.0.1': {'Setekh.vst3', 'Setekh.lv2', 'Setekh.clap'},
    'ripplerx-1.5.19': {'RipplerX.vst3', 'RipplerX.lv2'},
}
LEGACY = {'campione', 'sidecar'}
HELD = LEGACY | {'humus'}


def bundle_format(name):
    stem, _, fmt = name.rpartition('.')
    if fmt not in FORMATS or not re.fullmatch(r'[a-zA-Z0-9_][a-zA-Z0-9_.+ -]*', stem):
        raise ValueError(f'unsafe bundle name: {name!r}')
    if stem.casefold() in HELD:
        raise ValueError(f'held bundle: {name}')
    return fmt


def store_name(root):
    match = re.fullmatch(r'[0-9a-df-np-sv-z]{32}-([a-zA-Z0-9+._?=-]+)', root.name)
    if root.parent != STORE or not match:
        raise ValueError('expected a direct Nix store output')
    return match[1]


def sources(outputs, standalone):
    wanted = {}
    seen = set()
    for raw in outputs:
        root = Path(raw)
        package = store_name(root)
        if str(root) != raw:
            raise ValueError('noncanonical package path')
        if standalone and package not in STANDALONE:
            raise ValueError('standalone linking supports only the pinned Setekh and RipplerX')
        if root.is_symlink() or (root / 'lib').is_symlink():
            raise ValueError('indirect package root')
        found = set()
        for fmt, valid_type in FORMATS.items():
            folder = root / 'lib' / fmt
            if folder.is_symlink():
                raise ValueError(f'indirect format directory: {fmt}')
            if not folder.exists():
                continue
            for path in folder.iterdir():
                name = path.name
                if bundle_format(name) != fmt or not valid_type(path.lstat().st_mode):
                    raise ValueError(f'unexpected bundle: {name}')
                if name.casefold() in seen:
                    raise ValueError(f'duplicate destination: {name}')
                seen.add(name.casefold())
                found.add(name)
                wanted[name] = str(path)
        if not found or (standalone and found != STANDALONE[package]):
            raise ValueError(f'unexpected bundle inventory: {package}')
    return wanted


def directory(stack, parent, name, *, optional=False, private=False):
    try:
        fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    except FileNotFoundError:
        if optional:
            return None
        raise
    stack.callback(os.close, fd)
    info = os.fstat(fd)
    owners = {os.geteuid()} if parent is not None else {0, os.geteuid()}
    if info.st_uid not in owners or info.st_mode & (0o077 if private else 0o022):
        raise ValueError(f'unsafe directory owner or mode: {name}')
    return fd


def lookup(fd, name):
    if fd is not None:
        try:
            return os.stat(name, dir_fd=fd, follow_symlinks=False)
        except FileNotFoundError:
            pass
    return None


def remove(fd, name, expected):
    current = lookup(fd, name)
    if not current or not os.path.samestat(current, expected):
        raise ValueError(f'link changed during reconciliation: {name}')
    os.unlink(name, dir_fd=fd)


def publish(state, dest, name):
    # A second hard link to the symlink itself proves ownership even after GC.
    os.link(name, name, src_dir_fd=state, dst_dir_fd=dest, follow_symlinks=False)


def withdraw(state, dest, name, expected):
    # A public name can change after preflight. Move it over our own private
    # placeholder (never a directory), then check the inode before unlinking.
    pending = '.retiring'
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    os.close(os.open(pending, flags, 0o600, dir_fd=state))
    try:
        os.rename(name, pending, src_dir_fd=dest, dst_dir_fd=state)
    except OSError:
        os.unlink(pending, dir_fd=state)
        raise
    try:
        remove(state, pending, expected)
    except (OSError, ValueError):
        # Restore without replacement. A second collision leaves the object
        # in the private registry for manual recovery rather than losing it.
        os.link(pending, name, src_dir_fd=state, dst_dir_fd=dest, follow_symlinks=False)
        os.unlink(pending, dir_fd=state)
        raise


def reconcile(home, scope, wanted):
    with ExitStack() as stack:
        base = directory(stack, None, HOMES)
        user = directory(stack, base, home.name)
        fcntl.flock(user, fcntl.LOCK_EX | fcntl.LOCK_NB)
        registry = f'.foss-plugins-{scope}'
        state = directory(stack, user, registry, optional=True, private=True)
        names = set(wanted)
        if state is not None:
            names.update(os.listdir(state))
        formats = {bundle_format(name) for name in names}
        folded = {name.casefold(): name for name in names}
        if len(folded) != len(names):
            raise ValueError('case conflict between requested or managed bundles')
        # List names through the checked fds; dangling symlinks count too.
        # A link request must check for legacy bundles in every scan folder.
        # Cleanup checks managed names only and leaves unrelated entries alone.
        dest = {}
        for fmt in FORMATS if wanted else formats:
            fd = dest[fmt] = directory(stack, user, '.' + fmt, optional=True)
            if fd is None:
                continue
            for entry in os.listdir(fd):
                key = entry.casefold()
                stem, _, suffix = key.rpartition('.')
                if wanted and stem in LEGACY and suffix in FORMATS:
                    raise ValueError(f'review legacy .{fmt}/{entry} before linking')
                if suffix == fmt and key in folded and folded[key] != entry:
                    raise ValueError(f'unmanaged case conflict: .{fmt}/{entry}')

        # Check the entire plan, including removals, before writing anything.
        changes = []
        for name in sorted(names):
            fmt = bundle_format(name)
            saved = lookup(state, name)
            visible = lookup(dest[fmt], name)
            if visible and not (saved and os.path.samestat(saved, visible)):
                raise ValueError(f'unmanaged destination: .{fmt}/{name}')
            old = None
            if saved:
                if (not stat.S_ISLNK(saved.st_mode) or saved.st_uid != os.geteuid()
                        or saved.st_nlink != (2 if visible else 1)):
                    raise ValueError(f'invalid ownership record: {name}')
                old = os.readlink(name, dir_fd=state)
                root = Path(old).parent.parent.parent
                store_name(root)  # Validate stale records without following their targets.
                if old != str(root / 'lib' / fmt / name):
                    raise ValueError(f'unexpected link target: {name}')
                if visible and old == wanted.get(name):
                    continue
            changes.append((name, fmt, saved, visible, old))
        if not changes:
            return

        if state is None:
            os.mkdir(registry, 0o700, dir_fd=user)
            state = directory(stack, user, registry, private=True)
        for fmt in formats:
            if dest[fmt] is None and any(n.endswith('.' + fmt) for n in wanted):
                os.mkdir('.' + fmt, 0o700, dir_fd=user)
                dest[fmt] = directory(stack, user, '.' + fmt)

        # Reverse completed operations on error. Neither publish nor undo replaces a path.
        with ExitStack() as undo:
            for name, fmt, saved, visible, old in changes:
                if visible:
                    withdraw(state, dest[fmt], name, visible)
                    undo.callback(publish, state, dest[fmt], name)
                if saved:
                    remove(state, name, saved)
                    undo.callback(os.symlink, old, name, dir_fd=state)
                if name in wanted:
                    os.symlink(wanted[name], name, dir_fd=state)
                    new = lookup(state, name)
                    undo.callback(remove, state, name, new)
                    publish(state, dest[fmt], name)
                    undo.callback(withdraw, state, dest[fmt], name, new)
            undo.pop_all()


def main(args):
    scope, *outputs = args
    if scope == 'nixos':
        name, raw_home, *outputs = outputs
    elif scope == 'standalone':
        name, raw_home = None, os.environ.get('HOME', '')
    else:
        raise ValueError('unknown link manager')
    if not outputs or ('--cleanup' in outputs and outputs != ['--cleanup']):
        raise ValueError('supply selected store outputs or --cleanup alone')
    home = Path(raw_home)
    if (str(home) != raw_home or home.parent != HOMES
            or not re.fullmatch(r'[a-zA-Z_][a-zA-Z0-9_.-]*', home.name)):
        raise ValueError('expected a direct home directory under /home')
    uid = os.geteuid()
    if uid < 1000 or uid == 65534 or uid != os.getuid() or os.getegid() == 0:
        raise ValueError('run as a normal, unprivileged user')
    account = pwd.getpwuid(uid)
    if (account.pw_dir != raw_home or account.pw_gid != os.getegid()
            or (name is not None and name != account.pw_name)):
        raise ValueError('target does not match the current account')
    wanted = {} if outputs == ['--cleanup'] else sources(outputs, scope == 'standalone')
    reconcile(home, scope, wanted)


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except (KeyError, OSError, ValueError) as error:
        sys.exit(f'foss-plugins: {error}')
