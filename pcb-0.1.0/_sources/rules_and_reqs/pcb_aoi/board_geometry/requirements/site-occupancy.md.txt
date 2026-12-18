# Site Occupancy

| Code | BG.015 |
|------|------|
| Validator | `SiteOccupancyChecker` |
| Compatibility | {compatibility}`open-usd` |
| Applies to | `board_pad` and `board_barrel` |
| Requirement level | MUST, conditional on site occupancy |
| Tags | `board`, `pad`, `barrel`, `association`, `instanceable` |

> **Defined by this tier.** PCBA to USD Input Contract 1.1.0 (sections 6 and 10) states these
> rules under one code, [BG.012](hole-occupancy.md), which the `0-1-0` contracts still select. The
> `1-0-0` contracts carry them as BG.015, BG.016 and BG.017 so that a
> board and an assembly can each be validated on their own.

## Summary

Every `board_pad` and `board_barrel` MUST declare `pcba:board:occupied`, or declare
that occupancy is unresolved using the provenance convention below. An occupied
site names its component terminal with **`pcba:board:refdes` +
`pcba:board:componentPinNumber`**. This applies to SMT pads as well as THT joints.

`board_hole` is optional bookkeeping; occupancy and association belong on the
actual pad or barrel. There are no `holeSide` or `plated` fields.

## Description

This is what a board site states about itself, which a bare board can satisfy with no
components present. Whether the pair *resolves* to a real pin is
[BG.016](joint-association.md); whether the pad sits at that pin is
[BG.017](pad-geometry-agreement.md).

Author associations board-side so component pins can remain in shared,
instanceable package prototypes. `componentPinNumber` matches the component's
`pcba:pin:number` and is distinct from the pad's own `pcba:board:padNumber`.

When the component prim exists, `pcba:board:component` is a SHOULD relationship
to it. Its absence is not a failure; when authored it must agree with `refdes`.
The pair is authoritative. A bare board-side
`pcba:pin:number` is also read, with a warning; author `pcba:board:componentPinNumber`.

### Known empty versus unresolved

- On a pad with `occupied = false`, author `intentionallyUnpopulated`: `true`
  means no-stuff by design; `false` means a genuinely missing component.
- An unoccupied barrel does not require `intentionallyUnpopulated`.
- If occupancy is unresolved, **omit `occupied`** and author
  `string pcba:prov:occupied = "not_yet_available"` (or `"source_data_required"`
  after unsuccessful sourcing). Do not author `intentionallyUnpopulated` while
  occupancy is unresolved. Neither an association nor a no-stuff claim is owed
  for an unresolved site. The checker emits an INFO declared gap.

## Fields

| Attribute | Type | Requirement |
|-----------|------|-------------|
| `pcba:board:occupied` | `bool` | MUST on pads and barrels, unless explicitly deferred |
| `pcba:board:intentionallyUnpopulated` | `bool` | MUST on pads with authored `occupied = false` |
| `pcba:board:refdes` | `string` | MUST when occupied |
| `pcba:board:componentPinNumber` | `string` | MUST when occupied; references a component pin |
| `pcba:board:component` | relationship | SHOULD when occupied and the component prim exists |

## Why is it required?

A no-stuff site and a missing component are indistinguishable in the geometry; the
occupancy state is what lets an inspection system tell them apart. Explicit deferral
avoids inventing either condition when the data is unknown.

## Examples

These fragments illustrate metadata; geometry and other required fields are omitted.

```usda
def Mesh "Pad_J1_1"
{
    custom token pcba:mesh:role = "board_pad"
    custom string pcba:board:padNumber = "1"
    custom bool pcba:board:occupied = true
    custom string pcba:board:refdes = "J1"
    custom string pcba:board:componentPinNumber = "1"
    rel pcba:board:component = </Board/Components/J1>
}

def Mesh "Pad_NoStuff"
{
    custom token pcba:mesh:role = "board_pad"
    custom string pcba:board:padNumber = "2"
    custom bool pcba:board:occupied = false
    custom bool pcba:board:intentionallyUnpopulated = true
}

def Mesh "Pad_Unresolved"
{
    custom token pcba:mesh:role = "board_pad"
    custom string pcba:board:padNumber = "3"
    custom string pcba:prov:occupied = "not_yet_available"
}
```

## How to comply

Author occupancy and the conditional fields on every actual pad and barrel prim,
board-side, so component prototypes stay shareable.

### What the checker proves

Presence of `occupied` or its unresolved marker, the no-stuff distinction on
unoccupied pads, the association pair on occupied sites, and agreement between an
authored `pcba:board:component` relationship and `refdes`. It does not check that
the pair resolves; that is BG.016.

## For More Information

- [PCB Board Geometry](../capability-board_geometry.md)
- [Joint Association (BG.016)](joint-association.md)
- [Pad Geometry Agreement (BG.017)](pad-geometry-agreement.md)
- [Hole and Pad Geometry (BG.010)](hole-and-pad-geometry.md)
