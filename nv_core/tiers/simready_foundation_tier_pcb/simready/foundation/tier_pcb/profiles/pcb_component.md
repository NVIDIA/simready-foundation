# PCB-Component Profile USD Authoring Guide

This document describes how to author a **component package file** that conforms to `PCB-Component`:
a USD file whose default prim is a package prototype (an Xform carrying `pkg_*` meshes and pins) that
describes itself, so the part can be validated once, on its own, before it is placed on any board.

The profile describes the **asset**, not a pipeline stage. A component library can come from a CAD
exporter, a vendor, or a script; a package that is broken is then fixed once, in the library, instead
of being reported on every board that places it.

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
carries its version as the last dotted segment (`1-0-0`).

```toml
[PCB-Component]
"1.0.0" = {features = [
], capabilities = [
    {selector = "CAP211_PcbComponentIdentity.1-0-0"},
    {selector = "CAP212_PcbComponentGeometry.1-0-0"},
    {selector = "CAP214_PcbUsdCore.1-0-0"},
    {selector = "CAP215_PcbAoiAppearance.1-0-0"},
    {selector = "CAP216_PcbDeliveryPackage.1-0-0"},
]}
```

Five capabilities:

| Capability | Codes | What it governs |
|---|---|---|
| [CAP211_PcbComponentIdentity — PCB Component Identity](../capabilities/CAP211_PcbComponentIdentity.md) `1-0-0` | `CI.002`, `CI.003`, `CI.004`, `CI.005`, `CI.006`, `CI.008` | the component package's identity: type and process class, package type, footprint id, part identity, package self-description |
| [CAP212_PcbComponentGeometry — PCB Component Geometry](../capabilities/CAP212_PcbComponentGeometry.md) `1-0-0` | `CG.002`, `CG.003`, `CG.005`, `CG.006`, `CG.007`, `CG.008` | the component package's geometry: anchor, body height, pin count, pitch and geometry, pin-1 position |
| [CAP214_PcbUsdCore — PCB USD Core](../capabilities/CAP214_PcbUsdCore.md) `1-0-0` | `UO.006`, `UO.009`, `UO.010` | conventions that apply to any PCB file: stage conventions (Z-up, millimetres), mesh roles, the `pcba:` namespace |
| [CAP215_PcbAoiAppearance — PCB AOI Appearance](../capabilities/CAP215_PcbAoiAppearance.md) `1-0-0` | `CG.009`, `CG.010`, `CG.011`, `CG.012`, `UO.011`, `UO.017` | polarity, markings, nominal appearance, per-surface material class, material binding, role/material consistency |
| [CAP216_PcbDeliveryPackage — PCB Delivery Package](../capabilities/CAP216_PcbDeliveryPackage.md) `1-0-0` | `UO.012`, `UO.013`, `UO.015`, `UO.016` | relative self-contained references, package manifest, provenance, file naming |

The package manifest and provenance requirements in `CAP216_PcbDeliveryPackage` apply to boards and
pass vacuously for a package file.

## What a conformant asset looks like

- **The default prim is the package root** and carries the intrinsic `pcba:component:*` set:
  `processClass`, `type`, `packageType`, `footprintId`, `pinCount`, `pinPitchMm` (where meaningful),
  `heightMm`, `anchor`, `bodyCentroidLocal`, `polarityType` and `pin1PosMm` (where keyed),
  `bodyColorNominal`, `finishNominal`, `materialClassNominal`, `mpn`, `manufacturer`, `value`,
  `tolerance`. No `refdes`, `side`, `nominalPosMm` or `nominalRotationDeg`: those belong to a
  placement.
- **Package meshes carry roles** (`pkg_body`, `pkg_lead`, `pkg_lid`, `pkg_marking`), a material class
  and a material binding; pins carry `pcba:pin:number`, `pcba:pin:solderable` and, where known,
  `crossSection` and `terminalType`.
- **Stage conventions** as for a board: `upAxis = Z`, `metersPerUnit = 0.001`.
- **Self-contained**: relative references only, clean ASCII file names.

A board that places this package by reference needs to author only `refdes`, `side`, `nominalPosMm`
and `nominalRotationDeg` on the placement; every intrinsic attribute composes in from the prototype,
and a placement may override one where the design differs.

## Validate

```bash
simready-validate --profile PCB-Component --version 1.0.0 QFN8.usda -v
```

The reference samples are `sample_content/pcb/component/QFN8.usda` (surface-mount) and
`sample_content/pcb/component/HDR2.usda` (through-hole). The prototype
`sample_content/pcb/placement_authored/protos/QFN8.usda` fails this profile on `CI.008`, by design:
it does not describe itself.

## Relationship to SimReady core

As for [`PCB-Assembly`](pcb_assembly.md#relationship-to-simready-core).
