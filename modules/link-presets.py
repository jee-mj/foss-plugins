"""NixOS factory preset publication, never bundle discovery or user-data removal.

Policy and inventory are immutable. The unprivileged registry is append-only:
NNNNNNNN.intent precedes any publication, NNNNNNNN.commit seals its descriptor.
A missing commit, changed identity or uncertain retirement means manual review.
"""

from contextlib import ExitStack, contextmanager
import fcntl
import grp
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import stat
import sys
import unicodedata


HOMES = Path('/home')
STORE = Path('/nix/store')
POLICIES = Path('/etc/foss-plugins/presets')
SYSTEM_UID = 0
REGISTRY = '.foss-plugins-presets-v1'
# Independent exact inventory pins (product -> canonical v1 SHA-256). Nothing
# is supported until its recipe, rights and runtime adapter pass review.
REVIEWED = {}
ACCOUNT = re.compile(r'[a-zA-Z_][a-zA-Z0-9_.-]*')
PRODUCT = re.compile(r'[a-z][a-z0-9-]{0,63}')
DIGEST = re.compile(r'[0-9a-f]{64}')
OUTPUT = re.compile(r'[0-9a-df-np-sv-z]{32}-[a-zA-Z0-9+._?=-]+')
COMPONENT = re.compile(r"[a-zA-Z0-9_+.'(), -]{1,255}")
SCAN = re.compile(r'(?:.*\.)?(?:vst|vst3|lv2|clap|ladspa|dssi)', re.I)
MAX_JSON = 8 * 1024 * 1024


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, keys):
    require(isinstance(obj, dict) and obj.keys() == set(keys.split()), 'invalid record fields')


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()


def fingerprint(value):
    return hashlib.sha256(encode(value)).hexdigest()


def fold(name):
    return unicodedata.normalize('NFC', name.casefold())


def components(path):
    parts = path.split('/')
    require(len(path) <= 1024 and len(parts) <= 16 and all(
        COMPONENT.fullmatch(s) and s == s.strip(' .') for s in parts
    ), 'unsafe relative path')
    return parts


def destination(home, raw):
    prefix = '~/' if raw.startswith('~/') else home + '/'
    require(raw.startswith(prefix), 'expected a subdirectory of the declared home')
    relative = raw[len(prefix):].removesuffix('/')
    parts = components(relative.removeprefix('.cache/'))
    require(not any(SCAN.fullmatch(s) for s in parts), 'reserved scan root')
    return relative


def store_name(raw):
    path = Path(raw)
    require(str(path) == raw and path.parent == STORE and OUTPUT.fullmatch(path.name),
            'expected a direct immutable store output')
    return path.name


def validate_manifest(product, manifest):
    fields(manifest, 'schema product selector formats root files')
    formats, files = manifest['formats'], manifest['files']
    require(type(manifest['schema']) is int and manifest['schema'] == 1
            and PRODUCT.fullmatch(product) and manifest['product'] == product
            and PRODUCT.fullmatch(manifest['selector']) and isinstance(formats, list)
            and len(formats) == len(set(formats)) and 0 < len(formats)
            and set(formats) <= {'LV2', 'VST3', 'CLAP', 'Standalone'}
            and isinstance(files, list) and 0 < len(files) <= 1024, 'invalid inventory')
    components(manifest['root'])
    tree = {}
    seen = {}
    for f in files:
        fields(f, 'kind path size sha256 notice')
        require(f['kind'] in ('bank', 'preset', 'template') and DIGEST.fullmatch(f['sha256'])
                and type(f['size']) is int and 0 < f['size'] <= 67108864, 'invalid preset metadata')
        components(f['notice'])
        parts = components(f['path'])
        parent = tree
        for i, part in enumerate(parts):
            path = '/'.join(parts[:i + 1])
            kind = 'leaf' if i == len(parts) - 1 else 'directory'
            require(seen.setdefault(fold(path), (path, kind)) == (path, kind), 'ambiguous inventory')
            if kind == 'leaf':
                require(part not in parent, 'duplicate factory leaf')
                parent[part] = f
            else:
                parent = parent.setdefault(part, {})
    require(REVIEWED.get(product) == fingerprint(manifest), 'unsupported or unreviewed inventory')
    return tree


def account(name, user):
    fields(user, 'name uid group home')
    uid, gid = os.geteuid(), os.getegid()
    require(1000 <= uid != 65534 and gid != 0 and os.getresuid() == (uid,) * 3
            and os.getresgid() == (gid,) * 3 and not os.getgroups(), 'require unprivileged setpriv account')
    home = Path(user['home'])
    require(name == user['name'] and name != 'root' and ACCOUNT.fullmatch(name)
            and (user['uid'] is None or (type(user['uid']) is int and user['uid'] == uid))
            and user['group'] != 'root' and ACCOUNT.fullmatch(user['group'])
            and home.parent == HOMES and ACCOUNT.fullmatch(home.name) and str(home) == user['home'],
            'invalid declared identity')
    record = pwd.getpwnam(name)
    require(record.pw_name == name and record.pw_uid == uid and record.pw_gid == gid and record.pw_dir == str(home)
            and pwd.getpwuid(uid) == record and grp.getgrnam(user['group']).gr_gid == gid
            and [p for p in pwd.getpwall() if p.pw_uid == uid or p.pw_name == name
                 or fold(p.pw_dir.rstrip('/')) == fold(str(home))] == [record],
            'ambiguous or changed account')
    return home


@contextmanager
def directory(parent, name):
    fd = os.open(name, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY, dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)


@contextmanager
def base(path):
    # The only production anchors are /home and /nix/store. Check /nix too.
    with directory(None, path.parent) as parent, directory(parent, path.name) as fd:
        for handle in (parent, fd):
            info = os.fstat(handle)
            forbidden = 0o002 if handle == fd and path == STORE and info.st_mode & stat.S_ISVTX else 0o022
            require(info.st_uid == SYSTEM_UID and not info.st_mode & forbidden, 'unsafe system anchor')
        yield fd


def mount(fd):
    with open(f'/proc/self/fdinfo/{fd}', encoding='ascii') as info:
        for line in info:
            if line.startswith('mnt_id:'):
                return os.fstat(fd).st_dev, int(line.split()[1])
    raise ValueError('cannot verify mount')


def local_mount(mount_id):
    # No assumptions about network, FUSE or case-insensitive foreign mounts.
    with open('/proc/self/mountinfo', 'rb') as mounts:
        for line in mounts:
            if int(line.split(b' ', 1)[0]) == mount_id:
                kind = line.split(b' - ', 1)[1].split(b' ', 1)[0]
                return kind in (b'ext4', b'xfs', b'btrfs', b'tmpfs', b'overlay')
    return False


def identity(info):
    return [info.st_dev, info.st_ino]


def lookup(fd, name):
    try:
        return os.stat(name, dir_fd=fd, follow_symlinks=False)
    except FileNotFoundError:
        return None


def immutable(fd, store):
    info = os.fstat(fd)
    require(info.st_uid == SYSTEM_UID and not info.st_mode & 0o222 and mount(fd) == mount(store),
            'not an immutable store member')


@contextmanager
def regular(parent, name):
    before = lookup(parent, name)
    require(before and stat.S_ISREG(before.st_mode), 'missing or indirect file')
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
    with os.fdopen(fd, 'rb') as stream:
        require(os.path.samestat(os.fstat(fd), before), 'file changed during verification')
        yield stream


def read_json(parent, name, *, policy=False):
    with regular(parent, name) as f:
        fd = f.fileno()
        info = os.fstat(fd)
        if policy:
            immutable(fd, parent)
        else:
            require(info.st_uid == os.geteuid() and stat.S_IMODE(info.st_mode) == 0o600
                    and info.st_nlink == 1, 'unsafe private record')
        require(info.st_size <= MAX_JSON, 'oversized record')
        raw = f.read(MAX_JSON + 1)
        value = json.loads(raw)
        require(raw == encode(value), 'noncanonical or duplicate JSON')
        return value


def verify_sources(store, output, manifest, tree):
    def visit(fd, expected):
        require(set(os.listdir(fd)) == expected.keys(), 'missing or extra factory members')
        for name, row in expected.items():
            if isinstance(row.get('path'), str):
                with regular(fd, name) as f:
                    immutable(f.fileno(), store)
                    require(os.fstat(f.fileno()).st_size == row['size']
                            and hashlib.file_digest(f, 'sha256').hexdigest() == row['sha256'],
                            'changed factory file')
            else:
                with directory(fd, name) as child:
                    immutable(child, store)
                    visit(child, row)

    with ExitStack() as stack:
        parent = store
        for part in [store_name(output), *components(manifest['root'])]:
            parent = stack.enter_context(directory(parent, part))
            immutable(parent, store)
        visit(parent, tree)


def private_dir(fd, filesystem, *, private=False):
    info = os.fstat(fd)
    require(info.st_uid == os.geteuid() and info.st_mode & 0o700 == 0o700
            and (stat.S_IMODE(info.st_mode) == 0o700 if private else not info.st_mode & 0o022)
            and not os.fstatvfs(fd).f_flag & os.ST_RDONLY and mount(fd) == filesystem
            and not any('acl' in attr.lower() for attr in os.listxattr(fd)),
            'unsafe owner, permissions, ACL or mount')
    return identity(info)


def alias(fd, name):
    return any(entry != name and fold(entry) == fold(name) for entry in os.listdir(fd))


class Blocked(Exception):
    """A user file blocks a publisher subdirectory, not a request to replace it."""


class Home:
    """Keep no-follow directory identities across preflight and publication."""

    def __init__(self, parent, name, fd, check_policy):
        self.parent, self.name, self.fd = parent, name, fd
        self.check_policy = check_policy
        self.filesystem = mount(fd)
        require(local_mount(self.filesystem[1]), 'unverified home filesystem')
        self.id = private_dir(fd, self.filesystem, private=True)
        self.seen = {}
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def check(self):
        self.check_policy()
        info = lookup(self.parent, self.name)
        require(info and identity(info) == self.id, 'home changed')
        private_dir(self.fd, self.filesystem, private=True)

    def check_registry(self, state):
        with self.walk([REGISTRY]) as current:
            require(current is not None and os.path.samestat(os.fstat(state), os.fstat(current)),
                    'registry changed')

    @contextmanager
    def walk(self, path, *, create=False):
        self.check()
        with ExitStack() as stack:
            fd = self.fd
            key = ()
            for part in path:
                key += (part,)
                require(not alias(fd, part), 'ambiguous directory name')
                info = lookup(fd, part)
                current = identity(info) if info else None
                require(not create or not info or key in self.seen, 'unexpected directory')
                require(self.seen.setdefault(key, current) == current, 'directory changed')
                if info is None:
                    if not create:
                        yield None
                        return
                    os.mkdir(part, 0o700, dir_fd=fd)
                    os.fsync(fd)
                    self.seen[key] = identity(lookup(fd, part))
                elif not stat.S_ISDIR(info.st_mode):
                    require(not stat.S_ISLNK(info.st_mode), 'indirect directory')
                    raise Blocked
                fd = stack.enter_context(directory(fd, part))
                require(private_dir(fd, self.filesystem, private=part == REGISTRY) == self.seen[key],
                        'directory changed')
            yield fd


def write_once(fd, name, value):
    raw = encode(value)
    require(len(raw) <= MAX_JSON, 'oversized private record')
    handle = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=fd)
    with os.fdopen(handle, 'wb') as f:
        f.write(raw)
        f.flush()
        os.fsync(handle)
    os.fsync(fd)


def anchor(plan, leaf):
    return 'link-' + fingerprint([plan['product'], plan['folder'], leaf])


def read_ledger(fd, owner):
    if fd is None:
        return []
    require(read_json(fd, 'owner.json') == owner, 'wrong registry owner')
    names = set(os.listdir(fd))
    expected = {'owner.json'}
    history = []
    while True:
        seq = f'{len(history) + 1:08d}'
        intent, commit = seq + '.intent', seq + '.commit'
        if intent not in names:
            break
        require(commit in names, 'pending transaction; manual review required')
        expected.update((intent, commit))
        plan = read_json(fd, intent)
        proof = read_json(fd, commit)
        fields(plan, 'schema owner product folder output root manifest generation links collisions')
        fields(proof, 'intent directory inodes')
        require(plan['schema'] == 1 and plan['owner'] == owner and PRODUCT.fullmatch(plan['product'])
                and DIGEST.fullmatch(plan['manifest']) and DIGEST.fullmatch(plan['generation'])
                and proof['intent'] == fingerprint(plan) and plan['links'].keys() == proof['inodes'].keys()
                and destination(owner['home'], '~/' + plan['folder']) == plan['folder'], 'invalid generation')
        store_name(plan['output'])
        components(plan['root'])
        for leaf, row in plan['links'].items():
            fields(row, 'target sha256')
            components(leaf)
            require(row['target'] == '/'.join((plan['output'], plan['root'], leaf))
                    and DIGEST.fullmatch(row['sha256']), 'invalid managed target')
            expected.add(anchor(plan, leaf))
        history.append((plan, proof))
    require(names == expected, 'partial or foreign registry; manual review required')
    return history


def symlink_id(fd, name, target, count):
    info = lookup(fd, name)
    require(info and stat.S_ISLNK(info.st_mode) and info.st_uid == os.geteuid()
            and info.st_nlink == count and os.readlink(name, dir_fd=fd) == target,
            'lost symlink ownership; manual review required')
    return identity(info)


def prove(home, state, plan, proof):
    root = plan['folder'].split('/')
    with home.walk(root) as fd:
        require(fd is not None and identity(os.fstat(fd)) == proof['directory'], 'changed managed root')
    for leaf, row in plan['links'].items():
        *parents, name = components(leaf)
        with home.walk(root + parents) as fd:
            require(fd is not None and not alias(fd, name)
                    and symlink_id(fd, name, row['target'], 2) == proof['inodes'][leaf]
                    == symlink_id(state, anchor(plan, leaf), row['target'], 2),
                    'changed managed link; manual review required')


def preflight(home, owner, product, binding, previous):
    manifest = binding['manifest']
    folder = destination(owner['home'], binding['path'])
    root = folder.split('/')
    with home.walk(root):
        pass
    wanted = {row['path']: {'sha256': row['sha256'], 'target': '/'.join(
        (binding['output'], manifest['root'], row['path']))} for row in manifest['files']}
    managed = previous['links'] if previous else {}
    # Linux has no conditional unlink-by-inode in a live user directory.
    # Require a new non-overlapping root or manual retirement, even on upgrade.
    require(all(wanted.get(k) == v for k, v in managed.items()), 'manual retirement required')
    collisions = []
    for leaf in wanted.keys() - managed.keys():
        *parents, name = components(leaf)
        try:
            with home.walk(root + parents) as fd:
                if fd is not None and (lookup(fd, name) or alias(fd, name)):
                    collisions.append(leaf)
        except Blocked:
            collisions.append(leaf)
    for leaf in collisions:
        del wanted[leaf]
    return dict(schema=1, owner=owner, product=product, folder=folder, output=binding['output'],
                root=manifest['root'], manifest=fingerprint(manifest), generation=binding['generation'],
                links=wanted, collisions=sorted(collisions))


def publish(home, state, seq, plan, old):
    home.check_registry(state)
    write_once(state, seq + '.intent', plan)
    root = plan['folder'].split('/')
    with home.walk(root, create=True) as fd:
        root_id = identity(os.fstat(fd))
    inodes = old['inodes'].copy() if old else {}
    for leaf, row in plan['links'].items():
        if leaf in inodes:
            continue
        *parents, name = components(leaf)
        key = anchor(plan, leaf)
        home.check_registry(state)
        os.symlink(row['target'], key, dir_fd=state)
        os.fsync(state)
        with home.walk(root + parents, create=True) as fd:
            require(not alias(fd, name) and not lookup(fd, name), 'late collision')
            inodes[leaf] = symlink_id(state, key, row['target'], 1)
            # linkat without AT_SYMLINK_FOLLOW publishes the symlink inode,
            # never the factory inode. EEXIST is a hard stop, not a retry.
            os.link(key, name, src_dir_fd=state, dst_dir_fd=fd, follow_symlinks=False)
            os.fsync(fd)
    proof = dict(intent=fingerprint(plan), directory=root_id, inodes=inodes)
    prove(home, state, plan, proof)
    home.check_registry(state)
    require(read_json(state, seq + '.intent') == plan, 'changed intent')
    write_once(state, seq + '.commit', proof)


def separate(left, right):
    for a, b in zip(left.split('/'), right.split('/')):
        if fold(a) != fold(b):
            return True
        if a != b:  # Ambiguous ancestor even when the leaves differ.
            return False
    return False  # Identical roots or one contains the other.


def reconcile(home, policy):
    owner = dict(manager='nixos-v1', name=policy['user']['name'], home=policy['user']['home'],
                 uid=os.geteuid(), gid=os.getegid(), directory=home.id)
    installs, cleanup = policy['bindings'], policy['cleanup']
    changes = []
    with home.walk([REGISTRY]) as state:
        history = read_ledger(state, owner)
        latest, retained = {}, {}
        for plan, proof in history:
            product = plan['product']
            latest[product] = plan
            retained[product, plan['folder']] = (plan, proof)
        roots = set(retained)
        for (product, _), record in retained.items():
            if product in installs or product in cleanup:
                prove(home, state, *record)
                if product in cleanup:
                    print(f'{product}: verified retained links; manual retirement only', file=sys.stderr)
        for product, binding in installs.items():
            folder = destination(owner['home'], binding['path'])
            for key, path in roots:
                if (key, path) != (product, folder):
                    require(separate(path, folder), 'overlapping or ambiguous managed roots')
            roots.add((product, folder))
            previous, proof = retained.get((product, folder), (None, None))
            plan = preflight(home, owner, product, binding, previous)
            for leaf in plan['collisions']:
                print(f'{product}: preserved collision: {leaf}', file=sys.stderr)
            if latest.get(product) != plan:
                changes.append((plan, proof))
        new = state is None
    if changes:
        with home.walk([REGISTRY], create=True) as state:
            if new:
                write_once(state, 'owner.json', owner)
            for seq, (plan, proof) in enumerate(changes, len(history) + 1):
                publish(home, state, f'{seq:08d}', plan, proof)


def main(args):
    require(len(args) == 3 and args[0] == 'nixos', 'expected a NixOS user and immutable policy')
    _, name, path = args
    require(ACCOUNT.fullmatch(name), 'invalid account name')
    with base(STORE) as store:
        policy = read_json(store, store_name(path), policy=True)
        fields(policy, 'schema user bindings cleanup')
        user, bindings, cleanup = policy['user'], policy['bindings'], policy['cleanup']
        require(type(policy['schema']) is int and policy['schema'] == 1
                and isinstance(bindings, dict) and isinstance(cleanup, list)
                and (bindings or cleanup) and len(cleanup) == len(set(cleanup))
                and not set(cleanup).intersection(bindings)
                and set(cleanup).union(bindings) <= REVIEWED.keys(), 'unsupported or ambiguous policy')
        home = account(name, user)

        def check_policy():
            if bindings:
                require(os.path.samefile(POLICIES / (name + '.json'), path), 'inactive system policy')

        check_policy()
        for product, binding in bindings.items():
            fields(binding, 'path output manifest generation')
            data = {key: binding[key] for key in ('path', 'output', 'manifest')}
            require(binding['generation'] == fingerprint(dict(user=user, product=product, data=data)),
                    'stale policy generation')
            destination(str(home), binding['path'])
            tree = validate_manifest(product, binding['manifest'])
            verify_sources(store, binding['output'], binding['manifest'], tree)
    with base(HOMES) as parent, directory(parent, home.name) as fd:
        reconcile(Home(parent, home.name, fd, check_policy), policy)


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except (KeyError, TypeError, ValueError, AttributeError, OSError, Blocked) as error:
        sys.exit(f'foss-plugins presets: {error or "blocked directory"}')
