# Audio repository catalogue

The machine-readable [audio catalogue](../catalog/audio-104.json) records
upstream repository identities, source and platform references,
delivery routes and acceleration evidence. Repository IDs are not
plugin-product or format counts; a repository can contain a suite,
application, scaffold, several plugin identities or no installable plugin.

## Find a package

```sh
nix eval --json .#catalog
nix eval --json .#packages.x86_64-linux --apply builtins.attrNames
```

Use the actual package export list for installation decisions. Catalogue
entries can be source-only, Windows-only, uncertain or held. Upstream
release references do not establish exact local file contents, rights
or runtime compatibility.

| State | Meaning |
| --- | --- |
| Catalogued | Repository metadata and source references. |
| Packaged | A real available package definition for the relevant product. |
| Acquired | Exact authorised input bytes obtained and identified. |
| Built | Particular source/package output compiled or realised. |
| Runtime-tested | Specific product version, format and host functions exercised. |

The [acceleration matrix](acceleration-matrix.md) describes source
capabilities and backend routes; [acceleration validation](acceleration-validation.md)
explains the evidence levels. A provider, API or binary availability
is not proof of actual accelerated execution.

The [Windows references](windows-plugin-acquisition.md) are discovery
metadata only. Windows-format execution under Wine differs from native
Windows. The separate [parked draft PR #1](https://github.com/jee-mj/foss-plugins/pull/1)
is not an installable release. Upstream package licences and third-party
asset terms remain independent of catalogue inclusion.

See [before installing](before-you-install.md), [dependencies](release/DEPENDENCIES.md)
and [verification](release/VERIFICATION.md).
