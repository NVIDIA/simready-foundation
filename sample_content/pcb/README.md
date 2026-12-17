# PCB sample assets

One folder per thing a PCB profile validates. Each is a small, hand-written example of the
`pcba:*` metadata the PCB tier checks; illustrative mesh geometry (points and faces) is omitted, so
these are not render or runtime samples.

| Folder | What it is | Profile | Passes |
|---|---|---|---|
| `component/` | Two component package files, each on its own: `QFN8.usda` (surface-mount) and `HDR2.usda` (through-hole) | `PCB-Component` | `1.0.0` |
| `board/` | `board_bare.usda`: a board with no components placed | `PCB-Board` | `0.1.0`, `1.0.0` |
| `assembly/` | `board_min.usda`: the same board populated, with its packages in `protos/` | `PCB-Assembly`, `PCB-Board` | `0.1.0`, `1.0.0` |

```bash
simready-validate --profile PCB-Component --version 1.0.0 sample_content/pcb/component/QFN8.usda -v
simready-validate --profile PCB-Board --version 1.0.0 sample_content/pcb/board/board_bare.usda -v
simready-validate --profile PCB-Assembly --version 1.0.0 sample_content/pcb/assembly/board_min.usda -v
```

## How the three relate

- `assembly/` is a complete delivery package: the board file, the package files it references
  under `protos/`, and a manifest listing them. It places one surface-mount part, one through-hole
  part, a fiducial and a mechanical part, and has one no-stuff pad.
- `component/` holds the same two package files that `assembly/protos/` does. A package file
  describes itself (type, process class, package, footprint, pins), so it can be validated before
  it is placed on any board.
- `board/` is the assembly's board with nothing placed. Its pads and barrels still state whether
  they are occupied and which component terminal will land on them. It fails `PCB-Assembly`, which
  needs the components.

## `placement_authored/`

The same assembly authored the other way round: every component attribute is on the placement and
the package files carry none. It is a conformant `PCB-Assembly`, but its package files fail
`PCB-Component` (`CI.008`). The tier's tests use it as the base they modify, and
`board_bad_role.usda` in it is a negative sample: one mesh role outside the vocabulary (`UO.009`).
