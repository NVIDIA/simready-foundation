# Capability: `CAP211_PcbComponentIdentity`

| **Property** | **Value** |
|--------------|-----------|
| Contract | `CAP211_PcbComponentIdentity` |
| Runtime | `OpenUSD` |
| Proprietary Techs | `None` |
| Versions | `0-1-0`, `1-0-0` |
| Domain | PCB AOI (USD input contract) |

## Description

**PCB Component Identity.** A component package is describable on its own: it carries a component type and
process class from the contract vocabularies, a package type, a footprint id, and the two independent
part-identity groups (manufacturer part number and manufacturer; value and tolerance). The package
prototype root carries this intrinsic `pcba:component:*` set, so a library part can be validated once,
before it is placed on any board (`CI.008`).

Intrinsic attributes authored on the prototype root compose onto every placement that references it. A
placement authors what belongs to the placement (reference designator, side, position, rotation) and
may override an intrinsic attribute where the design differs. Inside an assembly, intrinsic attributes
authored only on the placement are accepted with an advisory; a standalone package file must carry
them itself. A component is discovered by attribute, never by prim name or hierarchy position.
Fiducials and mechanical parts carry a reduced identity set.

Reference-designator uniqueness and the board's component registry need the whole board, so they
belong to [`CAP217_PcbAssembly`](CAP217_PcbAssembly.md).

Requirement levels follow the PCBA to USD Input Contract 1.1.0. The grouping of requirements into
capabilities is defined by this tier, as is `CI.008`. The entity this capability describes is the **component package**.
Fields whose upstream data is not yet available are declared with
`pcba:prov:<attr> = "not_yet_available"` and reported as declared gaps rather than failures.

## Dependency Graph

The PCB capabilities are composed by the [PCB-Assembly](../profiles/pcb_assembly.md) profile; the
board-level ones also form [PCB-Board](../profiles/pcb_board.md), and the package-level ones form
[PCB-Component](../profiles/pcb_component.md). Dependencies are editorial: the contract JSON declares none.

This capability has no dependencies. It is depended on by [`CAP212_PcbComponentGeometry`](CAP212_PcbComponentGeometry.md) (PCB Component Geometry), [`CAP217_PcbAssembly`](CAP217_PcbAssembly.md) (PCB Assembly).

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
    class CAP211 current
    class CAP212,CAP213,CAP214,CAP215,CAP216,CAP217 other
```

## Use Cases

- AOI synthetic-data generation: naming every part on the board so defects can be injected and labelled per reference designator.
- Bill-of-materials reconciliation between the exported board and the design or process data.
- Indexing a board's parts without a full stage traversal.

## Requirements

Both versions stay published. The description above is of `1-0-0`. Version `0-1-0` also carries reference-designator identity (`CI.001`) and the component registry (`UO.008`), which `1-0-0` moves to [`CAP217_PcbAssembly`](CAP217_PcbAssembly.md); it does not carry `CI.008`.

### Version 1-0-0
<details>
<summary><strong>Details</strong></summary>

#### Requirement List

* Capability: [PCB Component Identity](../rules_and_reqs/pcb_aoi/component_identity/capability-component_identity.md)
    * [Component Type](../rules_and_reqs/pcb_aoi/component_identity/requirements/component-type.md) — `CI.002`
    * [Process Class](../rules_and_reqs/pcb_aoi/component_identity/requirements/process-class.md) — `CI.003`
    * [Package Type](../rules_and_reqs/pcb_aoi/component_identity/requirements/package-type.md) — `CI.004`
    * [Footprint Id](../rules_and_reqs/pcb_aoi/component_identity/requirements/footprint-id.md) — `CI.005`
    * [Part Identity](../rules_and_reqs/pcb_aoi/component_identity/requirements/part-identity.md) — `CI.006`
    * [Package Self-Description](../rules_and_reqs/pcb_aoi/component_identity/requirements/package-self-description.md) — `CI.008`

#### Used in Profiles

* [PCB-Assembly](../profiles/pcb_assembly.md) — version 1.0.0
* [PCB-Component](../profiles/pcb_component.md) — version 1.0.0

</details>

### Version 0-1-0
<details>
<summary><strong>Details</strong></summary>

#### Requirement List

* Capability: [PCB Component Identity](../rules_and_reqs/pcb_aoi/component_identity/capability-component_identity.md)
    * [Refdes Identity](../rules_and_reqs/pcb_aoi/component_identity/requirements/refdes-identity.md) — `CI.001`
    * [Component Type](../rules_and_reqs/pcb_aoi/component_identity/requirements/component-type.md) — `CI.002`
    * [Process Class](../rules_and_reqs/pcb_aoi/component_identity/requirements/process-class.md) — `CI.003`
    * [Package Type](../rules_and_reqs/pcb_aoi/component_identity/requirements/package-type.md) — `CI.004`
    * [Footprint Id](../rules_and_reqs/pcb_aoi/component_identity/requirements/footprint-id.md) — `CI.005`
    * [Part Identity](../rules_and_reqs/pcb_aoi/component_identity/requirements/part-identity.md) — `CI.006`
* Capability: [PCB USD Organization](../rules_and_reqs/pcb_aoi/usd_organization/capability-usd_organization.md)
    * [Registries](../rules_and_reqs/pcb_aoi/usd_organization/requirements/registries.md) — `UO.008`

#### Used in Profiles

* [PCB-Assembly](../profiles/pcb_assembly.md) — version 0.1.0

</details>

## Pipelines

Source file type:

- `.usd`, `.usda`, `.usdc` board asset — normally several files (board, component prototypes,
  optionally a panel) linked by relative references / payloads, with no external dependencies.

Validation or runtime pipeline:

- **Static contract validation only.** The rules run over the composed stage, including every
  referenced prototype, and check attribute presence, vocabulary membership, and that a standalone package root carries the intrinsic
component attributes. Advisory conditions are reported as warnings and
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

None is safe. Reference designators, part numbers, package and footprint identifiers are
CAD and BOM truth; a repair that invents or renames them changes what the board *is*. Automated
conformance is limited to reporting.

---

## Comments

**Known-missing convention:** a MUST field whose upstream data is not available yet MAY be omitted
if the prim carries `pcba:prov:<attr> = "not_yet_available"` (or `"source_data_required"` where
sourcing was attempted and failed). The rules report supported deferrals as declared gaps, not
failures. `simready-validate` filters declared gaps and advisories from its profile
results; use the contract's reference validator when all reporting buckets are needed, as described
in the [profile authoring guide](../profiles/pcb_assembly.md).
