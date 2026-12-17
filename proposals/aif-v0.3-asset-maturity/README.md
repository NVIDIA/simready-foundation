# AIF v0.3 · Published asset maturity

An OEM publisher can mark a model as preliminary so a facility designer can decide whether to use its engineering data. Before opening USD, the designer can read the publisher’s state and vocabulary and save the package ID alongside the design. This proposal applies to existing AIF assets across thermal, electrical and network workflows.

## What gets decorated

Maturity is optional for the package and independently for each asset. At package creation, the publisher may select any subset of declared USD roots. Omit the maturity sidecar when no asset has a claim. Otherwise, write the claims to the proposed UTF-8 JSON file, `.metadata/com.nvidia.simready.maturity.json`. Each selected root has one claim covering the entire asset. Individual USD properties keep their existing definitions and values.

The [metadata sheet](metadata.csv) lists the fields. The [JSON Schema](schema.json) defines the proposed `1.0` encoding. The [example](example.json) gives a synthetic CDU the value `preliminary` and leaves the compute rack in the same package undeclared. The state names describe the publisher’s assessment of its data. Independent validation and certification evidence belongs in conformance records under `PKG.CONF.001`.

## Publishing and reading a claim

1. **Identify the asset.** Use the exact package-relative USD entry from `.metadata/com.nvidia.simready.root_usds.json`. Include the target path and maturity value for every claim. Each root can have zero or one claim. Core defines the root list under `PKG.CONF.002`.
2. **Identify the vocabulary.** Sidecar format `1.0` identifies the standard vocabulary for the four bare, case-sensitive values `estimated`, `preliminary`, `validated` and `released`. A publisher using another vocabulary writes its qualified value as `vocabulary:state`. Readers preserve extension fields at the document and claim levels when copying or republishing.
3. **Bind the claim to the package.** When publishing any claim, register the root list and maturity sidecar by filename and byte hash in the `metadata` array of `com.nvidia.simready.packaging.json`. Both registrations participate in `package_hash`. The same rule applies to packages with and without a bill of materials. The Core packaging contract defines the manifest, metadata and hash rules. [PKG.DEF.001 and PKG.META.001](../../nv_core/tiers/simready_foundation_tier_core/simready/foundation/tier_core/rules_and_reqs/packaging/packaging_core/requirements) · [Root USD entries](../../nv_core/tiers/simready_foundation_tier_core/simready/foundation/tier_core/rules_and_reqs/packaging/conformance_metadata/requirements/root-usds.md)
4. **Retrieve the claim.** Resolve the saved `package_id`, verify the registered metadata against its digests and `package_hash`, then select the claim for the requested root. Report the package ID, vocabulary and state. An unfamiliar vocabulary is reported as unsupported with its raw value intact. If the sidecar is absent or the requested root has no claim, report “not declared.” The asset name supplies no default. Malformed or unregistered claims produce an error.
5. **Revise the claim.** Publish the revision under a new `package_id` and `package_hash`. When the USD assets are byte-for-byte identical, `content_hash` can stay the same. Keep the first package available under its original ID so a consumer can recover the exact claim used in an earlier design.

## Review and verification

Reviewers are being asked to settle the filename, encoding and version, vocabulary ownership and states, and the use of registered root paths to identify the assets a publisher chooses to decorate. Core versus DSX-first ownership and the eventual profile and requirement revisions are also open. The Core baseline is `Package@1.0.0` and `Package-NoBOM@1.0.0`. This checkout maps `FET_030_STANDARD@0.1.0` to `CAP030_PackagingCore.0-1-0`.

Run the offline contract checks from the repository root with the Core tier, `pytest` and `jsonschema` installed. The tests use the repository’s existing synthetic CDU and compute rack in temporary packages.

```sh
git lfs pull --include='nv_core/tiers/simready_foundation_tier_aif/tests/fixtures/synthetic/Synthetic_CDU/**,nv_core/tiers/simready_foundation_tier_aif/tests/fixtures/synthetic/Synthetic_ComputeRack/**'
python -m pytest -q proposals/aif-v0.3-asset-maturity/test_proposal.py
```

Production publishing and catalog retrieval are separate deliverables.
