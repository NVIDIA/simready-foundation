# Pad Geometry Agreement

| Code | BG.017 |
|------|------|
| Validator | `PadGeometryAgreementChecker` |
| Compatibility | {compatibility}`open-usd` |
| Applies to | `board_pad` naming a surface-mount component terminal |
| Requirement level | MUST |
| Tags | `board`, `assembly`, `association`, `geometry` |

> **Defined by this tier.** PCBA to USD Input Contract 1.1.0 (sections 6 and 10) states these
> rules under one code, [BG.012](hole-occupancy.md), which the `0-1-0` contracts still select. The
> `1-0-0` contracts carry them as BG.015, BG.016 and BG.017 so that a
> board and an assembly can each be validated on their own.

## Summary

A surface-mount pad's footprint sits at the pin it names. A pad clear of its named pin, with another
pin of the same component nearer, is a wrong association.

## Description

Surface-mount parts only: a through-hole lead is a bent or long mesh whose extent centroid does not
mark where it enters the board, so a through-hole joint's location is established by its barrel
(BG.003, BG.010). A pad whose footprint overlaps its named pin's footprint is at that pin even when
another pin (a shared land, a hand-solder extension) lies nearer its centre.

## Why is it required?

An association can be present and resolvable and still wrong; solder placed by that claim lands on
the wrong joint.

## How to comply

Verify that pad positions agree with the pins they claim.

### What the checker proves

World-space footprint overlap or nearest-pin comparison from authored `extent`. It is skipped where
geometry is absent, and it cannot verify an unresolved component. Read the reporting limits in the
[PCB-Assembly guide](../../../../profiles/pcb_assembly.md).

## For More Information

- [PCB Board Geometry](../capability-board_geometry.md)
- [Site Occupancy (BG.015)](site-occupancy.md)
- [Joint Association (BG.016)](joint-association.md)
