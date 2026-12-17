# Capability: `CAP216_PcbDeliveryPackage`

| **Property** | **Value** |
|--------------|-----------|
| Contract | `CAP216_PcbDeliveryPackage` |
| Runtime | `OpenUSD` |
| Proprietary Techs | `None` |
| Versions | `0-1-0`, `1-0-0` |
| Domain | PCB AOI (USD input contract) |

## Description

**PCB Delivery Package.** What makes a PCB export a relocatable, traceable package: every reference and payload
resolves and uses a relative asset path; the board root declares a package manifest (the inventory of
files the package contains); provenance names the generator and a content hash; and file names are
clean ASCII without spaces or parentheses.

These are the rules a receiving pipeline checks before it opens anything else, and the ones an
exporter can satisfy without knowing anything about the board. The manifest and provenance
requirements apply to a board root; a component package file has none and passes them vacuously.

Requirement levels follow the PCBA to USD Input Contract 1.1.0. The grouping of requirements into
capabilities is defined by this tier. The entity this capability describes is **the delivered file set**.
Fields whose upstream data is not yet available are declared with
`pcba:prov:<attr> = "not_yet_available"` and reported as declared gaps rather than failures.

## Dependency Graph

The PCB capabilities are composed by the [PCB-Assembly](../profiles/pcb_assembly.md) profile; the
board-level ones also form [PCB-Board](../profiles/pcb_board.md), and the package-level ones form
[PCB-Component](../profiles/pcb_component.md). Dependencies are editorial: the contract JSON declares none.

This capability has no dependencies.

```{mermaid}
flowchart LR
    CAP211["CAP211_PcbComponentIdentity\n1-0-0"]
    CAP212["CAP212_PcbComponentGeometry\n1-0-0"]
    CAP213["CAP213_PcbBoardGeometry\n1-0-0"]
    CAP214["CAP214_PcbUsdCore\n1-0-0"]
    CAP215["CAP215_PcbAoiAppearance\n1-0-0"]
    CAP216["CAP216_PcbDeliveryPackage\n1-0-0"]
    CAP217["CAP217_PcbAssembly\n1-0-0"]
    CAP212 --> CAP211
    CAP215 --> CAP212
    CAP215 --> CAP214
    CAP217 --> CAP211
    CAP217 --> CAP212
    CAP217 --> CAP213

    classDef current fill:#90EE90,stroke:#333
    classDef other fill:#fff,stroke:#333
    class CAP216 current
    class CAP211,CAP212,CAP213,CAP214,CAP215,CAP217 other
```

## Use Cases

- Hand-off of a board package between tools and sites without broken references.
- Tracing a delivered asset back to the tool and source data that produced it.

## Requirements

Both versions stay published. The description above is of `1-0-0`. Versions `0-1-0` and `1-0-0` carry the same requirements.

### Version 1-0-0
<details>
<summary><strong>Details</strong></summary>

#### Requirement List

* Capability: [PCB USD Organization](../rules_and_reqs/pcb_aoi/usd_organization/capability-usd_organization.md)
    * [Packaging Relative](../rules_and_reqs/pcb_aoi/usd_organization/requirements/packaging-relative.md) — `UO.012`
    * [Package Manifest](../rules_and_reqs/pcb_aoi/usd_organization/requirements/package-manifest.md) — `UO.013`
    * [Provenance](../rules_and_reqs/pcb_aoi/usd_organization/requirements/provenance.md) — `UO.015`
    * [File Naming](../rules_and_reqs/pcb_aoi/usd_organization/requirements/file-naming.md) — `UO.016`

#### Used in Profiles

* [PCB-Assembly](../profiles/pcb_assembly.md) — version 1.0.0
* [PCB-Board](../profiles/pcb_board.md) — version 1.0.0
* [PCB-Component](../profiles/pcb_component.md) — version 1.0.0

</details>

### Version 0-1-0
<details>
<summary><strong>Details</strong></summary>

#### Requirement List

* Capability: [PCB USD Organization](../rules_and_reqs/pcb_aoi/usd_organization/capability-usd_organization.md)
    * [Packaging Relative](../rules_and_reqs/pcb_aoi/usd_organization/requirements/packaging-relative.md) — `UO.012`
    * [Package Manifest](../rules_and_reqs/pcb_aoi/usd_organization/requirements/package-manifest.md) — `UO.013`
    * [Provenance](../rules_and_reqs/pcb_aoi/usd_organization/requirements/provenance.md) — `UO.015`
    * [File Naming](../rules_and_reqs/pcb_aoi/usd_organization/requirements/file-naming.md) — `UO.016`

#### Used in Profiles

* [PCB-Assembly](../profiles/pcb_assembly.md) — version 0.1.0
* [PCB-Board](../profiles/pcb_board.md) — version 0.1.0

</details>

## Pipelines

Source file type:

- `.usd`, `.usda`, `.usdc` board asset — normally several files (board, component prototypes,
  optionally a panel) linked by relative references / payloads, with no external dependencies.

Validation or runtime pipeline:

- **Static contract validation only.** The rules run over the composed stage, including every
  referenced prototype, and check composition errors, absolute asset paths, presence of the manifest, provenance and
provenance content, and file-name characters across every layer the stage uses. Advisory conditions are reported as warnings and
  `pcba:prov:` deferrals as declared gaps.
- This gate does not render the board or evaluate AOI output. A pass means the implemented static
  checks found no reported failures; each requirement page states what its checker proves and what
  remains manual inspection.

## Samples

Under `sample_content/pcb/`, one folder per profile:

- `component/QFN8.usda` and `component/HDR2.usda` — a surface-mount and a through-hole package file,
  each validated on its own under [PCB-Component](../profiles/pcb_component.md).
- `board/board_bare.usda` — a board with no components placed, validated under
  [PCB-Board](../profiles/pcb_board.md).
- `assembly/board_min.usda` (with `assembly/protos/`) — the same board populated with those two
  packages, a fiducial, a mechanical part and a no-stuff pad, validated under
  [PCB-Assembly](../profiles/pcb_assembly.md).
- `placement_authored/board_min.usda` — the same assembly with every component attribute authored
  on the placement. It is a conformant assembly; its package files do not validate on their own.
  `placement_authored/board_bad_role.usda` is a negative sample with one mesh role outside the
  vocabulary (`UO.009`).

Illustrative mesh geometry (points / faces) is omitted, so these are not render or runtime
acceptance tests.

## Benchmarks

- None. Conformance is the static validation described above.

## Adapters

None.

## Automated repair

Partly safe, and the one PCB capability where a conform skill is worthwhile: rewriting an absolute
asset path to a relative one when the target exists, renaming a file with spaces and updating the
references to it, and authoring a manifest from the delivered file inventory are mechanical and
reversible. Provenance values must not be invented. A conform skill for this capability is a planned
follow-up.

---

## Comments

**Known-missing convention:** a MUST field whose upstream data is not available yet MAY be omitted
if the prim carries `pcba:prov:<attr> = "not_yet_available"` (or `"source_data_required"` where
sourcing was attempted and failed). The rules report supported deferrals as declared gaps, not
failures. `simready-validate` filters declared gaps and advisories from its profile
results; use the contract's reference validator when all reporting buckets are needed, as described
in the [profile authoring guide](../profiles/pcb_assembly.md).
