# Capability: `CAP213_PcbBoardGeometry`

| **Property** | **Value** |
|--------------|-----------|
| Contract | `CAP213_PcbBoardGeometry` |
| Runtime | `OpenUSD` |
| Proprietary Techs | `None` |
| Versions | `0-1-0`, `1-0-0` |
| Domain | PCB AOI (USD input contract) |

## Description

**PCB Board Geometry.** The fabricated board itself: a single default prim and a board root discoverable by its
`pcba:board:*` metadata; a `board_substrate` mesh and the board's origin convention; its thickness;
copper and solder-mask geometry; individually addressable pads with pad numbers; solder-paste deposits
with their side and the contact they are for; hole geometry on barrels; and, for every pad and barrel,
its occupancy state and the association pair naming the component terminal that lands on it.

Board geometry is found by `pcba:mesh:role` (`board_substrate`, `board_copper`, `board_mask`,
`board_pad`, `board_paste`, `board_barrel`, `board_hole`, …). Associations are authored
**board-side** as the `pcba:board:refdes` + `pcba:board:componentPinNumber` pair, and a no-stuff site
says so with `pcba:board:intentionallyUnpopulated`. A bare board can satisfy all of this with no
components present, so this capability has no dependency on the component capabilities. Whether an
association resolves to a real pin, whether a pad sits at that pin, and whether every occupied
through-hole joint has its barrel need the placed components, and belong to [`CAP217_PcbAssembly`](CAP217_PcbAssembly.md).

Requirement levels follow the PCBA to USD Input Contract 1.1.0. The grouping of requirements into
capabilities is defined by this tier, as is `BG.015`. The entity this capability describes is the **board**.
Fields whose upstream data is not yet available are declared with
`pcba:prov:<attr> = "not_yet_available"` and reported as declared gaps rather than failures.

## Dependency Graph

The PCB capabilities are composed by the [PCB-Assembly](../profiles/pcb_assembly.md) profile; the
board-level ones also form [PCB-Board](../profiles/pcb_board.md), and the package-level ones form
[PCB-Component](../profiles/pcb_component.md). Dependencies are editorial: the contract JSON declares none.

This capability has no dependencies. It is depended on by [`CAP217_PcbAssembly`](CAP217_PcbAssembly.md) (PCB Assembly).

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
    class CAP213 current
    class CAP211,CAP212,CAP214,CAP215,CAP216,CAP217 other
```

## Use Cases

- AOI synthetic-data generation: deriving joint regions of interest from pads, barrels and paste, and distinguishing a no-stuff site from a missing component.
- Bare-board hand-off from a fabrication or CAD export ahead of component data.
- Validation of board exports against the input contract before ingestion.

## Requirements

Both versions stay published. The description above is of `1-0-0`. Version `0-1-0` carries plated barrels (`BG.003`) and the site rule under one code (`BG.012`); `1-0-0` keeps the board's part as `BG.015`, moves `BG.003` and the assembly parts (`BG.016`, `BG.017`) to [`CAP217_PcbAssembly`](CAP217_PcbAssembly.md), and takes the board root, stage layout and origin convention (`UO.001`, `UO.003`, `UO.014`) from `CAP214_PcbUsdCore`.

### Version 1-0-0
<details>
<summary><strong>Details</strong></summary>

#### Requirement List

* Capability: [PCB Board Geometry](../rules_and_reqs/pcb_aoi/board_geometry/capability-board_geometry.md)
    * [Board Thickness](../rules_and_reqs/pcb_aoi/board_geometry/requirements/board-thickness.md) — `BG.001`
    * [Copper and Solder-Mask Geometry](../rules_and_reqs/pcb_aoi/board_geometry/requirements/copper-mask-geometry.md) — `BG.002`
    * [Pad Number](../rules_and_reqs/pcb_aoi/board_geometry/requirements/pad-number.md) — `BG.005`
    * [Paste Association](../rules_and_reqs/pcb_aoi/board_geometry/requirements/paste-association.md) — `BG.007`
    * [Paste Side](../rules_and_reqs/pcb_aoi/board_geometry/requirements/paste-side.md) — `BG.008`
    * [Hole and Pad Geometry](../rules_and_reqs/pcb_aoi/board_geometry/requirements/hole-and-pad-geometry.md) — `BG.010`
    * [Site Occupancy](../rules_and_reqs/pcb_aoi/board_geometry/requirements/site-occupancy.md) — `BG.015`
* Capability: [PCB USD Organization](../rules_and_reqs/pcb_aoi/usd_organization/capability-usd_organization.md)
    * [Board Root](../rules_and_reqs/pcb_aoi/usd_organization/requirements/board-root.md) — `UO.001`
    * [Stage Layout](../rules_and_reqs/pcb_aoi/usd_organization/requirements/stage-layout.md) — `UO.003`
    * [Origin Convention](../rules_and_reqs/pcb_aoi/usd_organization/requirements/origin-convention.md) — `UO.014`

`BG.014` (paste-in-hole) is documented in the requirement set but intentionally has no executable rule and is not part of this contract.

#### Used in Profiles

* [PCB-Assembly](../profiles/pcb_assembly.md) — version 1.0.0
* [PCB-Board](../profiles/pcb_board.md) — version 1.0.0

</details>

### Version 0-1-0
<details>
<summary><strong>Details</strong></summary>

#### Requirement List

* Capability: [PCB Board Geometry](../rules_and_reqs/pcb_aoi/board_geometry/capability-board_geometry.md)
    * [Board Thickness](../rules_and_reqs/pcb_aoi/board_geometry/requirements/board-thickness.md) — `BG.001`
    * [Copper and Solder-Mask Geometry](../rules_and_reqs/pcb_aoi/board_geometry/requirements/copper-mask-geometry.md) — `BG.002`
    * [Plated Barrel at Occupied Through-Hole Joints](../rules_and_reqs/pcb_aoi/board_geometry/requirements/hole-plating.md) — `BG.003`
    * [Pad Number](../rules_and_reqs/pcb_aoi/board_geometry/requirements/pad-number.md) — `BG.005`
    * [Paste Association](../rules_and_reqs/pcb_aoi/board_geometry/requirements/paste-association.md) — `BG.007`
    * [Paste Side](../rules_and_reqs/pcb_aoi/board_geometry/requirements/paste-side.md) — `BG.008`
    * [Hole and Pad Geometry](../rules_and_reqs/pcb_aoi/board_geometry/requirements/hole-and-pad-geometry.md) — `BG.010`
    * [Hole Occupancy and Pin Association](../rules_and_reqs/pcb_aoi/board_geometry/requirements/hole-occupancy.md) — `BG.012`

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
  referenced prototype, and check default prim and board-root discovery, the origin convention, attribute presence and vocabulary
membership, and the occupancy state and association pair of every pad and barrel. Advisory conditions are reported as warnings and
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

None is safe. Pad numbers, occupancy and pin associations are source truth; a repair that
guesses which terminal lands on a pad would place simulated solder on the wrong joint, which is the
exact failure the contract exists to prevent.

---

## Comments

**Known-missing convention:** a MUST field whose upstream data is not available yet MAY be omitted
if the prim carries `pcba:prov:<attr> = "not_yet_available"` (or `"source_data_required"` where
sourcing was attempted and failed). The rules report supported deferrals as declared gaps, not
failures. `simready-validate` filters declared gaps and advisories from its profile
results; use the contract's reference validator when all reporting buckets are needed, as described
in the [profile authoring guide](../profiles/pcb_assembly.md).
