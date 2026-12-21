# Coolant temperature connector E8

Phase 06 preview · February 2010 US Outback 3.6R Limited · 21 December 2026

[E8 release and refit](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot&headView=sender#engine-timing) · [Unplugged](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot&headView=sender&e8=off#engine-timing) · [Pins and copper](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot&headView=sender&e8=pins#engine-timing) · [Wire colors](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot&headView=sender&e8=loom#engine-timing) · [Installed bank](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot&headView=LH#engine-timing) · [Fit report](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/ect-fit.json)

Replaced the LH coolant sensor plug placeholder with a brown two-way connector, lock tab, blades, receptacles, seals and a taped branch to the LH harness. Release and Refit move the plug while the branch bends. Pins reveals the copper cores. Loom exposes the two factory wire colors. The installed model now contains 8,442 parts.

## What to inspect

Open **Sensor** in **Head outlets & hoses**. Press **Release** to see the tab move first. Pause or drag the slider to compare the lock window with the sensor lug. Watch the wire seals rise with the plug while the jacket stays at the engine harness. Choose **Refit** at the far end to see the same poses in reverse. **Pins** makes the molded bodies translucent. **Loom** hides the tape and turns the view around so the wire stripes face the camera. Tap the same mode again to see the shell. **LH** restores the installed context.

The motion illustrates a possible path. It does not establish a safe removal procedure. The model has no calibrated force, hand envelope, terminal spring force or seal compression.

## Evidence and identification

Subaru [FU-05055](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=27) locates the sender and washer. [WI-25518](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page=139), [WI-25519](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page=140) and [WI-25520](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page=141) trace E8 pin 1 yellow/green and pin 2 brown/white. The [engine harness drawing](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page=245) and [connector key](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page=246) identify the brown two-way plug at B-4. The [replacement plug photos](https://www.ebay.com/itm/225743310822) and [sender photo](https://www.ebay.com/itm/176610828332) are shape comparisons only. The [US 3.6 catalog](https://subaru.oempartsonline.com/v-2010-subaru-outback--3-6r--3-6l-h6-gas/electrical--powertrain-control?assembly=4) lists multiple sensor references.

| Wire from the harness connector | Diagram trace | Model boundary |
| --- | --- | --- |
| 1 · YG · yellow with green tracer | Shared sensor return via P and T. E2/B21 cavity 6 to ECM A21 at B134. Knock sensors E14 and E48, oil temperature E75 and manifold absolute pressure E21 also appear on this circuit. | Modeled to the LH trunk. Splices and ECU termination remain schematic. |
| 2 · BrW · brown with white tracer | Coolant signal through E2/B21 cavity 12 to ECM D22 at B137. | Separate insulated conductor to the same trunk. |

The brown E8 plug has a different function from the black E75 oil temperature connector and the E11 oil pressure switch. The comparison plug has two red leads. Its housing, latch and cavity photographs informed the shape. Subaru's wire colors take precedence. The catalog distinguishes 22630AA140 and 22630KA140. Confirm the part marking and build applicability before choosing a replacement. Neither the photographed plug family nor its dimensions have been matched to this car.

## Measured in the installed export

The E8 study screened 191 local pairs, 19 interfaces, 47 release poses and 50 seated roll poses. The model clears the compressor by 8.02 mm and fuel crossover by 5.07 mm during release. The smallest roll gap is 4.00 mm to the crossover. An unpressed 1 mm pull catches the lock. Treat the 0.00166 mm³ residual at the fixed socket seat as export rounding. The viewer and geometry check agreed to within 0.00002 mm over 1,262,467 vertex samples. These numbers describe the model only.

| Check | Result |
| --- | ---: |
| Fixed head outlets and hoses, including the new socket seat | 273 candidate pairs, 25 seats |
| Largest modeled interface gap among 19 E8 interfaces | 0.08906 mm |
| Negative control, pull 1 mm with tab untouched | 1.17991 mm³ interference at the lug |
| Smallest gap to unrelated parts during unplugging | 4.52623 mm to LH conduit rib |
| Fuel crossover, compressor stub, high line, belt during unplugging | 5.07469, 8.02213, 14.70196, 70.72909 mm |
| Final minimum fixed-to-free separation | 2.70411 mm |
| Seated branch to fixed neighbors during crank and support roll | 4.00016 and 5.96930 mm |
| Branch centerline at 25 lifts | 142.60224–142.60524 mm |
| Minimum centerline bend radius | 8.38 mm |

The sensor shoulder and socket share a nominal plane at Z = 166 mm. The two float32 transforms put their faces 0.0000149 mm apart in penetration. The test bounds both depth and volume for this particular joint. Across the other moving pairs the largest residual was 0.0000811 mm³. The 0.015 mm nominal blade gap represents assembly space, with no spring model to demonstrate conductivity.

The release follows an estimated 11° rocker rotation in 1° increments, 12 mm of translation in 0.5 mm increments and an 11° return. The wire exit moves with the receptacle. A spline bends between the connector and the fixed trunk while preserving centerline length. A transported frame carries the wires, copper and hollow tape. The geometry assumes 1.88 mm insulation OD and 0.83 mm core OD. Each roll test covers ±3° at 0.25° increments with E8 seated. The non-engine neighbors stay fixed for this sensitivity check. The roll and unplugging tests are separate.

The engine, support and two ATF sweeps passed 3,640 positions each without wheel contact. Both upper hoses cleared their 50 flex samples apiece. The timing test passed 721 angles, the Blender crank check passed 4,326 rows and the independent case test passed 360 positions. The two previously flagged mount angles remain open. Chrome checks passed for timing, the installed model, accessory drive and cooler. All four connector links passed a phone-size check. Local and Site checkout tests passed. A separate Blender 4.5 window shows the seated, released, terminal and wire views while preserving the existing sessions.

The material audit covered 1,949 mapped geometries and 2,265,518 textured triangles. The 13 existing cross-system contact pairs still match the reviewed list. The four local Blender inspection frames are a solid-color study. The browser shows the PBR finishes and wire tracers. The prior live MCP timeout remains unresolved.

## Reproduce

- Run `python scripts/check_ect.py` in the geometry environment with the full cached system assets. This rebuilds [ect-fit.json](../dist/ect-fit.json) from the installed GLB including the motion lookup and vertex indices.
- Run `node scripts/test-ect.mjs` followed by `python scripts/check_ect_view.py`. The first script uses the same connector controller as the browser. The second compares all 14 part positions with the geometry test at each of the 47 poses. Positions are temporary local files. Leaving the study restores the original meshes and transforms.
- Run `npm run build`, `npm test` and the Chrome timing, anatomy, drive and cooler tests. The viewer bundles the motion data for offline use. The optional cooling pack adds the radiator hose references.
- For authoring, the current [Blender exterior](../blender/systems/EngineExterior.blend) already contains the connector. [Mesh generation](../scripts/ect.py) and [the Blender import](../blender/scripts/ect.py) describe the one-time addition to the prior 7bb4675 baseline. Use a separate worktree for regeneration. Reapply the chain lands and pack the engine after export.

## Open work

Phase 06 remains open. Verify the sender revision, connector keying, wire gauge, seals, latch travel, actual routing and access on the car. The narrowest modeled bend is 8.38 mm. Check strain and hot movement before treating this path as serviceable. The preheat plumbing, crankshaft, separator and access watchlists remain open.

Next in Phase 06, trace the preheat hoses at the throttle body, their supply and return ports, brackets and clamps against the US H6 drawings. Check the E75 oil temperature sensor separately from E8 and E11. Keep the existing crankshaft acceptance criteria in force.

See the [crankshaft acceptance criteria](crankshaft-roadmap.md) and [Phase 16 watchlist](phase16.md).
