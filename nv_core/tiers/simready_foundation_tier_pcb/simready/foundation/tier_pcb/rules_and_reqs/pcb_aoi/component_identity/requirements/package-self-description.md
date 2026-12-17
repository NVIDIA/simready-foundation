# Package Self-Description

| Code | CI.008 |
|------|------|
| Validator | `PackageSelfDescriptionChecker` |
| Applies to | the root prim of a component package prototype |
| Requirement level | MUST for a standalone component package file; SHOULD for a prototype referenced inside an assembly |
| Tags | `parts`, `library`, `instanceable` |

> **Defined by this tier.** This requirement is not part of PCBA to USD Input Contract 1.1.0.

## Summary

A component package describes itself. The attributes that are true of every placement of the
package — how it mounts, what kind of part it is, its package and footprint, pin count, height,
geometry reference, nominal appearance and part identity — are authored on the package prototype's
root prim. The placement carries only what is true of one placement: `pcba:component:refdes`,
`side`, `nominalPosMm`, `nominalRotationDeg`, the optional `customerPartNumber`, and any override.

## Description

A shared component library is only checkable if a package can be validated before it is placed
anywhere. A prototype file whose root carries `pcba:component:processClass` (and the rest of the
intrinsic set) is discoverable as a component on its own, so the component rules run against it.
Placed on a board, USD composition merges those attributes onto every placement that references the
prototype, so the existing `pcba:component:*` rules read the same values either way; an attribute
authored on both resolves to the placement's, so a placement may still override.

The intrinsic set: `processClass`, `type`, `packageType`, `footprintId`, `pinCount`, `heightMm`,
`anchor`, `bodyCentroidLocal`, `bodyColorNominal`, `finishNominal`, `materialClassNominal`, `mpn`,
`manufacturer`, `value`, `tolerance` (the last two declare-always, possibly empty, as CI.006 asks),
plus `pinPitchMm`, `polarityType` and `pin1PosMm` where they apply.

## Fields

| Attribute | Carrier | Level |
|---|---|---|
| the intrinsic `pcba:component:*` set above | package prototype root | MUST (standalone package) / SHOULD (inside an assembly) |
| `refdes`, `side`, `nominalPosMm`, `nominalRotationDeg`, `customerPartNumber` | placement | as in CI.001, CG.001, CI.006 |

## Why is it required?

A broken package placed a thousand times is one defect, not a thousand; validating the package on
its own reports it once, at the package, and lets a library vendor fix it before any board uses it.

## Example

```usda
def Xform "Proto"
{
    token  pcba:component:processClass = "SMT"
    token  pcba:component:type = "ic"
    token  pcba:component:packageType = "QFN-8"
    string pcba:component:footprintId = "QFN8_3x3"
    int    pcba:component:pinCount = 8
    float  pcba:component:pinPitchMm = 0.5
    float  pcba:component:heightMm = 0.9
    token  pcba:component:anchor = "body_centroid"
    point3f pcba:component:bodyCentroidLocal = (0, 0, 0.45)
    string pcba:component:mpn = "EXAMPLE-MPN"
    string pcba:component:manufacturer = "Example"
    string pcba:component:value = ""
    string pcba:component:tolerance = ""
    # ... body, pins, markings
}
```

## How to comply

Author the intrinsic set on the prototype root; leave refdes, side, position and rotation on the
placement. An exporter that writes a flat board with no prototypes is not addressed by this
requirement.

### What the checker proves

On a stage with no board root whose default prim carries `pkg_*` meshes (a standalone package), each
missing intrinsic attribute is a failure, unless declared with `pcba:prov:<attr>`. Inside an
assembly, a placed electrical component that references a prototype but authors intrinsic attributes
on itself draws one advisory listing them. Flat boards without references draw nothing.

## For More Information

- [PCB Component Identity](../capability-component_identity.md)
- [Refdes Identity (CI.001)](refdes-identity.md)
- [Part Identity (CI.006)](part-identity.md)
