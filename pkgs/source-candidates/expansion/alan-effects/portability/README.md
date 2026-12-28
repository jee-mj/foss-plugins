# Alan effects positive source inputs

The manifests describe 630 code/metadata leaves and 43 held artwork
references. The artwork has no materializer input IDs. Each of the 13
partial source NARs is distinct from its complete recipe NAR; partial
trees are never valid complete build inputs.

The 13 supplemental notice projections use exact immutable license
origins and byte receipts (seven overlays are intentionally empty).
Empty supplemental overlays do not remove licensing obligations.
The framework manifest pins the exact JUCE security revision and
applicable notice hashes. No automatic acquisition is implemented.

```sh
python3 portability/replay.py source-partial alan-effects-openClapper local-code-map.json fresh-code-only-directory
python3 portability/replay.py notice alan-effects-openClapper-notices local-notice-map.json fresh-notice-directory
python3 portability/replay.py framework-verify /existing/reviewed/framework
python3 portability/test-materialize.py
```

Maps supply exact reviewed local regular files only. The materializer
checks paths, file set, modes, SHA and NAR. Never obtain the held artwork
to satisfy a hash reference without independent rights review. Exact
full source/asset/notice coverage and clean-machine reproducibility remain
outstanding.
