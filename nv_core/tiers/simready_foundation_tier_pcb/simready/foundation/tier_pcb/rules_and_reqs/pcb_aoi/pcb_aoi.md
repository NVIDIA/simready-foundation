# PCB AOI

The requirement sets in this category define the **USD contract** for a printed circuit board and its
components: what a board, a component package, or a populated assembly must carry as a USD asset
so that every component, pin, pad and hole can be discovered by attribute and role. The
motivating consumer is an AOI (automated optical inspection) synthetic-data pipeline that renders
the board and simulates solder and component defects; the rules apply to the asset regardless of
what produced it.

The contract is organized by requirement codes **CI / CG / BG / UO** (four requirement sets) and
composed into capability contracts — `CAP211_PcbComponentIdentity` component identity,
`CAP212_PcbComponentGeometry` component geometry, `CAP213_PcbBoardGeometry` board geometry, `CAP214_PcbUsdCore` USD
core, `CAP215_PcbAoiAppearance` AOI appearance, `CAP216_PcbDeliveryPackage` delivery package and
`CAP217_PcbAssembly` assembly — which the [`PCB-Assembly`](../../profiles/pcb_assembly.md) profile
composes for a populated board, the [`PCB-Board`](../../profiles/pcb_board.md) profile for the board
on its own and the
[`PCB-Component`](../../profiles/pcb_component.md) profile for one component package. Attributes use
the sub-namespaced `pcba:` convention (`pcba:component:*`, `pcba:mesh:*`, `pcba:pin:*`,
`pcba:board:*`).

```{toctree}
:maxdepth: 1

Component Identity <component_identity/capability-component_identity>
Component Geometry <component_geometry/capability-component_geometry>
Board Geometry <board_geometry/capability-board_geometry>
USD Organization <usd_organization/capability-usd_organization>
```
