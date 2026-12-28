# NeuralNote model input

The conditional source recipe for NeuralNote 1.1.0 requires the independently
authorised local file features_model.ort. The expected SHA-256 is
d04950c724bdca20410f45f978cb86e0dd8cfaf1c8de686d79bfe8451800069a
and size 176672 bytes. The recipe verifies both and refuses substitution.
It does not download, bundle or grant permission to obtain the model.

The upstream plugin code and model have separate terms. In particular,
do not infer commercial use or redistribution permission for a model from
the plugin licence. Ensure the exact local input is lawfully supplied and
its terms permit the intended use. Keep the file outside the repository;
unfree opt-in is not content-rights approval. No generic inference or model
source assurance is implied.

Select the conditional package only after that independent review; the
Nix fixed-file requirement provides the exact missing-input diagnostic.
See the [notice ledger](../NOTICE-LEDGER.md).
