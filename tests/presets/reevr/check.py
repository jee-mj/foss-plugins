"""Offline REEV-R source guards and logical selection fixtures. No C++ or host runs."""

import argparse
from dataclasses import dataclass, replace
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PATCH = ROOT / 'pkgs/reevr/factory-program.patch'
H = 'src/PluginProcessor.h'
P = 'src/PluginProcessor.cpp'
CLIENT = 'modules/juce_audio_plugin_client/juce_audio_plugin_client_VST3.cpp'
W = 'libs/JUCE/' + CLIENT
# Reviewed postimages: guard *all* other code, including DSP, state, IDs, queue and EOLs.
PATCHED = {
    H: 'de5cb8d8a84c8e47ce5994687ad6cc7c83ae1629404a64bd7a29d43dead75f0e',
    P: 'c84c19ca4a2f40c492f8aa57e44f7255b1d9769830f05638385cbf4c0fa0c718',
    W: '252532ffdc904bd2b99871a4176cded6a1846b2aac3ba288037e669fa92f3122',
}
# Program order, not filename order. Original XML bytes, not re-serialized state.
BANK = [
    ('Init', 'init', 3676, 'df9e3cef711ad2f9292a2e231ebd26a0ec7bc01216e38e028ed98d6fe31f0a9d'),
    ('Clear Tails', 'clear-tails', 3924, '6055b8b797346c0b6d569d8b56a37bd1d9bcebdd06f06b2dbd0c56d2eecf5704'),
    ('Envelopes', 'envelopes', 3720, '246798ec59b6b9d9d5533ada37c18ec2add3e4bac762dd60ddfd5816eea9c1e8'),
    ('Rising', 'rising', 3934, 'fabddfaadcd8cb26a68cfa957ac9935034e06fe142c85888bcbdf7d1e08f8c30'),
    ('Waves', 'waves', 4059, '81d834bee2029283516f86cde0c9a39c5aa88ecf7802d6332f1fca757a9c0410'),
    ('Offbeat', 'offbeat', 4411, '06cfa4acca08468bf69f49d281c8e3c44bf7771bb46ae9a1f304a5bea08e17d7'),
    ('Bunker', 'bunker', 4035, 'b5f9ed71ed4f6a756240172c611a98e02d842b5a86ae8de350f9c5d8364dc92c'),
    ('Gated 1', 'gated1', 4237, '88400f3af175343beb78300c4ee965575fcb0c7b99f4d16b6d53adefd993fa54'),
    ('Gated 2', 'gated2', 4623, 'df40eab0c78fc5e11bd4ffe9e649bb8fb0f7f084753488e9f7ab02f59a341e63'),
    ('Gated 3', 'gated3', 4626, '99ec65bc8d6b6fb91f33a9a259e7e6bb70f53da3a0365df0f761103a25d41272'),
    ('Gated 4', 'gated4', 3979, '2cd9d412fe7f5a093ab02653d995ce97938aec0776601738d9ade3a5ab7d7b8d'),
]


def pinned(path, digest):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == digest, path
    return data


def apply_hook(locked, original):
    lock = json.loads((ROOT / 'flake.lock').read_bytes())['nodes']
    assert lock['juce8']['locked']['rev'] == 'e929d107f59a7d14d826236bbe66fcc4ee46fdc8'
    assert lock['nixpkgs']['locked']['rev'] == 'fd1462031fdee08f65fd0b4c6b64e22239a77870'
    hook = json.loads(subprocess.check_output([
        'nix-instantiate', '--eval', '--strict', '--json', '--store', 'dummy://',
        '--option', 'allow-import-from-derivation', 'false', '--option', 'builders', '',
        '--option', 'substituters', '', '--restrict-eval', '-I', ROOT, '-I', locked,
        HERE / 'hook.nix', '--argstr', 'locked', locked,
    ], env=dict(os.environ, NIX_PATH=''), timeout=30))
    assert '--fuzz=0' in hook['script'] and hook['script'].count(PATCH.name) == 1
    for tag in ('--- a/', '+++ b/'):
        assert [s.removeprefix(tag) for s in PATCH.read_text().splitlines() if s.startswith(tag)] == list(PATCHED)

    # Exercise the evaluated suffix on only the three source files, including a
    # read-only JUCE copy. A different version or any source drift must stop first.
    for drift in ('version', H, P, W, None):
        with tempfile.TemporaryDirectory(dir=os.environ['TMPDIR']) as tmp:
            root = Path(tmp)
            (root / PATCH.name).write_bytes(PATCH.read_bytes())
            for name, data in original.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data + (b'\n' if drift == name else b''))
            (root / W).chmod(0o444)
            (root / W).parent.chmod(0o555)
            result = subprocess.run(['bash', '-euo', 'pipefail'], cwd=root, text=True,
                                    input=hook['script'], capture_output=True, timeout=10,
                                    env={'PATH': os.environ['PATH'], 'LC_ALL': 'C', 'HOME': tmp, 'TMPDIR': tmp,
                                         'version': '1.4.1' if drift == 'version' else hook['version']})
            if drift:
                assert result.returncode and 'patching file' not in result.stdout, drift
                if drift != 'version':
                    assert f'{drift}: FAILED' in result.stdout, result
                continue
            assert result.returncode == 0 and not result.stderr, result
            assert result.stdout.splitlines() == ([f'{s}: OK' for s in PATCHED] +
                                                  [f'patching file {s}' for s in PATCHED]), result
            return {s: pinned(root / s, digest) for s, digest in PATCHED.items()}


def bank(source, processor):
    pinned(source / 'CMakeLists.txt', '655a9ad84c4a1481108d8e041efa70c675b1f9f4c65e92cdb00419f16dbef65e')
    menu = pinned(source / 'src/ui/SettingsButton.cpp',
                  '49cdc0cf08578ac1287d46aec26dedb3290758086a64764f0323fa04ab70e4bb').decode()
    assert 'audioProcessor.loadProgram(0);' in menu and 'audioProcessor.loadProgram(result-110);' in menu
    names = processor.split('progNames = {')[1].split('};')[0]
    assert re.findall(r'"([^"]+)"', names) == [row[0] for row in BANK]
    presets = source / 'resources/presets'
    assert {p.name for p in presets.iterdir()} == {s + '.xml' for _, s, _, _ in BANK}
    result = []
    for i, (label, stem, length, digest) in enumerate(BANK):
        assert f'{"presets" if i else "load"}.addItem({110+i}, "{label}");' in menu
        symbol = 'BinaryData::' + stem.replace('-', '') + '_xml'
        if i:
            assert f'if (index == {i}) {{ data = {symbol}; size = {symbol}Size; }}' in processor
        else:
            assert f'auto data = {symbol};\n    auto size = {symbol}Size;' in processor
        data = pinned(presets / (stem + '.xml'), digest)
        assert len(data) == length
        xml = ET.fromstring(data)
        assert xml.tag == 'PluginState' and xml.get('version') == '0.1.0' and xml.get('currentProgram') == '-1'
        assert xml[0].tag == 'PARAMETERS' and len(xml[0]) == 58
        result.append(data)
    return result


@dataclass(frozen=True)
class Routing:
    factory_index: bool
    processor_guard: bool
    cache_selects_if_different: bool
    external_selects: bool
    sync_via_external: bool


def routing(files):
    p, w = files[P].decode(), files[W].decode()
    assert 'return currentProgram == -1 ? 0 : currentProgram;' in p
    assert 'state.setProperty("currentProgram", currentProgram, nullptr);' in p
    assert 'EditController::setParamNormalized (vstParamId, newValue);' in w  # internal feedback
    assert 'pluginInstance->getCurrentProgram());' in w
    assert 'jmin (info.stepCount, (Steinberg::int32) (v * (info.stepCount + 1)))' in w
    return Routing('restoreState(data, size, index);' in p,
                   'if (currentProgram == index) return;' in p,
                   'if (programValue != owner.getCurrentProgram())' in w,
                   'program->selectProgram (value);' in w,
                   'EditController::setParamNormalized (vstParamId, paramValue);' not in w)


class Model:
    """Only the guarded dispatch decisions. XML is logical test data, NOT a JUCE stream."""
    def __init__(self, rules, programs):
        self.rules, self.programs, self.loads = rules, programs, []
        self.restore(b'<PluginState version="1.4.0" currentProgram="-1"><PARAMETERS>'
                     b'<PARAM id="sync" value="9"/></PARAMETERS></PluginState>')
        self.sync()

    def restore(self, data, index=-1):
        self.state = ET.fromstring(data)
        if self.rules.factory_index and index >= 0:
            self.state.set('currentProgram', str(index))
        self.index = int(self.state.get('currentProgram'))

    def load(self, i):  # editor goes straight here
        self.loads.append(i)
        self.restore(self.programs[i], i)

    def set_current(self, i):
        if not (self.rules.processor_guard and self.index == i):
            self.load(i)

    def controller(self, i, external=True):
        value = i / 10
        target = min(10, int(value * 11))
        if external and self.rules.external_selects:
            self.set_current(target)
        if self.rules.cache_selects_if_different and target != max(0, self.index):
            self.set_current(target)
        self.readback = value

    def sync(self):
        self.controller(max(0, self.index), self.rules.sync_via_external)

    def save(self):
        return ET.tostring(self.state)

    def edit(self):
        self.state.find('./PARAMETERS/PARAM[@id="drywet"]').set('value', '0.125')


def transitions(before, after, programs):
    # Negative control: the old label changed but the raw index and state did not.
    old = Model(before, programs)
    old.controller(6)
    stock = old.save()
    old.controller(0)
    assert old.readback == 0 and old.index == -1 and old.save() == stock and old.loads == [6]
    old.controller(6)
    old.edit()
    edited = old.save()
    old.controller(0)
    old.controller(0)
    assert old.save() == edited and old.loads == [6, 6]
    old.controller(6)
    assert old.save() == stock and old.loads == [6, 6, 6]

    # Processor-only identity repair would break the last re-selection above.
    partial = Model(replace(before, factory_index=True, processor_guard=False), programs)
    partial.controller(6)
    partial.edit()
    partial.controller(6)
    assert partial.index == 6 and partial.loads == [6]

    fresh = Model(after, programs)
    assert not fresh.loads and fresh.index == -1 and fresh.readback == 0
    fresh.controller(0)  # even when fresh already reports zero
    init = fresh.save()
    assert fresh.index == 0 and b'id="sync" value="5.0"' in init

    # The continuous reference-host request sequence, starting from no selection.
    ref = Model(after, programs)
    ref.controller(6)
    bunker = ref.save()
    assert ref.index == 6 and ref.readback == 0.6 and b'0.6349963545799255' in bunker
    assert ref.state.get('seqcells') and b'irhighcut" value="1633.0"' in bunker
    ref.controller(0)
    assert ref.save() == init and ref.readback == 0 and not ref.state.get('seqcells')
    ref.controller(6)
    ref.edit()
    ref.controller(6)
    assert ref.save() == bunker
    ref.edit()
    ref.controller(0)
    ref.controller(0)
    assert ref.save() == init and ref.loads == [6, 0, 6, 6, 0, 0]

    for i in range(len(BANK)):
        host, menu = Model(after, programs), Model(after, programs)
        host.controller(i)
        menu.load(i)
        menu.sync()
        assert host.index == menu.index == i and host.readback == menu.readback == i / 10
        original = host.save()
        assert original == menu.save()
        host.edit()
        custom = host.save()
        assert custom != original
        host.sync()
        assert host.save() == custom and host.loads == [i]
        reopened = Model(after, programs)
        reopened.restore(custom)
        reopened.sync()
        reopened.sync()
        assert reopened.readback == i / 10 and reopened.save() == custom and not reopened.loads
        reopened.controller(i)
        assert reopened.save() == original and reopened.loads == [i] and host.save() == custom

    # Same payload via the state route, plus synthetic custom IR/pattern/valueless fields.
    for data in [programs[6], edited, bunker, init] + [
        (f'<PluginState version="1.4.0" currentProgram="{i}" irfile="fixture.wav" pattern0="0 0.5 0 1 0 ">'
         '<PARAMETERS><PARAM id="drywet" value="0.125"/><PARAM id="irgain"/></PARAMETERS></PluginState>').encode()
        for i in (-1, 0, 6)
    ]:
        instance = Model(after, programs)
        instance.controller(6)
        instance.restore(data)
        saved = ET.fromstring(data)
        assert instance.save() == ET.tostring(saved) and instance.loads == [6]
        instance.sync()
        assert instance.loads == [6] and instance.save() == ET.tostring(saved)
        assert instance.readback == max(0, int(saved.get('currentProgram'))) / 10
        instance.controller(0)
        assert instance.loads == [6, 0] and instance.save() == init


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'juce', 'locked'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    original = {H: (args.source / H).read_bytes(), P: (args.source / P).read_bytes(),
                W: (args.juce / CLIENT).read_bytes()}
    sdk = args.juce / 'modules/juce_audio_processors_headless/format_types/VST3_SDK/public.sdk/source/vst'
    pinned(sdk / 'vsteditcontroller.cpp', 'ba11d4c7e1070af458a7945cb5ce06f551bdb1b8403eb1c171f652f906c1cb15')
    programs = bank(args.source, original[P].decode())
    patched = apply_hook(args.locked.resolve(), original)
    print('REEV-R hook: exact 3-file patch; version and all 3 preimage drift cases rejected')
    assert programs == bank(args.source, patched[P].decode())
    print('Factory bank: 11 exact XML lengths/digests, names, menu IDs, resources and -1 sentinels')
    before, after = routing(original), routing(patched)
    assert before == Routing(False, True, True, False, True)
    assert after == Routing(True, False, False, True, False)
    p, w = patched[P].decode(), patched[W].decode()
    assert 'restoreState(data, sizeInBytes, -1);' in p
    assert 'currentProgram = factoryIndex >= 0 ? factoryIndex : (int)state.getProperty("currentProgram");' in p
    assert 'if (! inSetState && audioProcessor != nullptr && id == audioProcessor->getProgramParamID())' in w
    assert 'owner.setCurrentProgram (getProgramValueFromNormalised (v));' in w
    transitions(before, after, programs)
    print('Dispatch model: stock negative control; Init, Bunker, edits, repeats, all indices, sync, legacy and recall passed')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without optimization')
    main()
