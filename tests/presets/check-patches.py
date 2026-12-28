"""Check both Linux patch stacks and exercise only standalone file helpers.

Provide the two resident pinned inputs and a private scratch TMPDIR. Does not
compile a synth, use a GUI, run an upstream test or extract any factory asset.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile

PKGS = Path(__file__).resolve().parents[2] / 'pkgs'
AM = PKGS / 'amsynth'
SD = PKGS / 'space-dust-synthesizer'


def run(*args, **kwargs):
    return subprocess.run(args, check=True, capture_output=True, text=True, timeout=60, **kwargs).stdout


def apply(root, package, patches):
    for name in patches:
        result = run('patch', '--batch', '--forward', '--fuzz=0', '-p1', '-i', package / name, cwd=root)
        assert 'offset' not in result and 'fuzz' not in result, result
        print(name, 'applied exactly')


def check_am(tmp, archive):
    work = tmp / 'am'
    with archive.open('rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == 'a9a41883b99154e180876eb4a9a3ff8e1fc34ccd5b5999ce18208f551cac4a26'
        f.seek(0)
        with tarfile.open(fileobj=f, mode='r:gz') as tar:
            for path in ('core/filesystem.cpp', 'core/filesystem.h', 'core/synth/PresetController.cpp',
                         'core/synth/PresetController.h', 'core/synth/Synthesizer.cpp',
                         'core/gui/MainComponent.cpp', 'core/gui/ControlPanel.cpp', 'standalone/main.cpp'):
                member = tar.getmember('amsynth-2.0.1/src/' + path)
                assert member.isfile()
                dest = work / 'src' / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(tar.extractfile(member).read())
    core = work / 'src/core'
    assert 'copy(PKGDATADIR "/banks/amsynth_factory.bank", default_bank)' in (core / 'filesystem.cpp').read_text()
    apply(work, AM, ['user-bank-init.patch', 'factory-bank-id.patch'])
    assert '"factory/" + file_name' in (core / 'synth/PresetController.cpp').read_text()
    assert 'AMSYNTH_SKIN' in (core / 'gui/ControlPanel.cpp').read_text()

    # Compile only upstream's patched filesystem singleton, not a plugin or DSP.
    stock = work / 'fixture'
    seed = stock / 'banks/amsynth_factory.bank'
    seed.parent.mkdir(parents=True)
    size, = [int(line.split('\t')[1]) for line in (AM / 'runtime.tsv').read_text().splitlines()
             if line.endswith('\tbanks/amsynth_factory.bank')]
    data = b'synthetic seed\n'.ljust(size, b'x')
    seed.write_bytes(data)
    seed.chmod(0o444)
    exe = work / 'files'
    run('g++', '-std=c++17', '-I', core, f'-DPKGDATADIR="{stock}"', core / 'filesystem.cpp',
        '-x', 'c++', '-', '-o', exe, input=r'''
#include "filesystem.h"
int main() {
    const auto &fs = filesystem::get();
    return fs.factory_banks != PKGDATADIR "/banks" || fs.skins != PKGDATADIR "/skins";
}
''')

    def start(home, xdg=''):
        env = {'PATH': os.environ['PATH'], 'XDG_DATA_HOME': str(xdg)}
        if home:
            env['HOME'] = str(home)
        run(exe, cwd=work, env=env)

    start(None)
    home = work / 'home'
    home.mkdir()
    default = home / '.local/share/amsynth/banks/default'
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(start, [home, home]))
    assert list(default.parent.iterdir()) == [default]
    assert default.read_bytes() == data and not default.is_symlink() and default.stat().st_mode & 0o200
    assert not seed.samefile(default)
    default.write_bytes(b'user save')
    inode = default.stat().st_ino
    legacy = home / '.amSynth.presets'
    legacy.write_bytes(b'legacy')
    start(home)
    assert default.read_bytes() == b'user save' and default.stat().st_ino == inode
    assert legacy.read_bytes() == b'legacy'
    custom = work / 'custom data'
    other = custom / 'amsynth/banks/default'
    other.parent.mkdir(parents=True)
    other.symlink_to('missing')
    start(home, custom)
    assert other.is_symlink() and not other.exists() and legacy.read_bytes() == b'legacy'
    other.unlink()
    start(home, custom)
    assert other.read_bytes() == b'legacy' and not legacy.exists()
    assert default.read_bytes() == b'user save' and seed.read_bytes() == data
    old = work / 'old'
    directory = old / '.amsynth/banks'
    directory.mkdir(parents=True)
    (directory / 'default').write_bytes(b'old default')
    (directory / 'custom.bank').write_bytes(b'keep')
    start(old)
    moved = old / '.local/share/amsynth/banks'
    assert (moved / 'default').read_bytes() == b'old default' and (moved / 'custom.bank').read_bytes() == b'keep'
    assert not directory.exists()
    seed.rename(stock / 'unavailable')
    clean = work / 'missing seed'
    clean.mkdir()
    start(clean)
    assert not list((clean / '.local/share/amsynth/banks').iterdir())
    print('amsynth filesystem: synthetic/missing seed, two starters, existing save, both legacy paths, dangling link, XDG, no HOME')


def check_sd(tmp, src):
    nar = run('nix', '--offline', '--extra-experimental-features', 'nix-command', 'hash', 'path', src)
    assert nar.strip() == 'sha256-5wPXgGtLzZEdeg1PhUIchvxuv9MVVWoooQiIHGf+lpE='
    work = tmp / 'sd'
    for path in ['CMakeLists.txt', 'tools/hotreload/hotreload_test.cpp'] + [
            f'Source/{name}.{ext}' for name in ('PresetManager', 'PresetHotReload', 'PluginEditor', 'PluginProcessor')
            for ext in ('cpp', 'h')]:
        dest = work / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / path, dest)
    apply(work, SD, ['preset-state.patch', 'factory-discovery.patch'])
    code = work / 'Source'
    manager = (code / 'PresetManager.cpp').read_text()
    processor = (code / 'PluginProcessor.cpp').read_text()
    watcher = (code / 'PresetHotReload.cpp').read_text()
    assert manager.count('PresetState::complete(') == 1
    assert 'state = juce::ValueTree::fromXml(*xml);' in manager
    assert 'PresetState::' not in processor + watcher
    assert 'getXmlFromBinary(data, sizeInBytes)' in processor
    assert 'apvts.replaceState(juce::ValueTree::fromXml(*xmlState));' in processor
    for name, marker in [('PluginProcessor.cpp', 'SpaceDustAudioProcessor::createParameterLayout()'),
                         ('PresetHotReload.cpp', 'void PresetHotReload::reloadPresetIfChangedOnDisk()'),
                         ('PresetManager.cpp', 'juce::File PresetManager::configuredPresetFolder()')]:
        before = (src / 'Source' / name).read_bytes().split(marker.encode())
        after = (code / name).read_bytes().split(marker.encode())
        assert len(before) == len(after) == 2 and before[1] == after[1], name
    original = (src / 'CMakeLists.txt').read_text()
    assert (work / 'CMakeLists.txt').read_text().split('# The same shared code')[0] == original.split('# Disable VST2')[0]
    assert 'SPACEDUST_FACTORY_PRESETS' in (work / 'CMakeLists.txt').read_text()

    # Actual no-replace primitive, isolated from JUCE, the editor and the watcher.
    exe = work / 'publish'
    run('g++', '-std=c++17', '-I', code, '-x', 'c++', '-', '-o', exe, input=r'''
#include "PresetFiles.h"
int main(int argc, char **argv) {
    return argc == 4 && PresetFiles::publish(argv[1], argv[2], argv[3]) ? 0 : 1;
}
''')
    root = work / 'user presets'
    root.mkdir()

    def save(name, value='synthetic', folder=root):
        return subprocess.run([exe, folder, name, value], cwd=work, timeout=10).returncode

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lambda text: save('one', text), ['first', 'second']))
    assert sorted(results) == [0, 1], 'requires O_TMPFILE and /proc/self/fd publication'
    saved = root / 'one.sdpreset'
    winner = ['first', 'second'][results.index(0)]
    assert saved.read_text() == winner and saved.stat().st_mode & 0o777 == 0o600
    (root / 'link.sdpreset').symlink_to('missing')
    (root / 'hard.sdpreset').hardlink_to(saved)
    (root / 'directory.sdpreset').mkdir()
    alias = work / 'alias'
    alias.symlink_to(root)
    before = {p.name: p.lstat() for p in root.iterdir()}
    for stem in ['one', 'link', 'hard', 'directory', '', '.', '..', '../elsewhere', 'a/b', '~x', 'a\\b', 'a\n', 'x' * 247]:
        assert save(stem) == 1, stem
    assert save('outside', folder=alias) == 1 and not (work / 'elsewhere.sdpreset').exists()
    assert {p.name: p.lstat() for p in root.iterdir()} == before and saved.read_text() == winner
    assert (root / 'link.sdpreset').is_symlink() and not (root / 'missing').exists()
    print('Space Dust file helper: one of two writers, collisions, blocked names, indirect parent; legacy source guards')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without optimization')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('source', type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=os.environ['TMPDIR']) as scratch:
        check_am(Path(scratch).resolve(), args.archive)
        check_sd(Path(scratch).resolve(), args.source)
