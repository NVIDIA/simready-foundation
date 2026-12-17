# PCB-Assembly Profile USD Authoring Guide

This document describes how to author a USD asset that conforms to the `PCB-Assembly` profile:
a **populated circuit board assembly (PCBA)** — a board with its components placed — represented
in USD so that every component, pin, pad and hole can be discovered by attribute and role.

The profile describes the **asset**, not a pipeline stage. It applies to any PCB assembly USD
whatever produced it: a CAD or process-preparation exporter, a board-building tool, or a script
that composes an assembly from a board and component packages. The motivating consumer is an AOI
(automated optical inspection) synthetic-data pipeline that renders the board and simulates solder
and component defects, but the rules read only the asset. It composes all seven of the tier's capabilities: who the parts
are, how their packages are built, what the board itself carries, how the USD file is organised,
what the camera sees, how the file set is packaged, and how board and components connect. The capabilities that do not concern placed components also form
[`PCB-Board`](pcb_board.md), the board-level subset; those that describe one
component package form [`PCB-Component`](pcb_component.md).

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
single code [`BG.012`](../rules_and_reqs/pcb_aoi/board_geometry/requirements/hole-occupancy.md) and the rules that need placed components inside the component and board capabilities. The
tables below describe `1.0.0`; each capability page lists its `0-1-0` requirements.

```toml
[PCB-Assembly]
"0.1.0" = {features = [
], capabilities = [
    {selector = "CAP211_PcbComponentIdentity.0-1-0"},
    {selector = "CAP212_PcbComponentGeometry.0-1-0"},
    {selector = "CAP213_PcbBoardGeometry.0-1-0"},
    {selector = "CAP214_PcbUsdCore.0-1-0"},
    {selector = "CAP215_PcbAoiAppearance.0-1-0"},
    {selector = "CAP216_PcbDeliveryPackage.0-1-0"},
]}
"1.0.0" = {features = [
], capabilities = [
    {selector = "CAP211_PcbComponentIdentity.1-0-0"},
    {selector = "CAP212_PcbComponentGeometry.1-0-0"},
    {selector = "CAP213_PcbBoardGeometry.1-0-0"},
    {selector = "CAP214_PcbUsdCore.1-0-0"},
    {selector = "CAP215_PcbAoiAppearance.1-0-0"},
    {selector = "CAP216_PcbDeliveryPackage.1-0-0"},
    {selector = "CAP217_PcbAssembly.1-0-0"},
]}
```

At `1.0.0`, seven capabilities and 41 requirements:

| Capability | Codes | What it governs |
|---|---|---|
| [CAP211_PcbComponentIdentity — PCB Component Identity](../capabilities/CAP211_PcbComponentIdentity.md) `1-0-0` | `CI.002`, `CI.003`, `CI.004`, `CI.005`, `CI.006`, `CI.008` | the component package's identity: type and process class, package type, footprint id, part identity, package self-description |
| [CAP212_PcbComponentGeometry — PCB Component Geometry](../capabilities/CAP212_PcbComponentGeometry.md) `1-0-0` | `CG.002`, `CG.003`, `CG.005`, `CG.006`, `CG.007`, `CG.008` | the component package's geometry: anchor, body height, pin count, pitch and geometry, pin-1 position |
| [CAP213_PcbBoardGeometry — PCB Board Geometry](../capabilities/CAP213_PcbBoardGeometry.md) `1-0-0` | `BG.001`, `BG.002`, `BG.005`, `BG.007`, `BG.008`, `BG.010`, `BG.015`, `UO.001`, `UO.003`, `UO.014` | the board on its own: thickness, copper and mask geometry, pads, paste, hole geometry, site occupancy, board root, stage layout, origin convention |
| [CAP214_PcbUsdCore — PCB USD Core](../capabilities/CAP214_PcbUsdCore.md) `1-0-0` | `UO.006`, `UO.009`, `UO.010` | conventions that apply to any PCB file: stage conventions (Z-up, millimetres), mesh roles, the `pcba:` namespace |
| [CAP215_PcbAoiAppearance — PCB AOI Appearance](../capabilities/CAP215_PcbAoiAppearance.md) `1-0-0` | `CG.009`, `CG.010`, `CG.011`, `CG.012`, `UO.011`, `UO.017` | polarity, markings, nominal appearance, per-surface material class, material binding, role/material consistency |
| [CAP216_PcbDeliveryPackage — PCB Delivery Package](../capabilities/CAP216_PcbDeliveryPackage.md) `1-0-0` | `UO.012`, `UO.013`, `UO.015`, `UO.016` | relative self-contained references, package manifest, provenance, file naming |
| [CAP217_PcbAssembly — PCB Assembly](../capabilities/CAP217_PcbAssembly.md) `1-0-0` | `CI.001`, `CG.001`, `UO.008`, `BG.003`, `BG.016`, `BG.017` | how board and components connect: refdes uniqueness, placement, component registry, barrels at occupied through-hole joints, pin-to-pad association, pad-at-pin geometry |

Documented dependencies (editorial; the contract JSONs declare none): `CAP212_PcbComponentGeometry`
depends on `CAP211_PcbComponentIdentity`; `CAP215_PcbAoiAppearance` depends on
`CAP212_PcbComponentGeometry` and `CAP214_PcbUsdCore`; `CAP217_PcbAssembly` depends on
`CAP211_PcbComponentIdentity`, `CAP212_PcbComponentGeometry` and `CAP213_PcbBoardGeometry`. The
others stand alone.

A component's intrinsic attributes belong on its package prototype (`CI.008`). A board that authors
them on the placements instead still passes this profile: `CI.008` reports an advisory there, and is
a failure only for a standalone package file under [`PCB-Component`](pcb_component.md).

## What a conformant asset looks like

- **One self-contained USD asset** — a single logical board, normally several files (board,
  component prototypes, optionally a panel) linked by **relative** references/payloads, with no
  external dependencies.
- **Discovery is by attribute and role, never by prim name or hierarchy position.** The board root
  is found by its `pcba:board:*` attributes (it may but need not be the default prim); every
  geometry `Mesh` carries a `pcba:mesh:role` token from a fixed vocabulary (`board_pad`,
  `board_barrel`, `pkg_body`, `pkg_lead`, …); components carry `pcba:component:*` identity and
  placement; pins carry `pcba:pin:*`.
- **Stage conventions:** `upAxis = Z`, `metersPerUnit = 0.001` (millimetres), board in the XY plane
  with Z as its normal, no compensating root transform.
- **Associations are authored board-side:** each occupied pad or barrel names the component
  terminal that lands on it (`pcba:board:refdes` + `pcba:board:componentPinNumber`), and the pad
  must sit at the pin it names. A through-hole joint is three prims — top ring, solder-side ring,
  barrel — all carrying the same association.
- **Prototype-and-reference composition:** repeated parts reference a shared prototype
  (`instanceable = true`). The prototype root carries the component's intrinsic attributes
  (`CI.008`); the placement carries its reference designator, side, position and rotation.

## Known-missing fields

A MUST field whose upstream data is not available yet MAY be omitted, provided the prim carries
`pcba:prov:<attr> = "not_yet_available"` (or `"source_data_required"` where sourcing was attempted
and failed). The PCB rules emit these as INFO **declared gaps**, separately from
WARNING advisories and failures. A waiver records unavailable data; it does not
establish that the missing information is safe for a downstream consumer to ignore.

**Reporting limitation:** `simready-validate` filters INFO and WARNING
issues out of its returned profile results. Its PASS cannot establish that no
declared gaps or advisories remain. To retain all three buckets, use the contract's
reference validator, which reports failures, declared gaps and warnings separately.

## Validate

```bash
simready-validate --profile PCB-Assembly --version 1.0.0 board.usda -v
```

The reference sample is `sample_content/pcb/assembly/board_min.usda`, with its component packages
under `assembly/protos/`.

Build/install prerequisites and the verified Foundations 2 aware validator are
documented in the PCB tier's repository `README.md`. Validators older than the 2026.10 generation cannot
load the dotted contract catalogs. Select the profile explicitly as above unless the
asset carries `customLayerData.SimReady_Metadata.validation` profile metadata;
`pcba:*` attributes alone do not select it.

The minimal metadata fixture has no blocking failures. Any advisory findings are
visible only through a reporter that retains them. The same board authored as a
`class` master placed twice on a panel exercises abstract-master discovery; it is
not proof of every panel composition pattern or render/runtime readiness.

## Relationship to SimReady core

The profile shares core's `upAxis = Z` convention (`UN.006`) but its millimetre stage
(`metersPerUnit = 0.001`) differs from core's `UN.007` (`metersPerUnit = 1.0`), so it does not
include core's Minimal Placeable Visual feature (`FET001_MinimalPlaceableVisual`). Which core requirements the
profile adopts directly is an open design question.
