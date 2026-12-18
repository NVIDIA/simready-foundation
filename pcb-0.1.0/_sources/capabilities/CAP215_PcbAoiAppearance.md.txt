# Capability: `CAP215_PcbAoiAppearance`

| **Property** | **Value** |
|--------------|-----------|
| Contract | `CAP215_PcbAoiAppearance` |
| Runtime | `OpenUSD` |
| Proprietary Techs | `None` |
| Versions | `0-1-0`, `1-0-0` |
| Domain | PCB AOI (USD input contract) |

## Description

**PCB AOI Appearance.** What a rendered board must look like for optical inspection: each component's
polarity type and markings where present, its nominal appearance (body colour, finish, material
class), a per-surface material class on every package mesh, a material binding on every package
mesh, and agreement between a mesh's role and the class of the material bound to it (copper geometry
is bound to a copper-class material, silkscreen to silkscreen, and so on).

The appearance rules read components and their package meshes (so they depend on
[`CAP212_PcbComponentGeometry`](CAP212_PcbComponentGeometry.md)) and mesh roles (so they depend on
[`CAP214_PcbUsdCore`](CAP214_PcbUsdCore.md)).

Requirement levels follow the PCBA to USD Input Contract 1.1.0. The grouping of requirements into
capabilities is defined by this tier. The entity this capability describes is **what the camera sees**.
Fields whose upstream data is not yet available are declared with
`pcba:prov:<attr> = "not_yet_available"` and reported as declared gaps rather than failures.

## Dependency Graph

The PCB capabilities are composed by the [PCB-Assembly](../profiles/pcb_assembly.md) profile; the
board-level ones also form [PCB-Board](../profiles/pcb_board.md), and the package-level ones form
[PCB-Component](../profiles/pcb_component.md). Dependencies are editorial: the contract JSON declares none.

This capability depends on [`CAP212_PcbComponentGeometry`](CAP212_PcbComponentGeometry.md) (PCB Component Geometry), [`CAP214_PcbUsdCore`](CAP214_PcbUsdCore.md) (PCB USD Core).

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
    class CAP215 current
    class CAP211,CAP212,CAP213,CAP214,CAP216,CAP217 other
```

## Use Cases

- AOI synthetic-data generation: rendering boards with production-accurate colour, finish and material so generated images match camera captures.
- Detecting mis-tagged geometry (silkscreen tagged as copper) before it reaches a renderer.

## Requirements

Both versions stay published. The description above is of `1-0-0`. Versions `0-1-0` and `1-0-0` carry the same requirements.

### Version 1-0-0
<details>
<summary><strong>Details</strong></summary>

#### Requirement List

* Capability: [PCB Component Geometry](../rules_and_reqs/pcb_aoi/component_geometry/capability-component_geometry.md)
    * [Polarity](../rules_and_reqs/pcb_aoi/component_geometry/requirements/polarity.md) — `CG.009`
    * [Markings](../rules_and_reqs/pcb_aoi/component_geometry/requirements/markings.md) — `CG.010`
    * [Nominal Appearance](../rules_and_reqs/pcb_aoi/component_geometry/requirements/nominal-appearance.md) — `CG.011`
    * [Per-Surface Material](../rules_and_reqs/pcb_aoi/component_geometry/requirements/per-surface-material.md) — `CG.012`
* Capability: [PCB USD Organization](../rules_and_reqs/pcb_aoi/usd_organization/capability-usd_organization.md)
    * [Material Binding](../rules_and_reqs/pcb_aoi/usd_organization/requirements/material-binding.md) — `UO.011`
    * [Role/Material Consistency](../rules_and_reqs/pcb_aoi/usd_organization/requirements/role-material.md) — `UO.017`

#### Used in Profiles

* [PCB-Assembly](../profiles/pcb_assembly.md) — version 1.0.0
* [PCB-Board](../profiles/pcb_board.md) — version 1.0.0
* [PCB-Component](../profiles/pcb_component.md) — version 1.0.0

</details>

### Version 0-1-0
<details>
<summary><strong>Details</strong></summary>

#### Requirement List

* Capability: [PCB Component Geometry](../rules_and_reqs/pcb_aoi/component_geometry/capability-component_geometry.md)
    * [Polarity](../rules_and_reqs/pcb_aoi/component_geometry/requirements/polarity.md) — `CG.009`
    * [Markings](../rules_and_reqs/pcb_aoi/component_geometry/requirements/markings.md) — `CG.010`
    * [Nominal Appearance](../rules_and_reqs/pcb_aoi/component_geometry/requirements/nominal-appearance.md) — `CG.011`
    * [Per-Surface Material](../rules_and_reqs/pcb_aoi/component_geometry/requirements/per-surface-material.md) — `CG.012`
* Capability: [PCB USD Organization](../rules_and_reqs/pcb_aoi/usd_organization/capability-usd_organization.md)
    * [Material Binding](../rules_and_reqs/pcb_aoi/usd_organization/requirements/material-binding.md) — `UO.011`
    * [Role/Material Consistency](../rules_and_reqs/pcb_aoi/usd_organization/requirements/role-material.md) — `UO.017`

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
  referenced prototype, and check attribute presence and vocabulary for the appearance fields, material-class vocabulary on
package meshes, presence of a direct material binding on package meshes, and role/material-class
agreement using direct, all-purpose bindings resolved in each placed context. Collection-based and
purpose-specific bindings are not resolved; the role/material check skips, never fails, meshes it
cannot resolve. Advisory conditions are reported as warnings and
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

Not automated. Nominal colour, finish and material class are BOM truth; binding a material to
an unbound mesh or changing a mis-classed material is an authoring decision about how the part should
render, which a validator must not take on the exporter's behalf. A material class *derivable* from a
board role is already accepted without being authored.

---

## Comments

**Known-missing convention:** a MUST field whose upstream data is not available yet MAY be omitted
if the prim carries `pcba:prov:<attr> = "not_yet_available"` (or `"source_data_required"` where
sourcing was attempted and failed). The rules report supported deferrals as declared gaps, not
failures. `simready-validate` filters declared gaps and advisories from its profile
results; use the contract's reference validator when all reporting buckets are needed, as described
in the [profile authoring guide](../profiles/pcb_assembly.md).
