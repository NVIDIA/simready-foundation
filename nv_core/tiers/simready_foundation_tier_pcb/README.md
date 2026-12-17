# simready-foundation-tier-pcb

SimReady Foundation **PCB tier**: the PCB/PCBA AOI validation content as a
separately publishable tier wheel — requirements and validator rules, capability contracts, and
profiles for the **PCB → USD contract**, which defines the
stage structure, geometry, and `pcba:*` metadata a printed circuit board or a
populated assembly (PCBA) must carry as a USD asset. The profiles describe assets,
not pipeline stages: they apply whatever produced the file. The motivating
consumer is the AOI synthetic-data pipeline.

## Contents

- `simready/foundation/tier_pcb/rules_and_reqs/pcb_aoi/` — the `pcb_aoi`
  requirement tree: requirement markdown plus `validation.py` rule modules for
  board geometry (`BG.*`), component geometry (`CG.*`), component identity
  (`CI.*`), and USD organization (`UO.*`).
- `simready/foundation/tier_pcb/capabilities/` — seven Foundations 2 capability contracts, cut by
  entity, one JSON plus one page per contract: `CAP211_PcbComponentIdentity`,
  `CAP212_PcbComponentGeometry`, `CAP213_PcbBoardGeometry`, `CAP214_PcbUsdCore`,
  `CAP215_PcbAoiAppearance`, `CAP216_PcbDeliveryPackage` and `CAP217_PcbAssembly`.
  None has a runtime test, so none is a feature and the tier ships no `features/` directory.
- `simready/foundation/tier_pcb/catalog-map.json` — maps each contract to its Foundations 1 style ID
  (`FET_211_STANDARD` … `FET_217_STANDARD`).
- `simready/foundation/tier_pcb/profiles/` — three profiles: `PCB-Assembly` (a populated circuit
  board assembly), `PCB-Board` (the board on its own) and `PCB-Component` (one component package
  file, before it is placed).

## Usage

This tier uses the Foundations 2 contract layout. It requires the **2026.10 generation of
`simready-validate`** together with `usd-validation-nvidia` 1.21 or later and Python 3.11–3.14;
earlier `simready-validate` releases cannot load the dotted contract catalogs. Install the
validator with the repository's root `requirements.txt`, which resolves a compatible build, then
build and install the tier wheels:

```bash
python -m pip install -r requirements.txt
python nv_core/tiers/_tooling/build_tiers.py
python -m pip install nv_core/tiers/_build/dist/simready_foundation_tier_core-*.whl nv_core/tiers/_build/dist/simready_foundation_tier_pcb-*.whl
simready-validate --profile PCB-Assembly --version 1.0.0 board.usda -v
```

Run these commands from the Foundation repository root in your virtual environment. Building
requires `uv` on `PATH` and the build dependencies described in
`nv_core/tiers/_tooling/README.md`. Reinstalling a rebuilt wheel at the same version requires
`--force-reinstall --no-deps`. The PCB wheel is an alpha artifact built locally; it is not yet
published to a package index.

Discovery is via the standard tier entry points (`usd_validation_nvidia` and
`simready.tier`); no path flags are required once the wheel is installed.
Select `--profile PCB-Assembly --version 1.0.0` explicitly unless the asset has
`customLayerData.SimReady_Metadata.validation` profile metadata. The CLI does not
infer this profile from `pcba:*` attributes.

## Version and reporting scope

The tier publishes two profile versions side by side. `1.0.0` is the current one: seven capability
contracts at `1-0-0` and 41 requirements, each backed by a validator. `0.1.0` is the original cut
and is kept unchanged (see below). The `1-0-0` contracts separate the concerns of a component, a
board and an assembly, so that each can be validated on its own:

| Profile | Validates | Capability contracts |
|---|---|---|
| `PCB-Component` | one component package file | `CAP211`, `CAP212`, `CAP214`, `CAP215`, `CAP216` |
| `PCB-Board` | the board, with or without components | `CAP213`, `CAP214`, `CAP215`, `CAP216` |
| `PCB-Assembly` | the populated board | all seven, including `CAP217_PcbAssembly` |

`CAP217_PcbAssembly` holds the rules that connect a board and its components: refdes uniqueness,
placement, the component registry, barrels, pin-to-pad association and pad-at-pin geometry.

**Rules and the input contract.** The validator rules implement the **PCB to USD input contract
v1.1.0**. The contract document and its reference validator are published with the contract
release. Wheel, profile and contract carry independent version numbers — the contract's version
is not the `--version` argument. The tier differs from the input contract in two ways:

- How the rules are grouped into capabilities and profiles is the tier's own.
- Four requirement codes are defined by the tier. `CI.008` requires a package prototype to describe
  itself, which is what makes `PCB-Component` possible. `BG.015`, `BG.016` and `BG.017` carry the
  input contract's `BG.012` split by entity (site occupancy, joint association, pad geometry
  agreement). `BG.012` itself stays registered for the `0-1-0` contracts; the checks are the same,
  reported under the one code.

**Version 0.1.0.** `PCB-Assembly` and `PCB-Board` also resolve at `0.1.0`: six capability contracts
(`CAP211`–`CAP216` at `0-1-0`), 38 requirements, with site occupancy and association under the single
code `BG.012`. Old and new rules are registered side by side, so an asset can be validated against
either version; `0.1.0` has no `PCB-Component` profile, no `CAP217_PcbAssembly` and no `CI.008`.
A board that passes `PCB-Assembly` `0.1.0` passes `1.0.0`. The checkers are shared by both
versions and follow input contract 1.1.0, so `UO.012` checks a shader's `info:mdl:sourceAsset`
under either: a material using an unbundled MDL module that is not a renderer-provided core module
fails.

`simready-validate` (checked through 2026.8.0rc3; not re-checked on 2026.10.0) returns blocking and non-blocking failures but
filters out INFO declared gaps and WARNING advisories. A PASS therefore means no
reported failure; it does not prove that no declared gaps remain. The contract's
reference validator reports all three buckets (failures, declared gaps, warnings)
when a complete report is needed. The tier does not provide a replacement
reporting engine.

## Tests

After building and installing the current wheel:

```bash
python -m pip install pytest
python -m pytest nv_core/tiers/simready_foundation_tier_pcb/tests/ -q
python build_docs.py
```

The tests read their samples from `sample_content/pcb/` at the repository root, so they run from a
checkout. The USD files are tracked with Git LFS. Run `git lfs pull` if one starts
with `version https://git-lfs.github.com/spec/v1` instead of `#usda 1.0`.
The boards carry no renderable geometry: they illustrate the metadata contract and are not a
render or runtime acceptance test. Every test works on a scratch copy; the sample content is never
modified.

The samples are split by what each profile validates (see `sample_content/pcb/README.md`):

- `sample_content/pcb/component/QFN8.usda`, `HDR2.usda` — two package files that describe
  themselves (`CI.008`). Each passes `PCB-Component` on its own.
- `sample_content/pcb/board/board_bare.usda` — a board with no components placed. It passes
  `PCB-Board` and fails `PCB-Assembly`.
- `sample_content/pcb/assembly/board_min.usda` — the conformant reference assembly. It references
  the same two packages from `assembly/protos/`, and its placements author only placement data. It
  passes `PCB-Assembly` and `PCB-Board`.
- `sample_content/pcb/placement_authored/board_min.usda` — the same assembly with every component
  attribute authored on the placement. It is a conformant assembly (`CI.008` is advisory there) and
  the base for every mutation: the negative matrix (expected: exactly the rule for the mutated
  requirement fires, at the stated severity) and the composition scenarios (expected: the named rule
  fires, or the panel passes). Its prototypes fail `PCB-Component` on `CI.008`, by design.
- `sample_content/pcb/placement_authored/board_bad_role.usda` — that board with one pad role set to
  `board_bogus`. Validated through the profile (expected: FAIL with exactly one UO.009).

The suite covers: tier registration and entry-point discovery, with every requirement code of
every capability contract backed by a registered checker and each of the 41 codes in exactly one
contract, the `catalog-map.json` entries, and profile resolution through the Foundations 2 catalog;
profile validation of the bundled conformant board and a planted-defect board under
`PCB-Assembly`, of a bare board under `PCB-Board`, and of a package file under `PCB-Component`, with the
conformant board also checked at every published version; a negative matrix that applies one deliberate
violation at a time to a scratch copy of the conformant board and asserts that exactly the rule for
that code reports it at the stated severity (every registered code has at least one case, so a rule
added without one fails the suite); direct rule tests for the declared-gap
markers and the no-stuff conditional; and composition shapes that must not produce wrong verdicts —
unresolved component references (UO.012), invalid roles inside referenced package prototypes,
mixed local/external references, class masters outside the default prim, reference-strength
overrides, panels built from external board references, an unused board class beside its
placements, a pin association that contradicts the component in a second board scope, inherited
`strongerThanDescendants` material bindings (UO.017), a class mesh standing in for placed
instances, and revalidation of a stage edited after a previous run. Traversal visits every
distinct composed definition once, de-duplicated by composed identity with board scope for
identity-bearing prims.

The material check resolves direct, all-purpose `material:binding` relationships (strength and
inheritance honoured, prototype meshes evaluated under their placements). Collection-based and
purpose-specific bindings are not resolved — a stated alpha limitation; UO.017 skips, never
fails, meshes it cannot resolve.

For tier anatomy and build/publish instructions, see the foundation guide
(`nv_core/sr_specs/docs/guides/foundation_pypi.md`) and the tooling README
(`nv_core/tiers/_tooling/README.md`). The Python build command above also works
on Windows.
