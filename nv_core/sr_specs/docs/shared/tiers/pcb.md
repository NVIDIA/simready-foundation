# PCB Tier

The PCB tier is the SimReady packaging of the **PCB to USD input contract**: the
stage structure, geometry and `pcba:*` metadata a printed circuit board, or a
populated assembly (PCBA), must carry as a USD asset so that every component,
pin, pad and hole can be discovered by attribute and role. The motivating
consumer is an AOI (automated optical inspection) synthetic-data pipeline, but
the rules read only the asset and apply whatever produced it.

It depends on the Core tier for the Foundations 2 contract loader. Its profiles
select no Core contract: a PCB stage is authored in millimetres
(`metersPerUnit = 0.001`), which Core's Minimal Placeable Visual feature does
not accept.

The tier is an incubation tier. Its rules follow the PCB to USD input
contract document, which is versioned separately and may change between minor
versions; the way the rules are grouped into capabilities and profiles is the
tier's own. See [Tiers](../../guides/tiers.md) for what that distinction means.

The tables below reflect the catalogs in the current source tree. The tier's
capability JSON and profile TOML files remain the machine-readable sources of
truth.

## Profiles

| Profile | Available versions | Catalog file |
| --- | --- | --- |
| [PCB-Assembly](../../../../tiers/simready_foundation_tier_pcb/simready/foundation/tier_pcb/profiles/pcb_assembly.md) | `0.1.0`, `1.0.0` | `pcb_assembly.toml` |
| [PCB-Board](../../../../tiers/simready_foundation_tier_pcb/simready/foundation/tier_pcb/profiles/pcb_board.md) | `0.1.0`, `1.0.0` | `pcb_board.toml` |
| [PCB-Component](../../../../tiers/simready_foundation_tier_pcb/simready/foundation/tier_pcb/profiles/pcb_component.md) | `1.0.0` | `pcb_component.toml` |

`PCB-Assembly` covers a populated board. `PCB-Board` covers the board on its
own. `PCB-Component` covers one component package file, before it is placed.

The capabilities are cut by entity, so that a component, a board and an
assembly can each be validated separately. `CAP217_PcbAssembly` holds the rules
that connect a board and its components. Four requirements are defined by this
tier and not by the input contract: `CI.008`, and `BG.015`, `BG.016`, `BG.017`,
which carry the input contract's `BG.012` by entity.

Version `0.1.0` of `PCB-Assembly` and `PCB-Board` is the original cut: six
capabilities, with site occupancy under the single code `BG.012`. It stays
published next to `1.0.0` and is not changed. `PCB-Component` and
`CAP217_PcbAssembly` exist from `1.0.0`.

## Capabilities

The PCB tier owns seven capabilities and no
runtime-tested features. Its profiles select these capabilities directly.

| Capability | Purpose | Available versions |
| --- | --- | --- |
| [`CAP211_PcbComponentIdentity`](../../../../tiers/simready_foundation_tier_pcb/simready/foundation/tier_pcb/capabilities/CAP211_PcbComponentIdentity.md) | PCB Component Identity | `0-1-0`, `1-0-0` |
| [`CAP212_PcbComponentGeometry`](../../../../tiers/simready_foundation_tier_pcb/simready/foundation/tier_pcb/capabilities/CAP212_PcbComponentGeometry.md) | PCB Component Geometry | `0-1-0`, `1-0-0` |
| [`CAP213_PcbBoardGeometry`](../../../../tiers/simready_foundation_tier_pcb/simready/foundation/tier_pcb/capabilities/CAP213_PcbBoardGeometry.md) | PCB Board Geometry | `0-1-0`, `1-0-0` |
| [`CAP214_PcbUsdCore`](../../../../tiers/simready_foundation_tier_pcb/simready/foundation/tier_pcb/capabilities/CAP214_PcbUsdCore.md) | PCB USD Core | `0-1-0`, `1-0-0` |
| [`CAP215_PcbAoiAppearance`](../../../../tiers/simready_foundation_tier_pcb/simready/foundation/tier_pcb/capabilities/CAP215_PcbAoiAppearance.md) | PCB AOI Appearance | `0-1-0`, `1-0-0` |
| [`CAP216_PcbDeliveryPackage`](../../../../tiers/simready_foundation_tier_pcb/simready/foundation/tier_pcb/capabilities/CAP216_PcbDeliveryPackage.md) | PCB Delivery Package | `0-1-0`, `1-0-0` |
| [`CAP217_PcbAssembly`](../../../../tiers/simready_foundation_tier_pcb/simready/foundation/tier_pcb/capabilities/CAP217_PcbAssembly.md) | PCB Assembly | `1-0-0` |

The tier's `catalog-map.json` and each contract's `legacy_identity` record the
Foundations 1 style ID (`FET_211_STANDARD` to `FET_217_STANDARD`) each
capability corresponds to.

## Package contents and discovery

The distribution advertises both the `usd_validation_nvidia` and
`simready.tier` entry-point groups. Together they expose:

- Requirement documentation plus registered validators for the `BG.*`, `CG.*`,
  `CI.*` and `UO.*` codes.
- Generated requirement enums.
- Capability JSON and profile TOML catalogs.

The tier ships no runtime tests; `runtime_tests_path` is `None`.

For the package layout, build commands, and local development notes, see the
README in `nv_core/tiers/simready_foundation_tier_pcb/` in the source tree.
