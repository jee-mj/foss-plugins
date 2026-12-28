# Factory content and conditional distribution

The FOSS-Plugins recipe licence does not relicense an upstream plugin's code, sound bank, artwork, font, sample, impulse response, model, firmware, binary or installer. For the exact pinned revision and selected format, record (a) source and dependency licences, (b) factory asset provenance and applicable grants, (c) local acquisition and use eligibility, and (d) redistribution eligibility for each delivery channel. A public URL, available download, hash, free-of-charge offer, Nix unfree option or successful build does not establish (d).

## Content rules

- Ordinary scalar synthesizer parameters, harmonic coefficients and virtual oscillator algorithms are not automatically a recording, melody, or hardware ROM. Conversely, a preset file may contain timed sequences, embedded waveforms, samples or manufacturer material. Review metadata and provenance independently; do not infer rights from its extension or from a code licence.
- Whole-product opt-in is required for the [eight original stock instruments](STOCK-REVIEW.md). Preserve the documented original factory scope. If an authorized input is unavailable, withhold the original build; do not retrieve or reconstruct protected music, ROM, or factory content to fill the gap.
- Exclude products requiring user-supplied firmware to function; optional hardware functionality of a software-mode synth is distinct. No proprietary ROM/firmware delivery, acquisition, or automatic import is in scope.
- Keep restricted assets, credentials, local studio libraries and model weights out of public source archives, shared builders and caches. Preserve ordinary user-local import only where supported, with no automatic download and no overwrite of user content. Provide no pre-populated external music library.
- When users explicitly choose a package with unfree classification, that is an installation selection, not permission to acquire an unauthorized input, reproduce protected content, or republish the output.

## Specific content and source boundaries

| Product / group | Current boundary | Remaining evidence |
| --- | --- | --- |
| Downspout 0.16.2 / DrumGen | Code and 50 source-bundled templates remain within the free-classified package; no external template download. Exact source rev 0514385b0adc55ef9a4f592a5d6b412e0758809f carries MIT; template source attribution includes Carmine T. Guida teaching reference. | Preserve MIT notice and source attribution; distinguish reference/teaching credit from independent third-party grant. Existing manifest and loader/package checks prove installation, not blanket independent rights or permission to publish performances. Campione/Sidecar are excluded. |
| Original OpenAM-08 | Stock OpenAM-08 is not qualified. AM08 Scalar, if separately provided, has a distinct identity and remains held. | Confirm full MIT attribution for bq_jp08_tables.h (Emil Norrmann credited but complete notice absent); original mixed timed pattern data separate. The scalar format does not establish stock-package qualification. |
| KONSEQUENT73 | Catalogue-only, not buildable stock candidate. | Four required shared header grants, stock factory and legacy asset provenance, ordinary offline wrapper/dependency graph; core DSP proof is not full package. |
| Gunk | Conditional reserved choice; GPL plugin code and publisher free-demo IR subset reviewed separately. | Bind exact Shift Line Bass HD 125 ms demo subset provenance and permitted distribution, preserve attribution, reconcile source terms, additional presets/wavetables and exact Windows/Linux release. Free sample offer is not permission to mirror the demo or combined artifact. |
| MT Power Drum Kit | Proprietary freeware, exact vendor EULA/ZIP not verified for recipe, conditional manual review; local installed-copy test not release package proof. | Verify exact version/vendor ZIP, EULA and patch rights for acquisition/use/redistribution. No mirror, cache or binary delivery. |
| DrumCloud 1.9.0 | Discovery only; custom licence unresolved. | Exact upstream licence and archive/bundle scope. |
| OpenKick, Lumen, MechanOdd, RdPiano | Conditional; local installed-copy tests not release proof. | OpenKick README MIT claim vs full copyright grant; Lumen project/submodule MIT and artwork scope; MechanOdd project grant absent despite dependency licences; RdPiano project grant ambiguous. Confirm selected exact source/outputs. |
| NeuralNote | Code recipe Apache-2.0 and framework terms; manual model gate. | Basic Pitch model rights (CC BY-NC 4.0 reported in review), exact conversion lineage and embedded CNNs; no commercial model use or redistribution implied. |
| INTERSECT and Audio Restoration VST | CPU code selection distinct from external model and GPU provider runtime. | Exact ORT archives, Microsoft and third-party notice sets, provider runtime rights/ABI and output closure, and separately granted model use. Do not claim runtime QA for evaluation-only providers. |
| REEV-R / Space Dust / amsynth | Factory resources restored or reviewed in native builds; source licence and asset scope remain separate. | REEV-R embedded IR provenance, Space Dust preset/font scope, amsynth bank/skin provenance and full combined notice closure. |
| Other expansion candidates | Source metadata/projection proofs not complete corresponding source or clean-machine authorization. | Resolve per-package artwork, SDK and dependency notices; no unrestricted public delivery by inheritance. |

The supported catalogue is limited to the explicitly documented product list; a discovery entry is not an installable package.
