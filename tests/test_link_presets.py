"""Offline fixtures only. No real account, Nix output, policy, activation or plugin."""

from contextlib import redirect_stderr
from copy import deepcopy
import fcntl
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('presets', ROOT / 'modules/link-presets.py')
presets = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(presets)
DEFAULT = '~/.cache/jee-mj/foss-plugins/fixture/'


def snapshot(root):
    def record(path):
        info = path.lstat()
        return (info.st_dev, info.st_ino, info.st_nlink, info.st_mode,
                os.readlink(path) if path.is_symlink() else path.read_bytes() if path.is_file() else None)
    return {str(path.relative_to(root)): record(path) for path in root.rglob('*')}


class Presets(unittest.TestCase):
    def setUp(self):
        self.assertEqual(presets.REVIEWED, {})
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.homes = self.base / 'homes'
        self.home = self.homes / 'custom'
        self.other = self.homes / 'other'
        self.store = self.base / 'store'
        self.policies = self.base / 'policies'
        for path in (self.homes, self.home, self.other, self.store, self.policies):
            path.mkdir(mode=0o700)
        self.addCleanup(self.restore_permissions)
        self.root = self.home / DEFAULT[2:]
        self.registry = self.home / presets.REGISTRY
        self.current = self.policies / 'alice.json'
        self.user = dict(name='alice', uid=os.getuid(), group='artists', home=str(self.home))
        self.passwd = SimpleNamespace(pw_name='alice', pw_dir=str(self.home), pw_uid=os.getuid(), pw_gid=os.getgid())
        self.enterContext(patch.multiple(presets, HOMES=self.homes, STORE=self.store,
                                         SYSTEM_UID=os.getuid(), POLICIES=self.policies, REVIEWED={}))
        self.enterContext(patch.object(presets.pwd, 'getpwnam', return_value=self.passwd))
        self.enterContext(patch.object(presets.pwd, 'getpwuid', return_value=self.passwd))
        self.all_users = self.enterContext(patch.object(presets.pwd, 'getpwall', return_value=[self.passwd]))
        group = SimpleNamespace(gr_gid=os.getgid())
        self.enterContext(patch.object(presets.grp, 'getgrnam', return_value=group))
        self.enterContext(patch.object(os, 'getgroups', return_value=[]))
        self.enterContext(patch.dict(os.environ, HOME=str(self.other)))
        self.serial = 0
        self.err = self.enterContext(redirect_stderr(io.StringIO()))
        self.one = self.inventory({'Kit/A.bank': b'alpha', "Kit/B's.bank": b'beta', 'C.bank': b'gamma'})
        self.factory = Path(self.one['output']) / self.one['manifest']['root']
        self.a = self.root / 'Kit/A.bank'

    def restore_permissions(self):
        for path in [self.base, *self.base.rglob('*')]:
            if not path.is_symlink() and path.is_dir():
                path.chmod(0o700)

    def tearDown(self):
        self.assertEqual(list(self.other.iterdir()), [])

    def inventory(self, rows, label='one', product='fixture', *, kind='bank', formats=('LV2', 'Standalone')):
        output = self.store / ('0' * 32 + '-' + label)
        root = 'share/fixture/banks'
        files = []
        for relative, data in rows.items():
            file = output / root / relative
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(data)
            file.chmod(0o444)
            files.append(dict(path=relative, kind=kind, size=len(data),
                              sha256=hashlib.sha256(data).hexdigest(), notice='LICENSE'))
        for folder in [output, *output.rglob('*')]:
            if folder.is_dir():
                folder.chmod(0o555)
        manifest = dict(schema=1, product=product, selector='suite', formats=list(formats),
                        root=root, files=files)
        presets.REVIEWED[product] = presets.fingerprint(manifest)
        return dict(output=str(output), manifest=manifest, path=DEFAULT)

    def policy(self, data=None, *, cleanup=(), extra=None):
        bindings = {} if cleanup else {'fixture': data if data is not None else self.one}
        if extra:
            bindings.update(extra)
        for product, value in bindings.items():
            token = presets.fingerprint(dict(user=self.user, product=product, data=value))
            bindings[product] = dict(value, generation=token)
        return dict(schema=1, user=self.user, bindings=bindings, cleanup=list(cleanup))

    def stage(self, policy, *, active=True):
        self.serial += 1
        path = self.store / ('1' * 32 + f'-policy-{self.serial}')
        path.write_bytes(presets.encode(policy))
        path.chmod(0o444)
        if active:
            self.current.unlink(missing_ok=True)
            self.current.symlink_to(path)
        return ['nixos', 'alice', str(path)]

    def apply(self, data=None, **options):
        presets.main(self.stage(self.policy(data, **options)))

    def reject(self, policy, pattern=None):
        before = snapshot(self.home)
        with self.assertRaisesRegex((ValueError, OSError, presets.Blocked), pattern or '.*'):
            presets.main(self.stage(policy))
        self.assertEqual(snapshot(self.home), before)

    def test_no_production_pins_or_standalone_route(self):
        self.assertEqual(list(presets.REVIEWED), ['fixture'])
        for key in ('downspout-drumgen', 'amsynth', 'space-dust-synthesizer', 'vaporizer2', 'unknown'):
            policy = self.policy()
            policy['bindings'][key] = policy['bindings'].pop('fixture')
            self.reject(policy, 'unsupported')
            self.reject(self.policy(cleanup=[key]), 'unsupported')
        self.reject(dict(self.policy(), bindings={}))
        self.reject(self.policy(cleanup=['fixture', 'fixture']))
        self.reject(dict(self.policy(), cleanup=['fixture']))
        for args in ([], ['standalone', 'alice', 'ignored'], ['nixos', 'alice', str(self.home)]):
            with self.assertRaises(ValueError):
                presets.main(args)
        self.assertEqual(snapshot(self.home), {})

    def test_exact_leaf_symlinks_proof_and_idempotence(self):
        self.apply()
        self.assertEqual(self.registry.stat().st_mode & 0o777, 0o700)
        first = json.loads((self.registry / '00000001.intent').read_bytes())
        proof = json.loads((self.registry / '00000001.commit').read_bytes())
        self.assertEqual(first['owner']['uid'], os.getuid())
        self.assertEqual(first['generation'], self.policy()['bindings']['fixture']['generation'])
        self.assertEqual(first['manifest'], presets.fingerprint(self.one['manifest']))
        self.assertEqual(first['collisions'], [])
        self.assertEqual(proof['intent'], presets.fingerprint(first))
        self.assertEqual(proof['directory'], presets.identity(self.root.lstat()))
        self.assertEqual(len(first['links']), 3)
        for row in self.one['manifest']['files']:
            leaf = row['path']
            public = self.root / leaf
            saved = self.registry / presets.anchor(first, leaf)
            self.assertFalse(public.parent.is_symlink())
            self.assertTrue(public.is_symlink())
            self.assertEqual(public.readlink(), self.factory / leaf)
            self.assertEqual(public.lstat().st_nlink, 2)
            self.assertTrue(os.path.samestat(saved.lstat(), public.lstat()))
            self.assertEqual(proof['inodes'][leaf], presets.identity(public.lstat()))
            self.assertEqual(first['links'][leaf]['sha256'], row['sha256'])
        save = self.root / 'new user bank'
        save.write_text('saved')
        before = snapshot(self.home)
        self.apply()
        self.assertEqual(snapshot(self.home), before)
        self.assertEqual(save.read_text(), 'saved')

    def test_full_size_fixture_links_only_preset_leaves(self):
        # Shape only. Never install a production pin, path or byte payload.
        for table, prefix, count, kind, formats in [
            ('amsynth/runtime.tsv', 'banks/', 28, 'bank', ('LV2', 'Standalone')),
            ('space-dust-synthesizer/factory-presets.tsv', '', 52, 'preset', ('Standalone', 'VST3')),
        ]:
            names = [line.split('\t')[2] for line in (ROOT / 'pkgs' / table).read_text().splitlines()]
            files = [name.removeprefix(prefix) for name in names if name.startswith(prefix)]
            self.assertEqual(len(files), count)
            self.assertFalse(any('/' in f for f in files))
            label = f'fixture-{count}'
            data = self.inventory({f: f'synthetic {n}'.encode() for n, f in enumerate(files)}, label,
                                  kind=kind, formats=formats)
            data['path'] = f'~/Audio/{label}'
            self.apply(data)
            folder = self.home / 'Audio' / label
            self.assertFalse(folder.is_symlink())
            self.assertEqual({file.name for file in folder.iterdir()}, set(files))
            for leaf in files:
                self.assertEqual((folder / leaf).readlink(), Path(data['output']) / data['manifest']['root'] / leaf)
            (folder / 'my save').write_text('retained')
            before = snapshot(self.home)
            self.apply(data)
            self.assertEqual(snapshot(self.home), before)

    def test_user_collisions_and_blocked_subtree(self):
        names = ['Plain', 'Directory', 'Same', 'Dangling', 'Other', 'Case', 'Keys', 'Blocked/Bank', 'Free']
        data = self.inventory({n: b'x' for n in names}, 'many')
        self.root.mkdir(parents=True)
        for name in ('Plain', 'Blocked', 'CASE', '\u212aeys'):
            (self.root / name).write_text('saved')
        (self.root / 'Directory').mkdir()
        (self.root / 'Same').symlink_to(Path(data['output']) / data['manifest']['root'] / 'Same')
        (self.root / 'Dangling').symlink_to('missing')
        (self.root / 'Other').symlink_to('Plain')
        before = snapshot(self.root)
        self.apply(data)
        self.assertEqual(snapshot(self.root), before | {'Free': snapshot(self.root)['Free']})
        record = json.loads((self.registry / '00000001.intent').read_bytes())
        self.assertEqual(record['collisions'], sorted(names[:-1]))
        self.assertEqual(list(record['links']), ['Free'])
        self.assertIn('preserved collision', self.err.getvalue())
        self.assertEqual((self.root / 'Same').lstat().st_nlink, 1)
        (self.root / 'Plain').rename(self.root / 'User moved')
        self.apply(data)
        self.assertTrue((self.root / 'Plain').is_symlink())
        self.assertEqual((self.root / 'User moved').read_text(), 'saved')

    def test_recreated_same_target_and_extra_hardlink_lose_proof(self):
        self.apply()
        extra = self.home / 'extra'
        os.link(self.a, extra, follow_symlinks=False)
        self.reject(self.policy(), 'ownership')
        extra.unlink()
        target = self.a.readlink()
        self.a.unlink()
        self.a.symlink_to(target)
        self.reject(self.policy(), 'ownership')
        self.reject(self.policy(cleanup=['fixture']), 'ownership')
        self.a.unlink()
        self.a.write_text('user replacement')
        self.reject(self.policy(), 'ownership')
        self.assertEqual(self.a.read_text(), 'user replacement')

    def test_cleanup_audit_no_creation_no_deletion(self):
        self.apply(cleanup=['fixture'])
        self.assertEqual(snapshot(self.home), {})
        self.apply()
        (self.root / 'My bank').write_bytes(b'private')
        before = snapshot(self.home)
        self.apply(cleanup=['fixture'])
        self.assertIn('manual retirement', self.err.getvalue())
        self.assertEqual(snapshot(self.home), before)

    def test_changed_output_requires_new_root_and_rollback_preserves_saves(self):
        self.apply()
        (self.root / 'user').write_text('one')
        before = snapshot(self.root)
        updated = self.inventory({'Kit/A.bank': b'changed', 'Renamed': b'new'}, 'two')
        self.reject(self.policy(updated), 'retirement')
        new = self.home / 'Audio' / 'Preset Banks'
        updated['path'] = str(new) + '/'
        self.apply(updated)
        self.assertEqual((new / 'Kit/A.bank').read_bytes(), b'changed')
        self.assertEqual(snapshot(self.root), before)
        (new / 'user').write_text('two')
        presets.REVIEWED['fixture'] = presets.fingerprint(self.one['manifest'])
        self.apply()
        self.assertEqual((new / 'user').read_text(), 'two')
        self.assertEqual(snapshot(self.root), before)
        latest = json.loads((self.registry / '00000003.intent').read_bytes())
        self.assertEqual(latest['output'], self.one['output'])
        self.assertEqual(latest['folder'], DEFAULT[2:-1])

    def test_cache_eviction_or_identity_change_never_adopted(self):
        self.apply()
        previous = self.home / 'previous'
        self.root.rename(previous)
        self.reject(self.policy(), 'changed managed root')
        self.root.mkdir()
        self.reject(self.policy(), 'changed managed root')
        self.assertTrue((previous / 'Kit/A.bank').is_symlink())

    def test_no_unsafe_destination_or_alias(self):
        for path in ('~', '~/', '~/../x', '~other/bank', 'relative', '/etc/test', '/nix/store/test',
                     str(self.other / 'a'), str(self.home), '~/a//b', '~/x//', '~/.cache/', '~/.vst3/x',
                     '~/bundle.lv2/data', '~/Clap/x', '~/' + presets.REGISTRY, '~/\n', '~/a$HOME',
                     '~/a`x`', '~/a\\b', '~/a/./x', '~/a/../b', '~/a\x00b', '~/a\u0301'):
            with self.subTest(path=path):
                self.reject(self.policy(dict(self.one, path=path)))
        (self.home / 'AUDIO').mkdir()
        self.reject(self.policy(dict(self.one, path='~/Audio/Presets')), 'ambiguous')

    def test_overlap_preflight_including_retained_roots(self):
        second = self.inventory({'Else': b'data'}, 'two', 'second')
        for path in (DEFAULT, DEFAULT + 'more', '~/.cache/jee-mj/', str(self.root.with_name('FIXTURE')),
                     '~/.cache/Jee-MJ/different'):
            self.reject(self.policy(extra={'second': dict(second, path=path)}), 'overlapping')
        self.apply()
        self.reject(self.policy(dict(self.one, path=DEFAULT + 'more')), 'overlapping')

    def test_products_preflight_together_then_manage_only_selected_roots(self):
        second = self.inventory({'Else': b'data'}, 'two', 'second')
        second['path'] = '~/Sound/Other'
        (self.home / 'Sound').symlink_to(self.other)
        self.reject(self.policy(extra={'second': second}), 'indirect')
        self.assertFalse(self.registry.exists())
        (self.home / 'Sound').unlink()
        self.apply(extra={'second': second})
        self.assertEqual((self.home / 'Sound/Other/Else').read_bytes(), b'data')
        self.assertTrue(self.a.is_symlink())
        (self.home / 'Sound').rename(self.home / 'Retained')
        before = snapshot(self.home)
        self.apply()
        self.assertEqual(snapshot(self.home), before)

    def test_symlink_ancestors_unsafe_mode_acl_and_mount(self):
        for path in (self.registry, self.home / '.cache'):
            path.symlink_to(self.other)
            self.reject(self.policy(), 'indirect')
            path.unlink()
        self.root.mkdir(parents=True)
        (self.root / 'Kit').symlink_to(self.other)
        self.reject(self.policy(), 'indirect')
        (self.root / 'Kit').unlink()
        for mode in (0o777, 0o500):
            self.root.chmod(mode)
            self.reject(self.policy(), 'unsafe')
        self.root.chmod(0o700)
        with patch.object(os, 'listxattr', return_value=['system.posix_acl_default']):
            self.reject(self.policy(), 'ACL')
        with patch.object(presets, 'local_mount', return_value=False):
            self.reject(self.policy(), 'filesystem')
        real = presets.mount
        with patch.object(presets, 'mount', side_effect=lambda fd: (0, 0) if os.path.samestat(
                os.fstat(fd), self.root.stat()) else real(fd)):
            self.reject(self.policy(), 'mount')
        real_stat = os.fstat
        def foreign(fd):
            info = real_stat(fd)
            return SimpleNamespace(st_uid=0) if info.st_ino == self.root.stat().st_ino else info
        with patch.object(os, 'fstat', side_effect=foreign):
            self.reject(self.policy(), 'owner')

    def test_account_and_missing_home(self):
        for key, value in [('uid', 0), ('home', str(self.other)), ('name', 'other'), ('group', 'root/other')]:
            policy = self.policy()
            policy['user'] = dict(self.user, **{key: value})
            self.reject(policy, 'identity|account')
        with patch.object(os, 'geteuid', return_value=0):
            self.reject(self.policy(), 'unprivileged')
        with patch.object(os, 'getgroups', return_value=[1234]):
            self.reject(self.policy(), 'unprivileged')
        self.all_users.return_value.append(SimpleNamespace(pw_name='alias', pw_dir=str(self.home), pw_uid=3000))
        self.reject(self.policy(), 'ambiguous')
        self.all_users.return_value.pop()
        self.home.rmdir()
        self.reject(self.policy())
        self.assertFalse(self.home.exists())
        self.home.symlink_to(self.other)
        self.reject(self.policy())

    def test_current_policy_and_generation_required(self):
        self.apply()
        before = snapshot(self.home)
        old = self.stage(self.policy())
        self.stage(self.policy(dict(self.one, path='~/Another')))
        with self.assertRaisesRegex(ValueError, 'inactive'):
            presets.main(old)
        self.current.unlink()
        with self.assertRaises(FileNotFoundError):
            presets.main(old)
        stale = self.policy()
        stale['bindings']['fixture']['path'] = '~/new'
        self.reject(stale, 'stale')
        self.assertEqual(snapshot(self.home), before)

    def test_manifest_shape_review_and_paths(self):
        for key, value in [('schema', 2), ('product', 'else'), ('selector', 'other'), ('root', '../out'),
                           ('formats', ['unknown']), ('formats', ['LV2', 'LV2']), ('files', []), ('extra', 1)]:
            data = deepcopy(self.one)
            data['manifest'][key] = value
            self.reject(self.policy(data))
        for key, value in [('size', True), ('sha256', 'A' * 64), ('kind', 'skin'), ('notice', ''),
                           ('path', '../bad'), ('path', 'Kit'), ('path', 'kit/Z'), ('path', 'C.bank'),
                           ('path', '*.bank'), ('path', '/absolute')]:
            data = deepcopy(self.one)
            data['manifest']['files'][0][key] = value
            presets.REVIEWED['fixture'] = presets.fingerprint(data['manifest'])
            self.reject(self.policy(data))

    def test_factory_integrity_and_no_extension_discovery(self):
        for output in ('/tmp/output', str(self.store / 'bad'), self.one['output'] + '/', self.one['output'] + '/sub'):
            self.reject(self.policy(dict(self.one, output=output)), 'store output')
        root = self.factory
        root.chmod(0o755)
        self.reject(self.policy(), 'immutable')
        extra = root / 'extra.bank'
        extra.touch(mode=0o444)
        root.chmod(0o555)
        self.reject(self.policy(), 'extra')
        root.chmod(0o755)
        extra.unlink()
        c = root / 'C.bank'
        c.unlink()
        root.chmod(0o555)
        self.reject(self.policy(), 'missing')
        root.chmod(0o755)
        c.symlink_to('Kit/A.bank')
        root.chmod(0o555)
        self.reject(self.policy(), 'indirect')
        root.chmod(0o755)
        c.unlink()
        c.write_bytes(b'other')
        root.chmod(0o555)
        self.reject(self.policy(), 'immutable')
        c.chmod(0o444)
        self.reject(self.policy(), 'changed')
        root.chmod(0o755)
        c.unlink()
        c.write_bytes(b'gamma')
        c.chmod(0o444)
        (root / 'Kit').chmod(0o755)
        (root / 'Kit').rename(self.base / 'Kit')
        (root / 'Kit').symlink_to(self.base / 'Kit')
        root.chmod(0o555)
        self.reject(self.policy())
        Path(self.one['output']).rename(self.store / 'missing')
        self.reject(self.policy())

    def test_lock_and_registry_collision(self):
        fd = os.open(self.home, os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            with self.assertRaises(BlockingIOError):
                self.apply()
        finally:
            os.close(fd)
        self.registry.mkdir(mode=0o700)
        (self.registry / 'saved').write_text('mine')
        self.reject(self.policy())
        self.assertFalse(self.root.exists())

    def test_interruption_after_first_publication_is_not_replayed(self):
        link = os.link
        def fail(key, name, **kwargs):
            if name == "B's.bank":
                raise OSError('interrupted')
            link(key, name, **kwargs)
        with patch.object(os, 'link', side_effect=fail), self.assertRaisesRegex(OSError, 'interrupted'):
            self.apply()
        self.assertTrue(self.a.is_symlink())
        self.assertFalse((self.registry / '00000001.commit').exists())
        self.reject(self.policy(), 'pending')
        self.reject(self.policy(cleanup=['fixture']), 'pending')

    def test_no_replace_publication_and_manual_only_recovery(self):
        link = os.link
        def insert(key, name, **kwargs):
            self.a.write_text('saved concurrently')
            link(key, name, **kwargs)
        with patch.object(os, 'link', side_effect=insert), self.assertRaises(FileExistsError):
            self.apply()
        self.assertEqual(self.a.read_text(), 'saved concurrently')
        self.reject(self.policy(), 'pending')

    def test_unsupported_hardlinks_never_fall_back_to_a_copy(self):
        with patch.object(os, 'link', side_effect=OSError('no hardlinks')), self.assertRaises(OSError):
            self.apply()
        self.assertFalse(self.a.is_symlink())
        self.assertFalse(self.a.exists())
        self.reject(self.policy(), 'pending')

    def test_changed_ledger_or_private_anchor_stops(self):
        self.apply()
        commit = self.registry / '00000001.commit'
        original = commit.read_bytes()
        commit.write_bytes(b'{}')
        self.reject(self.policy())
        commit.write_bytes(original)
        commit.chmod(0o644)
        self.reject(self.policy(), 'unsafe')
        commit.chmod(0o600)
        next(self.registry.glob('link-*')).unlink()
        self.reject(self.policy(), 'partial')


if __name__ == '__main__':
    unittest.main()
