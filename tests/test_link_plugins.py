"""Local link-manager fixtures only. No activation, Nix commands or plugin code."""

import fcntl
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('links', ROOT / 'modules/link-plugins.py')
links = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(links)


class Links(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.home = self.base / 'alice'
        self.home.mkdir(mode=0o700)
        self.store = self.base / 'store'
        account = SimpleNamespace(pw_name='alice', pw_dir=str(self.home), pw_gid=os.getegid())
        self.enterContext(patch.multiple(links, HOMES=self.base, STORE=self.store))
        self.enterContext(patch.object(links.pwd, 'getpwuid', return_value=account))
        self.enterContext(patch.dict(os.environ, HOME=str(self.home)))
        self.one = self.package('setekh-0.0.1', 'Setekh.vst3', 'Setekh.lv2', 'Setekh.clap')
        self.two = self.package('ripplerx-1.5.19', 'RipplerX.vst3', 'RipplerX.lv2')
        self.vst = self.home / '.vst3'
        self.link = self.vst / 'Setekh.vst3'
        self.state = self.home / '.foss-plugins-nixos'

    def package(self, label, *names):
        root = self.store / ('0' * 32 + '-' + label)
        for name in names:
            path = root / 'lib' / name.rsplit('.', 1)[1] / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if name.endswith('.clap'):
                path.touch()
            else:
                path.mkdir()
        return str(root)

    def apply(self, *args):
        links.main(['nixos', 'alice', str(self.home), *args])

    def test_reconcile_rollback_and_cleanup(self):
        self.apply(self.one, self.two)
        before = self.link.lstat()
        self.apply(self.one, self.two)
        self.assertEqual(before.st_ino, self.link.lstat().st_ino)
        self.assertEqual(before.st_uid, os.getuid())
        self.assertEqual(before.st_nlink, 2)
        self.assertEqual(self.state.stat().st_mode & 0o777, 0o700)
        updated = self.package('updated', 'Setekh.vst3', 'A plugin.clap')
        self.apply(updated)
        self.assertEqual(self.link.readlink(), Path(updated) / 'lib/vst3/Setekh.vst3')
        self.assertFalse((self.vst / 'RipplerX.vst3').is_symlink())
        self.apply(self.one, self.two)
        self.assertEqual(self.link.readlink(), Path(self.one) / 'lib/vst3/Setekh.vst3')
        self.assertFalse((self.home / '.clap/A plugin.clap').is_symlink())
        (self.vst / 'unrelated').touch()
        shutil.rmtree(self.store)  # dangling, but still managed
        self.apply('--cleanup')
        self.apply('--cleanup')
        self.assertFalse(self.link.is_symlink())
        self.assertTrue((self.vst / 'unrelated').is_file())
        self.assertEqual(list(self.state.iterdir()), [])

    def test_preflight_collisions(self):
        self.vst.mkdir()
        for kind in ('file', 'directory', 'broken', 'matching'):
            with self.subTest(kind=kind):
                if kind == 'directory':
                    self.link.mkdir()
                elif kind == 'file':
                    self.link.touch()
                elif kind == 'matching':
                    self.link.symlink_to(Path(self.one) / 'lib/vst3/Setekh.vst3')
                else:
                    self.link.symlink_to('missing')
                before = self.link.lstat()
                with self.assertRaisesRegex(ValueError, 'unmanaged'):
                    self.apply(self.one, self.two)
                self.assertEqual(self.link.lstat(), before)
                self.assertEqual(list(self.home.iterdir()), [self.vst])
                self.link.rmdir() if kind == 'directory' else self.link.unlink()

    def test_case_variants_block_before_writes(self):
        vst_only = self.package('only-vst', 'A.vst3')
        for fmt in ('vst3', 'lv2', 'clap'):
            folder = self.home / ('.' + fmt)
            folder.mkdir()
            for stem in ('sETEKH', 'Setekh', 'Campione', 'sIDEcar'):
                for kind in ('file', 'directory', 'dangling'):
                    with self.subTest(fmt=fmt, stem=stem, kind=kind):
                        name = stem + '.' + (fmt if stem == 'sETEKH' else fmt.upper())
                        entry = folder / name
                        if kind == 'dangling':
                            entry.symlink_to('missing')
                        elif kind == 'directory':
                            entry.mkdir()
                        else:
                            entry.touch()
                        before = entry.lstat()
                        legacy = stem.casefold() in ('campione', 'sidecar')
                        # Even an unrelated format must not hide legacy bundles.
                        selection = vst_only if legacy and fmt != 'vst3' else self.one
                        with self.assertRaisesRegex(ValueError, 'legacy' if legacy else 'case conflict'):
                            self.apply(selection)
                        self.assertEqual(entry.lstat(), before)
                        self.assertEqual(list(folder.iterdir()), [entry])
                        self.assertEqual(list(self.home.iterdir()), [folder])
                        entry.rmdir() if kind == 'directory' else entry.unlink()
            folder.rmdir()

    def test_managed_case_conflicts_block_updates_and_cleanup(self):
        self.apply(self.one)
        for fmt in ('vst3', 'lv2', 'clap'):
            folder = self.home / ('.' + fmt)
            record = self.state / ('Setekh.' + fmt)
            public = folder / record.name
            alias = folder / record.name.swapcase()
            for rename in (False, True):
                with self.subTest(fmt=fmt, rename=rename):
                    if rename:
                        public.rename(alias)
                    else:
                        alias.symlink_to('missing')
                    before = {p: p.lstat() for p in self.home.glob('*/*')}
                    for args in [(self.one,), (self.two,), ('--cleanup',)]:
                        with self.assertRaisesRegex(ValueError, 'case conflict'):
                            self.apply(*args)
                        self.assertEqual({p: p.lstat() for p in self.home.glob('*/*')}, before)
                    alias.rename(public) if rename else alias.unlink()
        # A missing public link does not authorize a case-only rename either.
        self.link.unlink()
        with self.assertRaisesRegex(ValueError, 'case conflict'):
            self.apply(self.package('rename', 'SETEKH.vst3'))
        legacy = self.vst / 'SideCar.VST3'
        legacy.symlink_to('missing')
        self.apply('--cleanup')
        self.assertEqual(legacy.readlink(), Path('missing'))
        self.assertEqual(list(self.state.iterdir()), [])

    def test_replaced_link_is_not_adopted(self):
        self.apply(self.one)
        target = self.link.readlink()
        self.link.unlink()
        self.link.symlink_to(target)
        with self.assertRaisesRegex(ValueError, 'unmanaged'):
            self.apply('--cleanup')
        self.assertEqual(self.link.readlink(), target)
        self.assertTrue((self.home / '.lv2/Setekh.lv2').is_symlink())

    def test_replacement_after_preflight_survives(self):
        self.apply(self.one)
        rename = os.rename

        def replace_at_removal(name, pending, **kwargs):
            if name == self.link.name:
                self.link.unlink()
                self.link.write_text('unmanaged')
            rename(name, pending, **kwargs)

        with patch.object(os, 'rename', replace_at_removal), self.assertRaisesRegex(ValueError, 'changed'):
            self.apply('--cleanup')
        self.assertEqual(self.link.read_text(), 'unmanaged')
        self.assertTrue((self.home / '.lv2/Setekh.lv2').is_symlink())

    def test_protected_paths(self):
        outside = self.base / 'outside'
        outside.mkdir()
        self.home.rmdir()
        for path in (self.home, self.vst, self.state):
            with self.subTest(path=path.name):
                path.symlink_to(outside)
                with self.assertRaises(OSError):
                    self.apply(self.one)
                self.assertEqual(list(outside.iterdir()), [])
                path.unlink()
                self.home.mkdir(exist_ok=True)
        self.vst.mkdir()
        self.vst.chmod(0o777)
        with self.assertRaisesRegex(ValueError, 'unsafe directory'):
            self.apply(self.one)
        self.vst.chmod(0o755)
        self.state.mkdir(mode=0o700)
        (self.state / self.link.name).touch()
        with self.assertRaisesRegex(ValueError, 'invalid ownership'):
            self.apply('--cleanup')
        self.assertTrue((self.state / self.link.name).is_file())

    def test_account_and_owner(self):
        for name, home in [('bob', str(self.home)), ('alice', '/'), ('alice', '/etc'),
                           ('alice', str(self.home) + '/../other')]:
            with self.assertRaises(ValueError):
                links.main(['nixos', name, home, self.one])
        with patch.object(os, 'geteuid', return_value=0), self.assertRaises(ValueError):
            self.apply(self.one)
        real_stat = os.fstat

        def foreign(fd):
            info = real_stat(fd)
            if info.st_ino == self.home.stat().st_ino:
                return SimpleNamespace(st_uid=0, st_mode=info.st_mode)
            return info

        with patch.object(os, 'fstat', foreign), self.assertRaisesRegex(ValueError, 'owner'):
            self.apply(self.one)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_held_or_duplicate(self):
        for held in ('campione', 'Sidecar', 'Humus'):
            with self.assertRaisesRegex(ValueError, 'held bundle'):
                self.apply(self.package(held, held + '.vst3'))
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            self.apply(self.one, self.package('conflict', 'setekh.vst3'))
        self.assertEqual(list(self.home.iterdir()), [])
        self.vst.mkdir()
        for name in ('campione.vst3', 'sidecar.vst3'):
            legacy = self.vst / name
            legacy.symlink_to('previous')
            with self.assertRaisesRegex(ValueError, 'legacy'):
                self.apply(self.one)
            self.assertEqual(legacy.readlink(), Path('previous'))
            legacy.unlink()

    def test_no_indirect_inputs(self):
        root = Path(self.one)
        clap = root / 'lib/clap/Setekh.clap'
        clap.unlink()
        clap.symlink_to(self.base)
        with self.assertRaisesRegex(ValueError, 'unexpected bundle'):
            self.apply(self.one)
        (root / 'lib/clap').rename(root / 'lib/other')
        (root / 'lib/clap').symlink_to('other')
        with self.assertRaisesRegex(ValueError, 'indirect'):
            self.apply(self.one)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_corrupt_record_and_aliased_destination(self):
        self.state.mkdir(mode=0o700)
        bad = self.state / self.link.name
        bad.symlink_to('../../outside')
        with self.assertRaisesRegex(ValueError, 'store output'):
            self.apply('--cleanup')
        self.assertEqual(bad.readlink(), Path('../../outside'))
        bad.unlink()
        self.apply(self.one)
        extra = self.home / 'unexpected'
        os.link(self.link, extra, follow_symlinks=False)
        with self.assertRaisesRegex(ValueError, 'invalid ownership'):
            self.apply('--cleanup')
        self.assertTrue(self.link.is_symlink())
        self.assertTrue(extra.is_symlink())

    def test_lock_and_failed_update(self):
        self.apply(self.one)
        fd = os.open(self.home, os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            with self.assertRaises(BlockingIOError):
                self.apply('--cleanup')
        finally:
            os.close(fd)
        updated = self.package('updated', 'Setekh.vst3', 'ZZ.lv2')
        publish = links.publish

        def fail_last(state, dst, name):
            if name == 'ZZ.lv2':
                raise OSError('fixture failure')
            publish(state, dst, name)

        with patch.object(links, 'publish', fail_last), self.assertRaisesRegex(OSError, 'fixture'):
            self.apply(updated)
        self.assertEqual(self.link.readlink(), Path(self.one) / 'lib/vst3/Setekh.vst3')
        self.assertEqual(set(os.listdir(self.state)), links.STANDALONE['setekh-0.0.1'])
        self.assertFalse((self.home / '.lv2/ZZ.lv2').is_symlink())
        self.apply('--cleanup')

    def test_standalone_scope(self):
        for args in ([], ['--cleanup', self.one], [self.one, self.one],
                     [self.package('unknown', 'Setekh.vst3')], [str(self.home)]):
            with self.assertRaises(ValueError):
                links.main(['standalone', *args])
        links.main(['standalone', self.one, self.two])
        self.apply('--cleanup')
        self.assertTrue(self.link.is_symlink())
        with self.assertRaisesRegex(ValueError, 'unmanaged'):
            self.apply(self.one)
        links.main(['standalone', '--cleanup'])
        self.assertFalse(self.link.is_symlink())
        (Path(self.one) / 'lib/vst3/Extra.vst3').mkdir()
        with self.assertRaisesRegex(ValueError, 'inventory'):
            links.main(['standalone', self.one])

    def test_wrapper_fails_closed(self):
        # Reject the temporary HOME in a real subprocess, before any account lookup.
        for args, expected in (([], 'Usage:'), (['--cleanup'], 'home directory'),
                               ([self.one], 'home directory')):
            result = subprocess.run(['bash', ROOT / 'link-plugins.sh', *args],
                                    capture_output=True, text=True, cwd=self.base)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(expected, result.stderr)
        self.assertEqual(list(self.home.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
