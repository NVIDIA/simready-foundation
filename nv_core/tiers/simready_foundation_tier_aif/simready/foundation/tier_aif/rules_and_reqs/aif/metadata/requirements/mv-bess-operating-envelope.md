# BESS operating envelope

| Code | AM.012 |
| --- | --- |
| Validator | {oav-validator-latest-link}`am-012` |
| Compatibility | {compatibility}`AIF` |
| Tags | {tag}`essential` |

## Summary

Author the 14 MVBESS attributes on the Properties layer and preserve their types, units and finite defaults on the composed default prim. Both prims declare `aif:core:assetClass` as a USD string identifying `MVBESS`. See the [equipment sheet](../../../../../../../../../../standards/equipment-classes/aif-v0.3/mv-bess.csv) for the field names and units.

Rated voltage, energy, continuous charge and discharge powers, operating frequency, and overcurrent duration are positive. Active and reactive power may be signed. Apparent power and AC current are magnitudes and may be zero. Short-time overcurrent capability is at least one times its reference current, for the stated duration.

State-of-charge limits satisfy `0 ≤ lower < upper ≤ 1`. Both efficiencies are greater than zero and at most one. The charge efficiency converts AC input energy into stored energy. The discharge efficiency converts withdrawn stored energy into AC output energy.
