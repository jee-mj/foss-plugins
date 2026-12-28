# Downspout 0.16.2

[Upstream](https://github.com/danja/downspout) ·
[Selected source revision](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f)

The native Linux VST3 package selects a curated set of **40** products from
the pinned source. It does not install a background coordinator, Campione
or Sidecar. Do not add excluded products merely because another upstream
build offers them; their service and file-write behavior needs independent
review.

## Product scope and behavior

The suite includes algorithmic composition, MIDI generation/transformation,
effects and instruments. A plugin's effects or MIDI output may need an
appropriate instrument or route in the host. Transport-driven MIDI tools
can generate events while the host is running. Magneto is an instrument;
the held-note gate is enabled by default, with continuous mode an explicit
choice. Lifeform/Luma clock and Clear behavior, MIDI/state handling and
Syrinx recall have scoped downstream compatibility changes.

The selected products are:

```text
ambo arpgen basilico bassgen cadence canticle chipper conductor
counterpointer drumgen drumkit floozy gremlin gremlin_driver ground
harmonic_atlas lifeform lightverb loopdelay luma m_mix magneto melgen
mixgen mnemosyne moka mosaic oracle orbit orchid p_mix paunchlad polymeter
resonance_garden rift skream syrinx t_mix worms xoxolo
```

This is a single package, not forty independent Nix selectors. Known
operating behavior and validation scope are in the [verification guide](release/VERIFICATION.md).
Old unmanaged copies can conflict with this selection; check scan paths
before trying a new output.

## Source and content boundaries

The root code licence is MIT, copyright Danny Ayers. Keep the original
notice with applicable source distributions and preserve third-party
component notices. The pinned source contains DPF/DGL (ISC), Pugl
(applicable notices), travesty (ISC), NanoVG/fontstash and embedded font
resources with their own terms. The VST3 format alone does not establish
use of a proprietary SDK. Source files, templates, presets, images and
samples require review of their actual origin and applicable licence; the
root MIT grant is not used to relicense unrelated third-party content.
Consult [notice ledger](release/NOTICE-LEDGER.md) and the
[factory content guide](release/FACTORY-CONTENT.md).

Build and host test scope depends on the exact output. This does not
certify security, all host combinations, or project portability.
