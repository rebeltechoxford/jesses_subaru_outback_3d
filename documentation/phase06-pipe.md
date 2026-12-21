# Phase 06 · EGR tube geometry checkpoint · 21 December 2026

Local trial only. The installed pipe intersected the valve by 1,793.27 mm³ and the LH head by 5,167.58 mm³. Both measure zero in the 67-part Blender export. No other screened overlap exceeded 0.001 mm³. The forward-facing actuator corrects the direction assumed in the earlier E18 preview. The installed assembly and [private preview](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=e18#engine-timing) remain unchanged.

Straight withdrawal first hits E4 at 11 mm for the inner valve flange bolt and 15 mm for the pipe. The outer mounting bolt meets the heater return at 21 mm. Next, inspect the E4 branch and upper flange orientation against the drawings before changing the removal path. Keep work to one small task per run. Full motion checks, tool access and publication remain pending.

## Evidence and assumptions

[Subaru FU-04653](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=2) and [FU-02133](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=38) show two rear-facing pipe joints, the upward manifold connection and the relative motor orientation. The [2010 catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_auxiliaries/emission_control_egr.html) and [3.6 pipe fitment](https://www.subarupartsdeal.com/parts/subaru-pipe-e-g-r~14726aa170.html) support 14726AA170. The two 14719AA033 and one 14719AA040 gasket assignments are inferred from count and location. [2010 BRF donor photos](https://baza.drom.ru/moskva/sell_spare_parts/klapan-egr-subaru-legacy-2010-14710aa710-brf-ez36d-g18385885954.html) show both flanges and the corrugated portion. Reuse the [earlier evidence](phase06-egr.md) for E18 wire colors.

Dimensions, clocking, bellows crowns, mounting faces, alloy tint, lead slack and paths are estimated. The two cutaway ports terminate locally. There is no verified flow model or service procedure. The static screen considers the trial against the registered assembly with the earlier throttle, purge, coolant loop and boot studies substituted. Unchanged host interfaces with nontrial parts and sheet references are excluded. The pull screen assumes starter and intake boot items clear, keeps E4 fixed and samples axial travel at 1 mm increments. It does not verify hand or tool room.

## Reproduce

1. Run `python scripts/pipe06.py`.
2. Run Blender with `--background --factory-startup --python-exit-code 1 --python blender/scripts/egr.py -- --pipe`. The separate visible inspection file is `.work/pipe06/Pipe.blend`. The local export is `.work/pipe06/pipe06.glb`.
3. Run `python scripts/check_pipe06.py` for the recorded static and first-contact screen. Read the reported collisions even when the script exits successfully.
4. After the path and geometry settle, recheck E18, vent travel, bend radii, bores, hose clearance, engine roll and hot clearance. Run `python scripts/check_release_sweep.py --pipe` for the coupled checks before a viewer release. This switch is prepared and untested. Keep the earlier E18 view as a comparison.
