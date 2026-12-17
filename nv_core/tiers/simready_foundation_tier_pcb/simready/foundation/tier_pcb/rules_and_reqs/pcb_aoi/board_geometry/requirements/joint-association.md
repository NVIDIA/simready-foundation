# Joint Association

| Code | BG.016 |
|------|------|
| Validator | `JointAssociationChecker` |
| Compatibility | {compatibility}`open-usd` |
| Applies to | `board_pad`, `board_barrel` and `board_paste` naming a component terminal |
| Requirement level | MUST |
| Tags | `board`, `assembly`, `association` |

> **Defined by this tier.** PCBA to USD Input Contract 1.1.0 (sections 6 and 10) states these
> rules under one code, [BG.012](hole-occupancy.md), which the `0-1-0` contracts still select. The
> `1-0-0` contracts carry them as BG.015, BG.016 and BG.017 so that a
> board and an assembly can each be validated on their own.

## Summary

A site's `pcba:board:refdes` + `pcba:board:componentPinNumber` resolves to a pin of the named
component; at most one pad per side and one barrel claim a joint; every through-hole joint has a solder-side ring carrying the pair.

## Description

This rule needs the placed components to check anything, so it belongs to the assembly, not the
bare board. The pair resolves within the containing board; repeated panel positions resolve within
their own board, not across the panel.

A THT joint has a top ring, solder-side ring, and barrel, all carrying the same association. At
most one pad per side and one barrel may claim a given terminal.

Sites naming a component that is not on the stage are summarised once as unverifiable, not failed,
so a board staged ahead of its component geometry is not buried in findings.

## Why is it required?

Solder generation and joint inspection need the correct terminal at each site. A pair that exists
but does not resolve places simulated solder on a joint that does not exist.

## How to comply

Keep `componentPinNumber` equal to the component's `pcba:pin:number`; one pad per side per joint.
Preserve the board-side association when composing component prototypes, and verify that THT rings
and barrels name the same terminal.

### What the checker proves

That each pair resolves to a pin of the named component, that every solderable pin is claimed by a
site, that a through-hole joint has its solder-side ring, and that no joint is claimed by more than one pad per side or more than one
barrel. It cannot verify a site whose component is not on the stage.

## For More Information

- [PCB Board Geometry](../capability-board_geometry.md)
- [Site Occupancy (BG.015)](site-occupancy.md)
- [Pad Geometry Agreement (BG.017)](pad-geometry-agreement.md)
