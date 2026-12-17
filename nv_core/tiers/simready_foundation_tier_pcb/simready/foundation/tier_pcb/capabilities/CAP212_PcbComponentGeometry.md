# Capability: `CAP212_PcbComponentGeometry`

| **Property** | **Value** |
|--------------|-----------|
| Contract | `CAP212_PcbComponentGeometry` |
| Runtime | `OpenUSD` |
| Proprietary Techs | `None` |
| Versions | `0-1-0`, `1-0-0` |
| Domain | PCB AOI (USD input contract) |

## Description

**PCB Component Geometry.** How a component package is built: the anchor convention and body centroid that
relate the package mesh to a placement; body height; pin count and pitch; per-pin geometry (number,
solderability, cross-section, terminal type); and pin-1 position for keyed parts.

Package meshes are found by `pcba:mesh:role` (`pkg_body`, `pkg_lead`, …); pins carry `pcba:pin:*`. The
rules descend into referenced prototypes, so a defect inside a shared package is reported on every
board that places it, and on the package file itself when it is validated alone. Where a component
sits (side, position, rotation) belongs to [`CAP217_PcbAssembly`](CAP217_PcbAssembly.md).

Components are discovered through their identity attributes, so this capability depends on
[`CAP211_PcbComponentIdentity`](CAP211_PcbComponentIdentity.md): without identity there is nothing for these rules to check.

Requirement levels follow the PCBA to USD Input Contract 1.1.0. The grouping of requirements into
capabilities is defined by this tier. The entity this capability describes is the **component package**.
Fields whose upstream data is not yet available are declared with
`pcba:prov:<attr> = "not_yet_available"` and reported as declared gaps rather than failures.

## Dependency Graph

The PCB capabilities are composed by the [PCB-Assembly](../profiles/pcb_assembly.md) profile; the
board-level ones also form [PCB-Board](../profiles/pcb_board.md), and the package-level ones form
[PCB-Component](../profiles/pcb_component.md). Dependencies are editorial: the contract JSON declares none.

This capability depends on [`CAP211_PcbComponentIdentity`](CAP211_PcbComponentIdentity.md) (PCB Component Identity). It is depended on by [`CAP215_PcbAoiAppearance`](CAP215_PcbAoiAppearance.md) (PCB AOI Appearance), [`CAP217_PcbAssembly`](CAP217_PcbAssembly.md) (PCB Assembly).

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
    class CAP212 current
    class CAP211,CAP213,CAP214,CAP215,CAP216,CAP217 other
```

## Use Cases

- AOI synthetic-data generation: locating every pin so solder and component defects can be simulated at the right joint.
- Placement verification against the design's nominal positions.
- Validation of board exports against the input contract before ingestion.

## Requirements

Both versions stay published. The description above is of `1-0-0`. Version `0-1-0` also carries placement (`CG.001`), which `1-0-0` moves to [`CAP217_PcbAssembly`](CAP217_PcbAssembly.md).

### Version 1-0-0
<details>
<summary><strong>Details</strong></summary>

#### Requirement List

* Capability: [PCB Component Geometry](../rules_and_reqs/pcb_aoi/component_geometry/capability-component_geometry.md)
    * [Anchor & Geometry Reference](../rules_and_reqs/pcb_aoi/component_geometry/requirements/anchor.md) — `CG.002`
    * [Body Height](../rules_and_reqs/pcb_aoi/component_geometry/requirements/body-height.md) — `CG.003`
    * [Pin Count](../rules_and_reqs/pcb_aoi/component_geometry/requirements/pin-count.md) — `CG.005`
    * [Pin Pitch](../rules_and_reqs/pcb_aoi/component_geometry/requirements/pin-pitch.md) — `CG.006`
    * [Pin Geometry](../rules_and_reqs/pcb_aoi/component_geometry/requirements/pin-geometry.md) — `CG.007`
    * [Pin-1 Position](../rules_and_reqs/pcb_aoi/component_geometry/requirements/pin1-position.md) — `CG.008`

#### Used in Profiles

* [PCB-Assembly](../profiles/pcb_assembly.md) — version 1.0.0
* [PCB-Component](../profiles/pcb_component.md) — version 1.0.0

</details>

### Version 0-1-0
<details>
<summary><strong>Details</strong></summary>

#### Requirement List

* Capability: [PCB Component Geometry](../rules_and_reqs/pcb_aoi/component_geometry/capability-component_geometry.md)
    * [Placement](../rules_and_reqs/pcb_aoi/component_geometry/requirements/placement.md) — `CG.001`
    * [Anchor & Geometry Reference](../rules_and_reqs/pcb_aoi/component_geometry/requirements/anchor.md) — `CG.002`
    * [Body Height](../rules_and_reqs/pcb_aoi/component_geometry/requirements/body-height.md) — `CG.003`
    * [Pin Count](../rules_and_reqs/pcb_aoi/component_geometry/requirements/pin-count.md) — `CG.005`
    * [Pin Pitch](../rules_and_reqs/pcb_aoi/component_geometry/requirements/pin-pitch.md) — `CG.006`
    * [Pin Geometry](../rules_and_reqs/pcb_aoi/component_geometry/requirements/pin-geometry.md) — `CG.007`
    * [Pin-1 Position](../rules_and_reqs/pcb_aoi/component_geometry/requirements/pin1-position.md) — `CG.008`

#### Used in Profiles

* [PCB-Assembly](../profiles/pcb_assembly.md) — version 0.1.0

</details>

## Pipelines

Source file type:

- `.usd`, `.usda`, `.usdc` board asset — normally several files (board, component prototypes,
  optionally a panel) linked by relative references / payloads, with no external dependencies.

Validation or runtime pipeline:

- **Static contract validation only.** The rules run over the composed stage, including every
  referenced prototype, and check attribute presence, vocabulary membership, pin-number uniqueness within a component, and
agreement between the declared pin count and the pin prims present, including inside referenced
prototypes. Advisory conditions are reported as warnings and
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

None is safe. Positions, rotations, pin numbers and pin geometry are source truth from the
CAD footprint and the package model; a repair cannot know where a pin is or which number it carries.

---

## Comments

**Known-missing convention:** a MUST field whose upstream data is not available yet MAY be omitted
if the prim carries `pcba:prov:<attr> = "not_yet_available"` (or `"source_data_required"` where
sourcing was attempted and failed). The rules report supported deferrals as declared gaps, not
failures. `simready-validate` filters declared gaps and advisories from its profile
results; use the contract's reference validator when all reporting buckets are needed, as described
in the [profile authoring guide](../profiles/pcb_assembly.md).
