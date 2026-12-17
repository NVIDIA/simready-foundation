# Capability: `CAP217_PcbAssembly`

| **Property** | **Value** |
|--------------|-----------|
| Contract | `CAP217_PcbAssembly` |
| Runtime | `OpenUSD` |
| Proprietary Techs | `None` |
| Versions | `1-0-0` |
| Domain | PCB AOI (USD input contract) |

## Description

**PCB Assembly.** What only exists when a board and its components are together: every placed
component is uniquely identified within the board (refdes uniqueness) and placed (side, position,
rotation); the board's component registry indexes them; every occupied through-hole joint has its
barrel; every site's `refdes` + `componentPinNumber` pair resolves to a pin of the named component;
and a surface-mount pad sits at the pin it names.

The board ([`CAP213_PcbBoardGeometry`](CAP213_PcbBoardGeometry.md)) and the component package
([`CAP211_PcbComponentIdentity`](CAP211_PcbComponentIdentity.md),
[`CAP212_PcbComponentGeometry`](CAP212_PcbComponentGeometry.md)) are each validatable on their own;
this capability adds how they connect.

Requirement levels follow the PCBA to USD Input Contract 1.1.0. The grouping of requirements into
capabilities is defined by this tier, as are `BG.016` and `BG.017`. The entity this capability describes is the **assembly**.
Fields whose upstream data is not yet available are declared with
`pcba:prov:<attr> = "not_yet_available"` and reported as declared gaps rather than failures.

## Dependency Graph

The PCB capabilities are composed by the [PCB-Assembly](../profiles/pcb_assembly.md) profile; the
board-level ones also form [PCB-Board](../profiles/pcb_board.md), and the package-level ones form
[PCB-Component](../profiles/pcb_component.md). Dependencies are editorial: the contract JSON declares none.

This capability depends on [`CAP211_PcbComponentIdentity`](CAP211_PcbComponentIdentity.md) (PCB Component Identity), [`CAP212_PcbComponentGeometry`](CAP212_PcbComponentGeometry.md) (PCB Component Geometry), [`CAP213_PcbBoardGeometry`](CAP213_PcbBoardGeometry.md) (PCB Board Geometry).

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
    class CAP217 current
    class CAP211,CAP212,CAP213,CAP214,CAP215,CAP216 other
```

## Use Cases

- AOI synthetic-data generation: every joint on the populated board is locatable and attributable to a part.
- Gate for a board assembled from separately validated board and component deliverables.

## Requirements

### Version 1-0-0
<details>
<summary><strong>Details</strong></summary>

#### Requirement List

* Capability: [PCB Component Identity](../rules_and_reqs/pcb_aoi/component_identity/capability-component_identity.md)
    * [Refdes Identity](../rules_and_reqs/pcb_aoi/component_identity/requirements/refdes-identity.md) — `CI.001`
* Capability: [PCB Component Geometry](../rules_and_reqs/pcb_aoi/component_geometry/capability-component_geometry.md)
    * [Placement](../rules_and_reqs/pcb_aoi/component_geometry/requirements/placement.md) — `CG.001`
* Capability: [PCB USD Organization](../rules_and_reqs/pcb_aoi/usd_organization/capability-usd_organization.md)
    * [Registries](../rules_and_reqs/pcb_aoi/usd_organization/requirements/registries.md) — `UO.008`
* Capability: [PCB Board Geometry](../rules_and_reqs/pcb_aoi/board_geometry/capability-board_geometry.md)
    * [Plated Barrel at Occupied Through-Hole Joints](../rules_and_reqs/pcb_aoi/board_geometry/requirements/hole-plating.md) — `BG.003`
    * [Joint Association](../rules_and_reqs/pcb_aoi/board_geometry/requirements/joint-association.md) — `BG.016`
    * [Pad Geometry Agreement](../rules_and_reqs/pcb_aoi/board_geometry/requirements/pad-geometry-agreement.md) — `BG.017`

#### Used in Profiles

* [PCB-Assembly](../profiles/pcb_assembly.md) — version 1.0.0

</details>

## Pipelines

Source file type:

- `.usd`, `.usda`, `.usdc` board asset — normally several files (board, component prototypes,
  optionally a panel) linked by relative references / payloads, with no external dependencies.

Validation or runtime pipeline:

- **Static contract validation only.** The rules run over the composed stage and check refdes
  uniqueness within a board, placement attributes, registry agreement, barrels at through-hole joints,
  and the resolution and geometric agreement of every board-side association against the placed
  components. Advisory conditions are reported as warnings and `pcba:prov:` deferrals as declared gaps.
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

None is safe. Which terminal lands on which pad, and where a part sits, are source truth; a repair that
guesses them puts simulated solder on the wrong joint, which is the failure the contract exists to
prevent.

---

## Comments

**Known-missing convention:** a MUST field whose upstream data is not available yet MAY be omitted
if the prim carries `pcba:prov:<attr> = "not_yet_available"` (or `"source_data_required"` where
sourcing was attempted and failed). The rules report supported deferrals as declared gaps, not
failures. `simready-validate` filters declared gaps and advisories from its profile
results; use the contract's reference validator when all reporting buckets are needed, as described
in the [profile authoring guide](../profiles/pcb_assembly.md).
