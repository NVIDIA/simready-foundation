# Capability: `CAP214_PcbUsdCore`

| **Property** | **Value** |
|--------------|-----------|
| Contract | `CAP214_PcbUsdCore` |
| Runtime | `OpenUSD` |
| Proprietary Techs | `None` |
| Versions | `0-1-0`, `1-0-0` |
| Domain | PCB AOI (USD input contract) |

## Description

**PCB USD Core.** The conventions every PCB USD file follows so a consumer can find everything by attribute and
role: the stage conventions (`upAxis = Z`, `metersPerUnit = 0.001`, no compensating root transform); a
mesh-role token from the contract vocabulary on every `Mesh`; and the `pcba:` namespace convention.

These apply equally to a board, a populated assembly and a component package file, which is why every
PCB profile selects this capability: roles are how geometry is found, and the stage conventions are
what make positions mean millimetres. The board root, substrate and origin convention describe the
board, and belong to [`CAP213_PcbBoardGeometry`](CAP213_PcbBoardGeometry.md).

Requirement levels follow the PCBA to USD Input Contract 1.1.0. The grouping of requirements into
capabilities is defined by this tier. The entity this capability describes is **any PCB file**.
Fields whose upstream data is not yet available are declared with
`pcba:prov:<attr> = "not_yet_available"` and reported as declared gaps rather than failures.

## Dependency Graph

The PCB capabilities are composed by the [PCB-Assembly](../profiles/pcb_assembly.md) profile; the
board-level ones also form [PCB-Board](../profiles/pcb_board.md), and the package-level ones form
[PCB-Component](../profiles/pcb_component.md). Dependencies are editorial: the contract JSON declares none.

This capability has no dependencies. It is depended on by [`CAP215_PcbAoiAppearance`](CAP215_PcbAoiAppearance.md) (PCB AOI Appearance).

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
    class CAP214 current
    class CAP211,CAP212,CAP213,CAP215,CAP216,CAP217 other
```

## Use Cases

- Ingestion of board exports by any consumer that must locate geometry and metadata without knowledge of the exporter's prim naming.
- Validation of board exports against the input contract before ingestion.

## Requirements

Both versions stay published. The description above is of `1-0-0`. Version `0-1-0` also carries the board root, stage layout and origin convention (`UO.001`, `UO.003`, `UO.014`), which `1-0-0` moves to [`CAP213_PcbBoardGeometry`](CAP213_PcbBoardGeometry.md).

### Version 1-0-0
<details>
<summary><strong>Details</strong></summary>

#### Requirement List

* Capability: [PCB USD Organization](../rules_and_reqs/pcb_aoi/usd_organization/capability-usd_organization.md)
    * [Stage Conventions](../rules_and_reqs/pcb_aoi/usd_organization/requirements/stage-conventions.md) — `UO.006`
    * [Mesh Role](../rules_and_reqs/pcb_aoi/usd_organization/requirements/mesh-role.md) — `UO.009`
    * [Namespace](../rules_and_reqs/pcb_aoi/usd_organization/requirements/namespace.md) — `UO.010`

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
    * [Board Root](../rules_and_reqs/pcb_aoi/usd_organization/requirements/board-root.md) — `UO.001`
    * [Stage Layout](../rules_and_reqs/pcb_aoi/usd_organization/requirements/stage-layout.md) — `UO.003`
    * [Stage Conventions](../rules_and_reqs/pcb_aoi/usd_organization/requirements/stage-conventions.md) — `UO.006`
    * [Mesh Role](../rules_and_reqs/pcb_aoi/usd_organization/requirements/mesh-role.md) — `UO.009`
    * [Namespace](../rules_and_reqs/pcb_aoi/usd_organization/requirements/namespace.md) — `UO.010`
    * [Origin Convention](../rules_and_reqs/pcb_aoi/usd_organization/requirements/origin-convention.md) — `UO.014`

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
  referenced prototype, and check stage metadata, mesh-role presence and vocabulary, and attribute namespaces. Advisory conditions are reported as warnings and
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

None is safe. Rescaling or re-orienting a stage to satisfy the unit and axis conventions would
silently change every coordinate the asset carries, and a mesh's role cannot be inferred from its
geometry. Reporting only.

---

## Comments

**Known-missing convention:** a MUST field whose upstream data is not available yet MAY be omitted
if the prim carries `pcba:prov:<attr> = "not_yet_available"` (or `"source_data_required"` where
sourcing was attempted and failed). The rules report supported deferrals as declared gaps, not
failures. `simready-validate` filters declared gaps and advisories from its profile
results; use the contract's reference validator when all reporting buckets are needed, as described
in the [profile authoring guide](../profiles/pcb_assembly.md).
