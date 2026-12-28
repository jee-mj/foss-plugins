# Plugin guide for musicians

This guide describes what the FOSS-Plugins audio products do and the actual formats
selected by the NixOS module or separate source interfaces. A product may
provide more than one format or belong to a suite. Nothing installs by
default. Follow the [installation guide](../before-you-install.md) and
[inventory](INVENTORY.md) for the precise package interface; a listed
upstream format is not a claim of a native Linux package or tested DAW compatibility.

**How to read the selection column:** Standard = ordinary module/flake selection;
conditional = separate explicit opt-in; local source = exact lawfully supplied
inputs required, no default export; withheld/discovery = not installable from
FOSS-Plugins. Standalone companions are applications, not additional plugin formats.
VST2, LV2, CLAP and VST3 are different host interfaces; choose the one your
DAW supports. See [compatibility](COMPATIBILITY.md) and [verification](VERIFICATION.md).

## Standard native Linux packages

15 individual package selectors plus the 40-product Downspout suite (one selector).

| Name | What musicians use it for | Format(s) | Selection |
| --- | --- | --- | --- |
| [amsynth](https://github.com/amsynth/amsynth) | Classic analogue synthesis for warm pads, deep basses and leads, with two oscillators, subtractive filtering and an editable bank. | LV2; standalone | Standard: `amsynth` |
| [Audio Restoration VST](https://github.com/flarkflarkflark/AudioRestorationVST) | Reduce clicks and noise in vinyl transfers or archival recordings; start with the CPU restoration path. | VST3 | Standard CPU: `audio-restoration-vst`; `audio-restoration-vst-cuda` alternative withheld |
| [InstaWidth](https://github.com/hariel1985/InstaWidth) | Widen the highs, tame excessive side information or leave the bass centered with three-band mid/side controls. | VST3, LV2 | Standard: `instawidth` |
| [Modal Synth](https://github.com/crispinha/modal-synth) | Build struck, plucked and resonant instrument sounds from modal synthesis rather than relying on recordings. | VST3; standalone | Standard: `modal-synth` |
| [PeakEater](https://github.com/vvvar/PeakEater) | Trim transient peaks or deliberately add clipping colour while controlling the shape of the waveform. | VST3, LV2, CLAP | Standard: `peakeater` |
| [REEV-R](https://github.com/tiagolr/reevr) | Create spaces with convolution and shape reverb motion using modulation before and after the impulse response. | VST3, LV2 | Standard: `reevr` |
| [RipplerX](https://github.com/tiagolr/ripplerx) | Design expressive plucks, mallets and string-like textures with modal, waveguide and Karplus–Strong synthesis. | VST3, LV2 | Standard: `ripplerx` |
| [Setekh](https://fullfxmedia.com/plugins/setekh/) | A compact distortion effect for turning clean drums, bass or synth tracks into harder-edged sounds. | VST3, LV2, CLAP | Standard: `setekh` |
| [Space Dust Synthesizer](https://github.com/gadalleore/Space_Dust_Synthesizer) | Polyphonic synthesis for evolving textures, melodic layers and playable electronic timbres. | VST3; standalone | Standard: `space-dust-synthesizer` |
| [SquelchBox](https://github.com/Hornfisk/squelchbox) | Program acid-style bass lines with resonant sweeps and the character of a TB-303-inspired instrument. | VST3, CLAP; standalone | Standard: `squelchbox` |
| [Sub-Orbit](https://github.com/echoeslabmusic/Sub-Orbit) | Give low frequencies controlled stereo movement while retaining a centered bass foundation and sidechain space. | VST3 | Standard: `sub-orbit` |
| [ToneShift EQ 1.3](https://github.com/brummer10/ToneShiftEQ) | Balance tonal problems with a twelve-band equalizer, spectrum analysis and impulse-response matching; Live and Master have distinct processing roles. | VST3, LV2, CLAP | Standard: `toneshifteq` |
| [Ultramaster KR106](https://kayrock.org/kr106) | Explore Juno-style analogue polyphonic tones, from chorus-drenched pads to familiar synth basses. | VST3, LV2, CLAP; standalone | Standard: `ultramaster-kr106` |
| [Vaporizer2](https://github.com/VASTDynamics/Vaporizer2) | An extended hybrid wavetable workstation mixing additive, subtractive and sampler techniques for evolving or intricate patches. | VST3, LV2, CLAP | Standard: `vaporizer2` |
| [Wolf Shaper](https://wolf-plugins.github.io/wolf-shaper/) | Draw spline transfer curves to define your own saturation, waveshaping and extreme distortion character. | LV2, DSSI, VST2 | Standard: `wolf-shaper` |
| [Downspout suite](https://github.com/danja/downspout) | A connected family of MIDI generators, instruments and effects for generative composition, dub and rhythmic arrangement. Its 40 selected products are listed individually below. | 40 VST3 bundles | Standard: `downspout` |

## Downspout — the 40 included products

All are native VST3 under the single `downspout` selector. MIDI generators need suitable event routing to a sound-producing instrument; effects need an audio source. Launchpad or external device integration is optional and host-specific.

| Name | What musicians use it for | Format(s) | Selection |
| --- | --- | --- | --- |
| [Ambo](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/ambo) | Build spacious stereo ambient chains for textural arrangements and atmospheric sends. | VST3 | Standard: `downspout` |
| [ArpGen](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/arpgen) | Turn captured chords or scale-derived notes into transport-synced arpeggios. | VST3 | Standard: `downspout` |
| [Basilico](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/basilico) | Play monophonic bass sounds spanning upright, electric, dub, acid and industrial colours. | VST3 | Standard: `downspout` |
| [BassGen](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/bassgen) | Generate evolving MIDI bass lines with swing and legato slides; route to your favourite bass instrument. | VST3 | Standard: `downspout` |
| [Cadence](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/cadence) | Learn a harmonic cycle and generate voiced MIDI chord progressions and comping variations. | VST3 | Standard: `downspout` |
| [Canticle](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/canticle) | A polyphonic tonal voice for warm keys, reeds, glassy plucks and pads. | VST3 | Standard: `downspout` |
| [Chipper](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/chipper) | Add vintage game-console grit with bit-depth, sample-rate and clock-jitter effects. | VST3 | Standard: `downspout` |
| [Conductor](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/conductor) | Arrange sections as timed MIDI blocks and send scene, density, energy and variation control to an ensemble. | VST3 | Standard: `downspout` |
| [Counterpointer](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/counterpointer) | Create a second melodic MIDI line that responds to the incoming phrase. | VST3 | Standard: `downspout` |
| [DrumGen](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/drumgen) | Generate and vary transport-aligned MIDI drum patterns across meters and rhythmic styles. | VST3 | Standard: `downspout` |
| [DrumKit](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/drumkit) | Synthesize an eleven-voice percussion kit with separate voice controls, mute and solo. | VST3 | Standard: `downspout` |
| [Floozy](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/floozy) | Shape unusual polyphonic textures through hybrid physical and modulation synthesis. | VST3 | Standard: `downspout` |
| [Gremlin](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/gremlin) | Perform deliberately unstable, malfunction-inspired electronic timbres with gesture and modulation controls. | VST3 | Standard: `downspout` |
| [Gremlin Driver](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/gremlin-driver) | Sequence tempo-aware MIDI modulation and action gestures for Gremlin-compatible instruments. | VST3 | Standard: `downspout` |
| [Ground](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/ground) | Construct longer-form bass patterns that follow sections and cadences, not merely a one-bar loop. | VST3 | Standard: `downspout` |
| [Harmonic Atlas](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/harmonic-atlas) | Generate changing MIDI harmonies against the host transport, including autonomous chord output. | VST3 | Standard: `downspout` |
| [Lifeform](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/lifeform) | Translate Conway's Game of Life into MIDI notes with a grid-based performance surface. | VST3 | Standard: `downspout` |
| [Lightverb](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/lightverb) | Add a compact stereo feedback-delay reverb to individual tracks or an ambience send. | VST3 | Standard: `downspout` |
| [LoopDelay](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/loopdelay) | Capture and repeat short audio passages with transport-aware delay timing for live loop manipulation. | VST3 | Standard: `downspout` |
| [Luma](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/luma) | Create grid-based MIDI performances with evolving pad agents; optional controller feedback is separate. | VST3 | Standard: `downspout` |
| [M-Mix](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/m-mix) | Vary the rhythmic flow of a MIDI phrase through probabilistic and Euclidean gating. | VST3 | Standard: `downspout` |
| [Magneto](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/magneto) | Play physically modelled engine sounds from notes; use RPM and throttle as imaginative percussion, drones or sound effects. | VST3 | Standard: `downspout` |
| [MelGen](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/melgen) | Generate MIDI melodies in transport-synced phrases with longer phrase and period structure. | VST3 | Standard: `downspout` |
| [MixGen](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/mixgen) | Generate random, quasi-random or Euclidean producer control signals for T-Mix arrangements. | VST3 | Standard: `downspout` |
| [Mnemosyne](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/mnemosyne) | Capture and recall MIDI phrases, transforming them through transposition, inversion and rotation. | VST3 | Standard: `downspout` |
| [Moka](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/moka) | Play mallet-like sounds from damped resonances, such as xylophone, glockenspiel, woodblock and glass. | VST3 | Standard: `downspout` |
| [Mosaic](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/mosaic) | Load WAV samples into four slots and vary slice selection, reverse, pitch and stereo spread. | VST3 | Standard: `downspout` |
| [Oracle](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/oracle) | Analyze passing audio for onset, level, brightness and musical activity; use its mapped control outputs in a reactive arrangement. | VST3 | Standard: `downspout` |
| [Orbit](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/orbit) | Move stereo sounds through evolving trajectories using width, distance filtering and smoothly varying motion. | VST3 | Standard: `downspout` |
| [Orchid](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/orchid) | Capture stable pitched input and sustain it as a voiced freeze, ideal for improvised drones and transitions. | VST3 | Standard: `downspout` |
| [P-Mix](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/p-mix) | Switch the flow of stereo audio probabilistically at transport-aware boundaries. | VST3 | Standard: `downspout` |
| [PaunchLad](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/paunchlad) | Perform dub-style echo throws, spring splashes, chops, dropouts and siren accents from a grid controller. | VST3 | Standard: `downspout` |
| [Polymeter](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/polymeter) | Combine four Euclidean MIDI lanes with independent lengths, pulses, rotations and ratchets. | VST3 | Standard: `downspout` |
| [Resonance Garden](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/resonance-garden) | Excite tuned resonators with incoming stereo audio and retune them using MIDI to create pitched textures. | VST3 | Standard: `downspout` |
| [Rift](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/rift) | Chop a captured stereo buffer into tempo-aware repeats, reverses, smears and slips. | VST3 | Standard: `downspout` |
| [Skream](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/skream) | Turn bass or other tracks into vocal-like dubstep growls with a resonant scream filter and rhythmic talking-mouth stage. | VST3 | Standard: `downspout` |
| [Syrinx](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/syrinx) | Synthesize birdlike vocal phrases from a physical syrinx model; play with MIDI or animate it with audio input. | VST3 | Standard: `downspout` |
| [T-Mix](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/t-mix) | Mix eight mono inputs into stereo with individual level, pan, mute and meters; useful in multi-output routing. | VST3 | Standard: `downspout` |
| [Worms](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/worms) | Explore generative melodies by navigating a Tonnetz pitch lattice against the transport. | VST3 | Standard: `downspout` |
| [Xoxolo](https://github.com/danja/downspout/tree/0514385b0adc55ef9a4f592a5d6b412e0758809f/plugins/xoxolo) | Program beats on an eleven-lane MIDI step grid, mapped by default for DrumKit. | VST3 | Standard: `downspout` |

## Explicit conditional and experimental selections

| Name | What musicians use it for | Format(s) | Selection |
| --- | --- | --- | --- |
| [NeuralNote](https://github.com/DamRsn/NeuralNote) | Convert a recorded musical phrase to editable MIDI notes using a transcription model; useful for sketching and extracting played gestures. | VST3; standalone | Conditional: `neuralnote`; exact independently authorised model required |
| [ToneShift EQ 2](https://github.com/brummer10/ToneShiftEQ) | An independent experimental equalizer with a separate processing and session identity from 1.3; use for tonal balancing and matching experiments without replacing an existing 1.3 session. | VST3, LV2, CLAP | Experimental: `toneshifteq2` |

## Additional native products — 43 products, 52 format identities

These are separate [local-source expansion](day-zero/README.md) and [stock instrument](../../pkgs/stock-expansion/README.md) interfaces, not ordinary module exports. Exact input projections and release requirements apply to each.

| Name | What musicians use it for | Format(s) | Selection |
| --- | --- | --- | --- |
| [Acoustic Loom](https://github.com/davidstokarski/st-ag) | Shape acoustic-guitar recordings or pickup signals with virtual mic placement and an integrated effects chain. | VST3 | Local source; distinct derivative |
| Agate | Load your own samples into playable zones, with multichannel outputs for further processing. | VST3 | Local-source expansion |
| [AM08 Scalar](https://github.com/alanmarcero/OpenAM-08) | Classic JP-08-style analogue polysynth colours using the retained scalar timbres; a distinct, restricted-scope product. | VST3 | Held local source; missing MIT attribution |
| [asd.4op](https://github.com/asd-303/asd.4op) | Design electronic timbres using four-operator synthesis and editable harmonic levels, from metallic attacks to smooth tones. | CLAP, VST3 | Stock local source; whole-product unfree opt-in |
| Basalt | Control dynamics using multiple compressor models and external sidechain input. | VST3 | Local-source expansion |
| Calcite Switch | Compare a reference against your processed mix using the paired Tap signal, with level-trim controls. | VST3 | Local source; paired Tap/Switch |
| Calcite Tap | Send a reference signal to Calcite Switch so you can compare source and processed material in context. | VST3 | Local source; paired Tap/Switch |
| Cerulean | Place sounds in a range of reverb environments and sculpt the tail for spacious or intimate productions. | VST3 | Local-source expansion |
| [Cloud Weave](https://github.com/FrankDrebin893/hojte-audio) | Play shimmering, sustained synth pads to fill space beneath melodies and chord changes. | CLAP, VST3 | Local source; independent offline derivative |
| Galena | Shape peaks with clipping for transient control and deliberate harmonic coloration. | VST3 | Local-source expansion |
| Halite | Suppress excessive vocal sibilance with de-essing; useful for sharp consonants and harsh cymbal bleed. | VST3 | Local-source expansion |
| Inkcap | Degrade or colour sounds through bit-depth and other character-processing controls for lo-fi production. | VST3 | Local-source expansion |
| [LovelySix](https://github.com/code-alt/LovelySix) | Create expansive stereo pads, animated leads and textured chords with paired binaural synth voices and analogue-style filtering. | CLAP, VST3 | Stock local source; whole-product unfree opt-in |
| [Low Thread](https://github.com/FrankDrebin893/hojte-audio) | Build low-frequency electronic instrument parts, from sustained bass to rhythmic basslines. | CLAP, VST3 | Local source; independent offline derivative |
| Mulberry | Create rhythmic echoes, repeating textures and feedback trails with delay-machine character choices. | VST3 | Local-source expansion |
| [OpenAM-01](https://github.com/alanmarcero/OpenAM-01) | Play SH-101-inspired subtractive synth sounds, including classic bass leads and the original publisher patch bank. | VST3 | Local-source expansion |
| [OpenAM-CZ1](https://github.com/alanmarcero/OpenAM-CZ1) | Explore phase-distortion synthesis for glassy keys, bright basses and digital timbres without hardware ROM. | VST3 | Stock local source; whole-product unfree opt-in |
| [OpenAM-K3](https://github.com/alanmarcero/OpenAM-K3) | Mix digital wave memory and user-additive harmonics with analogue-style low-pass filtering and stereo chorus. | VST3 | Stock local source; whole-product unfree opt-in |
| [OpenAM-NL3](https://github.com/alanmarcero/OpenAM-NL3) | Design virtual-analogue, FM and morphing synth patches with a broad palette of original tone programs. | VST3 | Stock local source; whole-product unfree opt-in |
| [OpenAM-R2](https://github.com/alanmarcero/OpenAM-R2) | Play two-timbre Prophet-style polysynth patches for layered pads, basses and animated keyboard textures. | VST3 | Stock local source; whole-product unfree opt-in |
| [OpenAM-SP](https://github.com/alanmarcero/OpenAM-SP) | Create Slim Phatty-inspired analogue-style basses, leads and resonant mono-synth sounds from stock parameters. | VST3 | Local-source expansion |
| [openBassSpace](https://github.com/alanmarcero/openBassSpace) | Center the low end and separately widen or colour the upper spectrum with a dual-band stereo shaper. | VST3 | Local-source expansion |
| [openClapper](https://github.com/alanmarcero/openClapper) | Synthesize pitched electronic claps by blending layered body, flam, noise and transient elements. | VST3 | Local-source expansion |
| [openDucker](https://github.com/alanmarcero/openDucker) | Create sidechain pumping, rhythmic volume contours and kick/bass separation with editable curves and triggering options. | VST3 | Local-source expansion |
| [openEDMDelay](https://github.com/alanmarcero/openEDMDelay) | Design rhythmic multi-tap echoes with tape/BBD-style feedback, reverse or shimmer effects and ducking. | VST3 | Local-source expansion |
| [openEDMFilter](https://github.com/alanmarcero/openEDMFilter) | Animate risers and transitions with two multimode filters, tempo modulation and programmable sweeps. | VST3 | Local-source expansion |
| [openFruit](https://github.com/alanmarcero/openFruit) | Arrange beats using a sixteen-track drum sampler and step sequencer; supply your own authorized samples. | VST3 | Local-source expansion |
| [openGlitchFX](https://github.com/alanmarcero/openGlitchFX) | Slice rhythmic effect changes across individual steps for intricate glitch transitions and modulation. | VST3 | Local-source expansion |
| [openHatter](https://github.com/alanmarcero/openHatter) | Build metallic electronic hi-hat tones from pitched bronze resonances and air synthesis. | VST3 | Local-source expansion |
| [openKicker](https://github.com/alanmarcero/openKicker) | Create precisely tuned kick drums with pitch dives, transient shaping, EQ and integrated effects. | VST3 | Local-source expansion |
| [openSausage](https://github.com/alanmarcero/openSausage) | Build a large, animated effect sound with saturation, reverb, pitch movement and stereo widening. | VST3 | Local-source expansion |
| [openSmacker](https://github.com/alanmarcero/openSmacker) | Synthesize tuned snares, toms, bells and rim hits by blending body, wire and transient layers. | VST3 | Local-source expansion |
| [openTunerEQ](https://github.com/alanmarcero/openTunerEQ) | Tune EQ frequencies to notes and address resonances with dynamic bands and drive. | VST3 | Local-source expansion |
| [openVanguard](https://github.com/alanmarcero/openVanguard) | Build trance and electronic patches with multiple oscillators, step trance-gating, resonant filtering and arpeggiation. | VST3 | Stock local source; whole-product unfree opt-in |
| [openWallLimiter](https://github.com/alanmarcero/openWallLimiter) | Control final peaks and meter loudness with a mastering-oriented brickwall limiter. | VST3 | Local-source expansion |
| [openZeta](https://github.com/alanmarcero/openZeta) | Shape rich digital tones with six oscillators and spectral waveshaping. | VST3 | Stock local source; whole-product unfree opt-in |
| PitchLab | Transform pitch and formant character, create vocal harmony or use MIDI/chord input with its model-enabled processing. | CLAP, VST3 | Local-source expansion |
| [Prism Bend](https://github.com/FrankDrebin893/hojte-audio) | Shift pitch for harmonized effects and creative transposition in an independent offline processor. | CLAP, VST3 | Local source; independent offline derivative |
| [Pulse Forge](https://github.com/FrankDrebin893/hojte-audio) | Design electronic drum hits with a synthesis-based drum instrument. | CLAP, VST3 | Local source; independent offline derivative |
| [Signal Kiln](https://github.com/FrankDrebin893/hojte-audio) | Shape guitar signals with amp-style coloration using an offline processor without bundled external models. | CLAP, VST3 | Local source; independent offline derivative |
| [Silica Chime](https://github.com/FrankDrebin893/hojte-audio) | Create clear, glassy bell-like synthesized tones for melodic accents and atmospheric layers. | CLAP, VST3 | Local source; independent offline derivative |
| Umber | Add colour and harmonic density through controllable saturation. | VST3 | Local-source expansion |
| Viridian | Balance tracks with selectable EQ models, from broad tonal curves to more specific corrective moves. | VST3 | Local-source expansion |

## Windows-format source compilation

These are Windows x86-64 GNU source-compile selections. They are not native Linux plugins, a Wine installer, or a promise of native Windows support. Exact local-input, toolchain and unfree gates apply; see [Windows source](WINDOWS-SOURCE.md).

| Name | What musicians use it for | Format(s) | Selection |
| --- | --- | --- | --- |
| [0xFX](https://github.com/averagenative/0xFX) | Assemble guitar and creative effect chains with amplifier, pedal and cabinet-processing options; independently authorised IRs or content may be needed. | Windows VST3, CLAP | Compile-only: `0xfx` |
| [Oiko Inton](https://github.com/oikoaudio/oikoaudio) | Coordinate MTS-ESP tuning across compatible instruments; actual tuning-host behavior requires separate checks. | Windows VST3, CLAP | Compile-only: `oiko` |
| [Oiko Weft](https://github.com/oikoaudio/oikoaudio) | Shape audio spectrally for creative filtering and frequency-focused textures. | Windows VST3, CLAP | Compile-only: `oiko` |
| [Oiko Wow](https://github.com/oikoaudio/oikoaudio) | Add pitch modulation and drifting tape-like character to instruments and effects. | Windows VST3, CLAP | Compile-only: `oiko` |
| [Gain Brain](https://github.com/xxx/tract-plugin-pack) | Adjust linked channel gains together across instances to keep relative mix levels intact. | Windows VST3, CLAP | Compile-only: `tract` |
| [Gated](https://github.com/xxx/tract-plugin-pack) | Create rhythmically gated amplitude patterns with envelope shape, swing and randomized rhythmic variation. | Windows VST3, CLAP | Compile-only: `tract` |
| [GS Meter](https://github.com/xxx/tract-plugin-pack) | Track loudness and adjust gain for controlled level-staging and clip-to-zero workflows. | Windows VST3, CLAP | Compile-only: `tract` |
| [HD26](https://github.com/xxx/tract-plugin-pack) | Thicken a mono or stereo source with unison-detune chorus followed by pseudo-stereo spreading. | Windows VST3, CLAP | Compile-only: `tract` |
| [Imagine](https://github.com/xxx/tract-plugin-pack) | Shape stereo width by frequency range, choosing where a mix stays focused or becomes wider. | Windows VST3, CLAP | Compile-only: `tract` |
| [Lincoln](https://github.com/xxx/tract-plugin-pack) | Bring forward quiet detail and contain peaks using three-band upward and downward compression. | Windows VST3, CLAP | Compile-only: `tract` |
| [Miff](https://github.com/xxx/tract-plugin-pack) | Draw a convolution filter kernel to sculpt unusual spectral colour and frequency responses. | Windows VST3, CLAP | Compile-only: `tract` |
| [Minitosis](https://github.com/xxx/tract-plugin-pack) | Choose one effect and animate its controls with drawable modulation envelopes. | Windows VST3, CLAP | Compile-only: `tract` |
| [Multosis](https://github.com/xxx/tract-plugin-pack) | Build evolving multi-effect sequences on a grid, modulating each row with custom curves. | Windows VST3, CLAP | Compile-only: `tract` |
| [Nap](https://github.com/xxx/tract-plugin-pack) | Draw the decay, width and tone of a character reverb tail to sculpt spaces and transitions. | Windows VST3, CLAP | Compile-only: `tract` |
| [Pope Scope](https://github.com/xxx/tract-plugin-pack) | Compare synchronized waveforms from multiple tracks to inspect transient shape and phase relationships. | Windows VST3, CLAP | Compile-only: `tract` |
| [Satch](https://github.com/xxx/tract-plugin-pack) | Saturate a sound spectrally while aiming to retain quieter detail beneath the peaks. | Windows VST3, CLAP | Compile-only: `tract` |
| [Six Pack](https://github.com/xxx/tract-plugin-pack) | Add parallel saturation to selected frequency bands for focused harmonic enhancement. | Windows VST3, CLAP | Compile-only: `tract` |
| [Tinylimit](https://github.com/xxx/tract-plugin-pack) | Tame track-level peaks with a compact wideband limiter. | Windows VST3, CLAP | Compile-only: `tract` |
| [Warp Zone](https://github.com/xxx/tract-plugin-pack) | Transform familiar sounds through spectral shifting and stretching for unusual harmonic textures. | Windows VST3, CLAP | Compile-only: `tract` |
| [Wavetable Filter](https://github.com/xxx/tract-plugin-pack) | Use wavetable frames as convolution filter kernels to morph the frequency character of incoming audio. | Windows VST3, CLAP | Compile-only: `tract` |

## Withheld and catalogue-only named candidates

None of these held selectors can be enabled merely by setting unfree. Format references here describe candidate or upstream scope, not a delivered plugin. Provider alternatives share identities with the CPU product; they are not extra instruments.

| Name | What musicians use it for | Format(s) | Selection |
| --- | --- | --- | --- |
| [INTERSECT](https://github.com/tucktuckg00se/INTERSECT) | Slice and reshape sampled audio with time-stretching; optional stem separation is a distinct model/provider feature. | VST3 candidate | Withheld: `intersect`, `intersect-cuda12`, `intersect-migraphx` |
| [Gunk](https://github.com/cemkod/gunk) | Turn incoming pitch into a bass-synthesis layer; the effect/instrument hybrid has separate cabinet-content requirements. | VST3 upstream | Withheld: `gunk` |
| [MechanOdd](https://github.com/odoare/Mechanodd) | Explore physically modelled instrument sounds and synthetic resonant textures. | VST3 candidate; standalone | Withheld: `mechanodd` |
| [RdPiano](https://github.com/giulioz/rdpiano) | A physical-model piano instrument for keyboard performance without a conventional sample-piano workflow. | VST3, LV2 candidate; standalone | Withheld: `rdpiano` |
| [OpenKick](https://github.com/navidsatarmaker/OpenKick) | Make room for kick drums using volume ducking and transient-oriented sidechain control; not a drum synthesizer. | VST3 candidate; standalone | Withheld: `openkick` |
| [Lumen](https://github.com/pixelsncodes/lumen) | Turn visual forms into wavetable synthesis with its image-to-tone engine. | VST3 candidate; standalone | Withheld: `lumen` |
| [MT Power Drum Kit](https://www.powerdrumkit.com/) | Compose and arrange acoustic-style drum grooves using a drum instrument. | VST3 candidate | Withheld: `mt-power-drum-kit` (vendor review) |
| [OpenAM-08 (stock)](https://github.com/alanmarcero/OpenAM-08) | JP-08-inspired polysynth sounds; the exact original product and content remain distinct from AM08 Scalar. | Not admitted | Held stock product |
| [KONSEQUENT73](https://github.com/swtdr34mz-afk/Konsequent-37) | A firmware-free synthesizer project for MIDI-driven electronic instrument parts. | VST3, LV2 upstream; standalone | Catalogue only; unresolved source/asset scope |

## Discovery catalogue — additional upstream projects

The [104-repository discovery catalogue](../../catalog/audio-104.json) contains upstream projects beyond the selections above. The following entries are not installable FOSS-Plugins packages. Upstream format claims are not verified package output. A suite, project scaffold or utility may not expose an individual plugin. The linked repository and its documentation are the authority for features and suitability.

| Name | What musicians use it for | Format(s) | Selection |
| --- | --- | --- | --- |
| [Fuimadane-DrumCloud](https://github.com/Chmod666music/Fuimadane-DrumCloud) | Scatter and overlap grains of your own samples to create evolving clouds and experimental textures. | CLAP, VST3, AU | Discovery: AUDIO-001 |
| [SmoothieVST](https://github.com/kanxshk/SmoothieVST) | A vocal-cleanup portfolio scaffold for exploring de-essing and plosive control; current public audio passes through unchanged. | VST3 | Discovery: AUDIO-002; not established runnable product |
| [Miserere](https://github.com/basilica-audio/Miserere) | Blend parallel optical/FET compression and slap delay to give vocals density, punch and depth. | VST3, AU | Discovery: AUDIO-003 |
| [Giannitune](https://github.com/jonnygucci1/Giannitune) | Correct or stylize vocal intonation with a pitch-processing effect. | VST3, AU | Discovery: AUDIO-004 |
| [klinker](https://github.com/spacebabies/klinker) | A development project exploring delayed and reverberant vocal textures; planned features are not current functionality. | VST3 | Discovery: AUDIO-005 |
| [CleanVoice](https://github.com/zenoxart/CleanVoice) | Shape a vocal through a nine-stage processing chain rather than assembling separate processors. | VST3, AU | Discovery: AUDIO-006 |
| [Seraph](https://github.com/basilica-audio/Seraph) | Polish vocal or choir layers using air, de-essing, doubling and compression. | VST3, AU | Discovery: AUDIO-007 |
| [crispy](https://github.com/ayanumich/crispy) | Refine a vocal's tone, dynamics, sibilance and harmonic color in one processing strip. | VST3, AU | Discovery: AUDIO-008 |
| [chorale](https://github.com/rithulkamesh/chorale) | Build vocal harmony textures with up to eight voices. | VST3, AU | Discovery: AUDIO-009 |
| [SmartComp](https://github.com/frankknebeljanssen-create/SmartComp) | Control vocal peaks and dynamics through automatic-threshold compression and limiting. | VST3, AU | Discovery: AUDIO-010 |
| [Mahogany](https://github.com/sammythayermusic-ship-it/Mahogany) | Shape vocal tuning, EQ and compressor character; optional neural processing has separate requirements. | VST3, AU | Discovery: AUDIO-011 |
| [vocal-gate](https://github.com/dan-k-k/vocal-gate) | Explore an AI-assisted gate for removing speech or artifacts from audio; model and efficacy are separate questions. | VST3, AU | Discovery: AUDIO-012 |
| [arps-euclidya](https://github.com/chalkwalk/arps-euclidya) | Drive a synth with Euclidean MIDI arpeggios and modular rhythmic patterns. | VST3, CLAP | Discovery: AUDIO-014 |
| [HayesPlugins](https://github.com/Emmet-Hayes/HayesPlugins) | Assemble a mix chain from eight effects spanning equalization, dynamics, distortion, pitch and time effects. | VST3, AU | Discovery: AUDIO-015 |
| [plaits-vst](https://github.com/masseyis/plaits-vst) | Explore the sound palette of the Plaits macro-oscillator in a polyphonic virtual instrument. | VST3, AU | Discovery: AUDIO-016 |
| [sherpa-synthesizer](https://github.com/tparker48/sherpa-synthesizer) | Use terrain images as the basis for unusual synthesized waveforms and timbres. | VST3, AU | Discovery: AUDIO-017 |
| [Dihtortion](https://github.com/ClyntiaAikaHanaa/Dihtortion) | Color guitar or other audio with asymmetric folding, amplifier response and cabinet/room IR processing. | VST3 | Discovery: AUDIO-018 |
| [tiptoe](https://github.com/conjius-dp/tiptoe) | Reduce unwanted spectral noise using a learned profile; evaluate its effect on quiet musical detail. | VST3, AU | Discovery: AUDIO-019 |
| [Waveletizer](https://github.com/natelaferney/Waveletizer) | Change the harmonic character of sound using wavelet-band gain and soft clipping. | VST3 | Discovery: AUDIO-021 |
| [open-synth](https://github.com/Blackshield-Company/open-synth) | Combine synth textures and sample-ROMpler playback; sound-library terms remain separate. | VST3, CLAP, AU | Discovery: AUDIO-022 |
| [polez-vst](https://github.com/audiohacking/polez-vst) | A research-oriented audio inspection and sanitization wrapper; its efficacy is an upstream claim, not verified by FOSS-Plugins. | CLAP, VST3, AUv2 | Discovery: AUDIO-023 |
| [botanica-vst](https://github.com/Aelmgren/botanica-vst) | Create procedural nature-like ambience without arranging a conventional music instrument. | VST3 | Discovery: AUDIO-024 |
| [Lazerator](https://github.com/ClyntiaAikaHanaa/Lazerator) | Smear the phase response around transients for unusual attack textures. | VST3, AU | Discovery: AUDIO-025 |
| [Noctuary](https://github.com/reneweller-coding/Noctuary) | Explore long drones and ambient harmony in just intonation with a generative synthesizer. | VST3, LV2, AU | Discovery: AUDIO-026 |
| [valvra](https://github.com/hwangtab/valvra) | Give tracks dynamic tube- and transformer-inspired coloration. | VST3, AU | Discovery: AUDIO-027 |
| [hott-master-vst](https://github.com/pndias/hott-master-vst) | Shape a master bus using resonance control, equalization, compression, clipping and limiting. | VST3 | Discovery: AUDIO-028 |
| [AssEffect](https://github.com/Wamphyre/AssEffect) | Texture tracks with cassette, vinyl and damaged-equipment-inspired lo-fi character. | VST3 | Discovery: AUDIO-029 |
| [ChainMaid](https://github.com/GareBear99/ChainMaid) | Create pumping or ducking contours and route triggers for rhythmic sidechain control. | Not established | Discovery: AUDIO-030 |
| [MeterMaid](https://github.com/GareBear99/MeterMaid) | Inspect loudness and mastering levels while preparing a mix. | VST3, AU | Discovery: AUDIO-031 |
| [MultiMaid](https://github.com/GareBear99/MultiMaid) | Shape dynamics independently across frequency bands. | Not established | Discovery: AUDIO-032 |
| [MixMaid](https://github.com/GareBear99/MixMaid) | Adjust spectral balance when refining a dense mix. | VST3, AU | Discovery: AUDIO-033 |
| [GlueMaid](https://github.com/GareBear99/GlueMaid) | Bind a bus of sounds together using dynamics control. | VST3, AU | Discovery: AUDIO-034 |
| [BassMaid](https://github.com/GareBear99/BassMaid) | Emphasize low-end presence and reinforce sub-frequency energy. | VST3, AU | Discovery: AUDIO-035 |
| [FreeEQ8](https://github.com/GareBear99/FreeEQ8) | Address frequency problems or shape tone with dynamic and linear-phase parametric EQ. | VST3, AU | Discovery: AUDIO-036 |
| [DirtyBoy](https://github.com/ajsprojects/DirtyBoy) | Drive audio into saturation or more pronounced distortion. | VST3 | Discovery: AUDIO-037 |
| [Garbage](https://github.com/Jaybee18/Garbage) | Use waveshaping to create aggressive or subtle harmonic distortion. | VST3 | Discovery: AUDIO-038 |
| [GuitarStrumSequencer](https://github.com/allenloves/GuitarStrumSequencer) | Generate guitar-like MIDI strumming gestures; route them to an instrument rather than expecting sampled guitar audio. | VST3, AU | Discovery: AUDIO-039 |
| [8x8](https://github.com/backpain22/8x8) | Play electronic 808-style bass tones using a dedicated instrument. | VST3 | Discovery: AUDIO-041 |
| [timelagfilter](https://github.com/sauraen/timelagfilter) | Rework phase and timing in sound using a time-domain filter. | VST3 | Discovery: AUDIO-042 |
| [Dispenser](https://github.com/wheatBread1306/Dispenser) | Use cascaded all-pass filters to alter transient dispersion and create unusual phase textures. | VST3 | Discovery: AUDIO-043 |
| [Therum](https://github.com/GareBear99/Therum_JUCE-Plugin) | A wavetable synthesis project for designing electronic tones. | VST3, AU | Discovery: AUDIO-044 |
| [FreeVox8](https://github.com/GareBear99/FreeVox8) | Explore vocoding, spectral freeze and morphing; the high-resolution backend is still described as a scaffold. | VST3 | Discovery: AUDIO-045 |
| [suppressor](https://github.com/affinedsp/suppressor) | Reduce noise in guitar DI by targeting different frequency bands. | VST3, CLAP | Discovery: AUDIO-046 |
| [OpenVoxTuner](https://github.com/EiffelBS/OpenVoxTuner) | Correct pitch or design harmonies with an editable vocal tuning curve. | VST3, AU | Discovery: AUDIO-048 |
| [wet-diaper](https://github.com/conjius-dp/wet-diaper) | Add deliberately distorted coloration for sound-design experiments. | VST3, AU | Discovery: AUDIO-049 |
| [DISTROAR-Distortion-Plugin](https://github.com/melinteflxrin/DISTROAR-Distortion-Plugin) | Distort guitar or creative audio for heavier timbres. | VST3 | Discovery: AUDIO-051 |
| [Caravan](https://github.com/biferdou/Caravan) | Add warmth, spectral shaping and stereo treatment to a vocal. | VST3 | Discovery: AUDIO-052 |
| [jove](https://github.com/DatanoiseTV/jove) | Build leads, basses and pads using an analogue-inspired polyphonic synthesizer. | VST3, AU | Discovery: AUDIO-053 |
| [MegaCrusher](https://github.com/lluisestape-upc/MegaCrusher) | Crush bit depth and distort tracks for coarse, digital textures. | VST3 | Discovery: AUDIO-054 |
| [purrification](https://github.com/AlexSabaka/purrification) | Synthesize cat-like vocal sounds using physical modelling for novelty or sound design. | VST3, AU | Discovery: AUDIO-055 |
| [AudioVisualiser](https://github.com/iLucaH/AudioVisualiser) | Inspect audio visually through real-time 2D/3D displays. | VST3 | Discovery: AUDIO-056 |
| [snida](https://github.com/SungamMagnus/snida) | Explore timestretching and slicing in a plugin project whose separate firmware/DSP scope is not a package offering. | VST3, AU | Discovery: AUDIO-057; embedded firmware scope separate |
| [Silentium](https://github.com/basilica-audio/Silentium) | Tighten noisy recordings or rhythmic signals with lookahead and hysteresis gating. | VST3, AU | Discovery: AUDIO-058 |
| [ArSonKuPik / vst-enhancer](https://github.com/masarray/vst-enhancer) | A product/distribution site for an enhancer; independently runnable open source is not established. | VST3 | Discovery: AUDIO-059; not established runnable product |
| [ADLplug-Next](https://github.com/yumasansansan/ADLplug-Next) | Compose chip-inspired FM sounds with the OPL/OPN synthesis family. | VST3, LV2, AU, AAX | Discovery: AUDIO-060 |
| [Braun RB-26](https://github.com/sneed-and-feed/braun_rb-26) | Create algorithmically synthesized acoustic spaces and reverberant textures. | VST3, CLAP, AU | Discovery: AUDIO-061 |
| [Braun AS-42](https://github.com/sneed-and-feed/braun_as-42) | Explore ambient generation, felt-piano tones and microtonal drones. | VST3, AUv2 | Discovery: AUDIO-062 |
| [Braun MR-16](https://github.com/sneed-and-feed/braun_mr-16) | Shape struck tones and modal resonance with a synthesizer. | VST3, CLAP, AU | Discovery: AUDIO-063 |
| [firefly-synth-2](https://github.com/sjoerdvankreel/firefly-synth-2) | Patch modulation and synthesis in a semi-modular instrument with a separate FX plugin. | VST3, CLAP | Discovery: AUDIO-069 |
| [fogpad](https://github.com/igorski/fogpad) | Freeze a reverb tail, filter it or pitch-shift it to create evolving spaces. | VST3, VST2, AU | Discovery: AUDIO-070 |
| [Plasma](https://github.com/Dimethoxy/Plasma) | Shape gritty textures through asymmetric distortion and resonant filtering. | VST3, LV2, AU | Discovery: AUDIO-071 |
| [ToneTwistPlugs](https://github.com/brummer10/ToneTwistPlugs) | Explore a suite of guitar-style drive and pedal effects, including MetalTone. | LV2, VST2, VST3, CLAP, AU | Discovery: AUDIO-072 |
| [niner](https://github.com/hyperfocusdsp/niner) | Layer kick drum synthesis and sequencing with a clap voice. | VST3, CLAP | Discovery: AUDIO-073 |
| [spiro](https://github.com/p-o-l-e/spiro) | A pre-alpha semi-modular synth project for experimenting with flexible synthesis routing. | VST | Discovery: AUDIO-074 |
| [badhumors](https://github.com/niflheimmer/badhumors) | Sequence up to four effects for rhythmic glitches and transitions. | VST, VST3, AU | Discovery: AUDIO-075 |
| [delirion](https://github.com/igorski/delirion) | Animate a sound with multiband Doppler chorus, detuning, distortion and reverberation. | VST3, AU | Discovery: AUDIO-076 |
| [autokit](https://github.com/Hornfisk/autokit) | Explore and classify drum samples on a two-dimensional library map, then program a sequence. | VST3, CLAP | Discovery: AUDIO-077 |
| [Sub_Dominant-VST](https://github.com/astriiddev/Sub_Dominant-VST) | Add octave-up and octave-down fuzz for thicker bass or guitar textures. | VST3 | Discovery: AUDIO-078 |
| [They/Them](https://github.com/nanokataclysm/they-them) | Alter the pitch and formant character of a voice. | VST3 | Discovery: AUDIO-080 |
| [Hikaru Lumen Linux port](https://github.com/hikarucorporation/hikaru-lumen-linux) | Explore image-derived wavetable synthesis in a related Lumen Linux port; not the same source as the held Lumen recipe. | VST3 | Discovery: AUDIO-081 |
| [SolarSynth](https://github.com/IUSmusic/SolarSynth) | Experiment with solar-physics-themed synthesis. | VST3 | Discovery: AUDIO-082 |
| [MXTune-reborn](https://github.com/alexander-shch/MXTune-reborn) | Correct or creatively snap pitch to a scale and use MIDI mapping for control. | VST3, AU | Discovery: AUDIO-084 |
| [humus](https://github.com/phobos-instruments/humus) | Patch instruments, effects and visual components in a modular musical environment. | VST3, AU | Discovery: AUDIO-085 |
| [JC120-Plugin](https://github.com/maluscomas/JC120-Plugin) | Explore JC-120-inspired amp coloration, BBD chorus and spring-reverb character. | VST3, AU | Discovery: AUDIO-086 |
| [wavelollies](https://github.com/a1exwang/wavelollies) | View frequency activity over time through a spectrogram. | VST3 | Discovery: AUDIO-087 |
| [SpaceMaid](https://github.com/GareBear99/SpaceMaid) | Shape depth, width and ambience when placing instruments in a mix. | VST3, AU | Discovery: AUDIO-088 |
| [Sledge Distortion](https://github.com/elarmuzik1993/Distortion) | Design clipping and EQ curves and explore NAM profile-based guitar coloration; external models remain separate. | VST3, AU | Discovery: AUDIO-089 |
| [OBSIDIAN-Neural](https://github.com/innermost47/ai-dj) | A live AI loop-generation instrument project; model/content availability and performance remain unestablished. | VST3, AU | Discovery: AUDIO-090 |
| [Default Distortion](https://github.com/lsooxlla8/default_distortion) | Explore harmonic color with a thirty-algorithm multiband saturation and distortion effect. | VST3, AU, LV2 | Discovery: AUDIO-091 |
| [WetDelay](https://github.com/yonie/WetDelay) | Route 1980s-style digital echoes on a fully wet send using its 24 kHz/12-bit character. | VST3, AU | Discovery: AUDIO-092 |
| [WetReverb](https://github.com/yonie/WetReverb) | Use five vintage digital-reverb modes in a fully wet send effect. | VST3, AU | Discovery: AUDIO-093 |
| [WetEQ](https://github.com/yonie/WetEQ) | Shape broad musical tone using a four-band British-console-inspired EQ. | VST3, AU | Discovery: AUDIO-094 |
| [WetCompressor](https://github.com/yonie/WetCompressor) | Control transients and vocal/guitar dynamics with 76-style FET compression and external sidechain. | VST3, AU | Discovery: AUDIO-095 |
| [mpvst](https://github.com/PyDevices/mpvst) | Explore programmable instruments and effects through MicroPython script-host components. | VST3 | Discovery: AUDIO-096 |
| [ax330g](https://github.com/neglectware/ax330g) | Explore guitar multi-effects inspired by the Korg AX30G/AX300G. | VST3, AU | Discovery: AUDIO-098 |
| [AfroVocal Presets](https://github.com/zephvibez-lab/AfroVocal-Presets) | Shape vocals with channel-strip processing, pitch correction and preset generation. | VST3 | Discovery: AUDIO-099 |
| [abcTrain / ABC Learner suite](https://github.com/bogggare567/abcTrain) | Practice listening and compare sound changes with the ABC ear-training application and Learner EQ, Comp and Verb plugins. | VST3, AU | Discovery: AUDIO-100 |
| [hollow_plugin](https://github.com/lheiler/hollow_plugin) | Build abrasive or evolving textures using an eight-module distortion effect. | VST3, AU | Discovery: AUDIO-103 |
| [comp76fx](https://github.com/BurningTreeC/comp76fx) | Compare three distinct FET compressor circuit revisions for drum, vocal or bus dynamics. | CLAP, VST3, AUv2 | Discovery: AUDIO-104 |

### Applications and discovery scope

- AUDIO-102 is excluded from the plugin list because it requires a user-supplied ROM.
- [nota](https://github.com/nota-daw/nota) is a DAW/host, not an instrument or effect.
- Standalone companions, such as the plug-in GUIs available as independent apps, are not counted as additional plugin identities.
- The discovery repository entries already described above are AUDIO-013, 020, 040, 047, 050, 064–068, 079, 083 and 097. The 104 repository records are not additive to the native/Windows plugin product counts.
- See [the package inventory](INVENTORY.md) for selectors, [factory content](FACTORY-CONTENT.md) for banks and model terms, and [the dependency map](DEPENDENCIES.md) for infrastructure.
