# PCB-Board Profile USD Authoring Guide

This document describes how to author a USD asset that conforms to the `PCB-Board` profile:
the **board-level subset** of the PCB contract — the fabricated board's geometry, the USD core
conventions, appearance, and delivery packaging — without the capabilities that describe placed
components.

`PCB-Board` is what a **bare (unpopulated) board** is validated against. It is a subset of
[`PCB-Assembly`](pcb_assembly.md), so a populated board that passes `PCB-Assembly` also passes
`PCB-Board`; the profile does not forbid components, it simply does not check them. Use it for
a board asset that exists without, or ahead of, its component data, whatever produced it.

## Profile definition

The PCB capabilities are cut by entity, so that a component package, a board and an assembly can
each be validated on their own:

- [`PCB-Component`](pcb_component.md) validates one component package file, before it is placed.
- [`PCB-Board`](pcb_board.md) validates one board, with or without components.
- [`PCB-Assembly`](pcb_assembly.md) validates the populated board: the board, its components, and
  how they connect.

The validator rules implement the PCB to USD input contract, version 1.1.0. How the rules are
grouped into capabilities and profiles is defined by this tier, as are four requirements the input
contract does not have under these codes: `CI.008` (a package describes itself) and `BG.015`,
`BG.016`, `BG.017`, which carry the input contract's `BG.012` by entity.

The PCB contracts are **capabilities** (`CAP…`), not features: under Foundations 2 a feature is a
contract with a runtime test, and the PCB rules are static checks of authored data. Each contract ID
carries its version as the last dotted segment (`0-1-0`, `1-0-0`).

Two versions are published side by side. `1.0.0` is the cut by entity described here. `0.1.0` is
the original cut, kept unchanged: six capabilities, with site occupancy and association under the
single code [`BG.012`](../rules_and_reqs/pcb_aoi/board_geometry/requirements/hole-occupancy.md). At `0.1.0` the board capability also carries `BG.003` and the association checks, which apply only where components are present. The
tables below describe `1.0.0`; each capability page lists its `0-1-0` requirements.

```toml
[PCB-Board]
"0.1.0" = {features = [
], capabilities = [
    {selector = "CAP213_PcbBoardGeometry.0-1-0"},
    {selector = "CAP214_PcbUsdCore.0-1-0"},
    {selector = "CAP215_PcbAoiAppearance.0-1-0"},
    {selector = "CAP216_PcbDeliveryPackage.0-1-0"},
]}
"1.0.0" = {features = [
], capabilities = [
    {selector = "CAP213_PcbBoardGeometry.1-0-0"},
    {selector = "CAP214_PcbUsdCore.1-0-0"},
    {selector = "CAP215_PcbAoiAppearance.1-0-0"},
    {selector = "CAP216_PcbDeliveryPackage.1-0-0"},
]}
```

At `1.0.0`, four capabilities:

| Capability | Codes | What it governs |
|---|---|---|
| [CAP213_PcbBoardGeometry — PCB Board Geometry](../capabilities/CAP213_PcbBoardGeometry.md) `1-0-0` | `BG.001`, `BG.002`, `BG.005`, `BG.007`, `BG.008`, `BG.010`, `BG.015`, `UO.001`, `UO.003`, `UO.014` | the board on its own: thickness, copper and mask geometry, pads, paste, hole geometry, site occupancy, board root, stage layout, origin convention |
| [CAP214_PcbUsdCore — PCB USD Core](../capabilities/CAP214_PcbUsdCore.md) `1-0-0` | `UO.006`, `UO.009`, `UO.010` | conventions that apply to any PCB file: stage conventions (Z-up, millimetres), mesh roles, the `pcba:` namespace |
| [CAP215_PcbAoiAppearance — PCB AOI Appearance](../capabilities/CAP215_PcbAoiAppearance.md) `1-0-0` | `CG.009`, `CG.010`, `CG.011`, `CG.012`, `UO.011`, `UO.017` | polarity, markings, nominal appearance, per-surface material class, material binding, role/material consistency |
| [CAP216_PcbDeliveryPackage — PCB Delivery Package](../capabilities/CAP216_PcbDeliveryPackage.md) `1-0-0` | `UO.012`, `UO.013`, `UO.015`, `UO.016` | relative self-contained references, package manifest, provenance, file naming |

The rules that need placed components (barrels at occupied through-hole joints, association
resolution, pad-at-pin geometry) are in `CAP217_PcbAssembly`, which this profile does not select.
`BG.015` is the part of site occupancy a board can state on its own.

## What a conformant asset looks like

- **One self-contained USD asset** with **relative** references only and no external dependencies,
  a package manifest, provenance, and clean ASCII file names.
- **Discovery is by attribute and role, never by prim name or hierarchy position.** The board root
  is found by its `pcba:board:*` attributes; every geometry `Mesh` carries a `pcba:mesh:role` token
  from the fixed vocabulary (`board_substrate`, `board_copper`, `board_mask`, `board_pad`,
  `board_paste`, `board_barrel`, `board_hole`, …).
- **Stage conventions:** `upAxis = Z`, `metersPerUnit = 0.001` (millimetres), board in the XY plane
  with Z as its normal, no compensating root transform.
- **Sites state their occupancy.** Every `board_pad` and `board_barrel` carries
  `pcba:board:occupied`. An occupied site names the component terminal that will land on it
  (`pcba:board:refdes` + `pcba:board:componentPinNumber`); an unoccupied pad states whether it is
  a no-stuff site (`pcba:board:intentionallyUnpopulated`). Occupancy not yet known is declared with
  `pcba:prov:occupied`.
- **Materials agree with roles.** A mesh bound to a material is bound to one whose class matches its
  role (copper geometry to a copper-class material, and so on).
- **No components required.** Checks that resolve an association against a component's pins, or
  require a barrel for a placed through-hole part, are not part of this profile. They apply once
  the board is populated and validated as `PCB-Assembly`.

## Known-missing fields

A MUST field whose upstream data is not available yet MAY be omitted, provided the prim carries
`pcba:prov:<attr> = "not_yet_available"` (or `"source_data_required"` where sourcing was attempted
and failed). The PCB rules emit these as INFO **declared gaps**, separately from WARNING advisories
and failures.

**Reporting limitation:** `simready-validate` filters INFO and WARNING issues out of its
returned profile results. Its PASS cannot establish that no declared gaps or advisories remain. To
retain all three buckets, use the contract's reference validator.

## Validate

```bash
simready-validate --profile PCB-Board --version 1.0.0 board.usda -v
```

The reference sample is `sample_content/pcb/board/board_bare.usda`, a board with no components
placed.

Select the profile explicitly as above; `pcba:*` attributes alone do not select it.

## Relationship to SimReady core

The profile shares core's `upAxis = Z` convention (`UN.006`) but its millimetre stage
(`metersPerUnit = 0.001`) differs from core's `UN.007` (`metersPerUnit = 1.0`), so it does not
include core's Minimal Placeable Visual feature (`FET001_MinimalPlaceableVisual`).
