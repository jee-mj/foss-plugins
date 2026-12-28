"""Rebase Space Dust 1.0.18's literal MPE hunks without running its patcher."""
import ast
from pathlib import Path
import sys

BOUNDS = '''        if (! isPositiveAndBelow ((int) channel, (int) std::size (midiControllerToParameter))
            || ! isPositiveAndBelow ((int) midiControllerNumber, (int) std::size (midiControllerToParameter[0])))
        {
            return kResultFalse;
        }

'''
EMULATION = '       #if JUCE_VST3_EMULATE_MIDI_CC_WITH_PARAMETERS\n'


def patch(text, hunks):
    for name in ('H1', 'H2', 'H3'):
        old, new = hunks[name + '_OLD'], hunks[name + '_NEW']
        if name == 'H2':
            # Keep both security checks ahead of the allowlist and array access.
            if old.count(EMULATION) != 1 or new.count(EMULATION) != 1:
                raise ValueError('unexpected MIDI emulation guard')
            old = old.replace(EMULATION, EMULATION + BOUNDS)
            new = new.replace(EMULATION, EMULATION + BOUNDS)
        if text.count(new) == 1 and text.count(old) == new.count(old):
            continue
        if text.count(old) != 1 or hunks[name + '_MARKER'] in text:
            raise ValueError(f'{name}: missing, duplicate or partial JUCE hunk')
        text = text.replace(old, new)
    return text


if __name__ == '__main__':
    script, juce = map(Path, sys.argv[1:])
    hunks = {node.targets[0].id: node.value.value
             for node in ast.parse(script.read_text()).body
             if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)}
    target = juce / 'modules/juce_audio_plugin_client/juce_audio_plugin_client_VST3.cpp'
    updated = patch(target.read_text(), hunks)
    if patch(updated, hunks) != updated:
        raise ValueError('MPE reapplication changed JUCE')
    target.write_text(updated)
