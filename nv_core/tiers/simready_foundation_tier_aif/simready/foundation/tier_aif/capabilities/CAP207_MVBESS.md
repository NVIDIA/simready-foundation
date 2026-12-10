# Medium-voltage battery energy storage system

| Property | Value |
|---|---|
| Contract | `CAP207_MVBESS.0-3-0` |
| Tier | AIF |
| Runtime | OpenUSD |
| Profile | [MV-BESS@0.3.0](../profiles/mv-bess.md) |
| Dependencies | `CAP200_AifMetadata.0-3-0`, `CAP201_ConnectionPoints.0-3-0`, `CAP203_Electrical.0-3-0` |

| Requirement | What the asset must provide |
|---|---|
| [AM.012](../rules_and_reqs/aif/metadata/requirements/mv-bess-operating-envelope.md) | Integrated BESS identity, a reference operating point, and consistent storage and short-time overload limits. |
| [EL.007](../rules_and_reqs/aif/electrical/requirements/mv-bess-ac-terminal.md) | A bidirectional AC power terminal at the nominal site frequency. |
