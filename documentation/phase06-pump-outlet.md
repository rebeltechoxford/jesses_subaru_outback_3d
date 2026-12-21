# Pump discharge and the upper pan

Phase 06 engineering preview for the US 2010 Outback 3.6R Limited. Updated 20 December 2026.

[Trace the split](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=outlet#engine-timing) · [Inspect the recess](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=pocket#engine-timing) · [Impeller](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=impeller#engine-timing) · [Outlet checks](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/water-pump.json)

## What changed

Connected the pump pocket to the coolant bridge in the installed upper pan and its gallery casting. The new timing view shows the clearance probe through the two bank ports. Tap Turn to follow the route. The direction markers illustrate the branch split.

Under **Timing, valves & oil pump** choose **Pump · both banks**. The blue shape is a clearance volume. It includes a thin sample behind the impeller, the new branch and both ends of the cross passage. Turn advances the impeller with its existing chain ratio. The markers move in a schematic sequence to show the split. Their size, speed and arrival times do not represent coolant behavior. The installed engine and full-model anatomy use the same two edited solids.

## Why the first four routes failed

The [previous probes](phase06-water-pump.md) encountered both the solid back of the pump pocket and a feature called oil.gallery.0. That name covers cast stock around a **coolant** bridge as well as oil features. The passage in the sleeve was identified using the actual core surfaces in the export. A centerline reaching the jacket was insufficient. Behind the pocket is an open region where a simple bore would have exposed the pan interior.

A center approach encountered the oil pump. Moving toward X 44 crossed the pickup route. The reconstruction takes the discharge from the side lobe, stays toward the LH side and enters the cross passage just inboard of the turn up to the LH bank. Additional material forms a continuous cast wall across the intervening space. It ends inside the outside wall of the original sleeve. The bore passes through the new material and both original walls. The existing jacket and oil inspection meshes remain unchanged.

## Reference basis

[Subaru 104-H6, December 2009, 3.6 L pump photos 223–225](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=74) · [3.6 L parallel cooling diagram 232](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=80) · [2010 US H6 CO-02659](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=247) · [Subaru pump bulletin 09-83-21R](https://static.nhtsa.gov/odi/tsbs/2022/MC-10209924-0001.pdf#page=3)

The 3.6 L pages in Subaru training book 104-H6 show the impeller, chain wheel, a block separator and parallel paths through the cylinders and heads. The 2010 factory exploded view locates the pump and thermostat on the pan and distinguishes the separate return. The photos support the orientation and side lobe. They do not dimension the internal connection or establish the exact separator geometry. The modeled branch supplies the two existing block entrances. The downstream cylinder and head split still needs independent inspection. Earlier 3.0 L flow illustrations are unsuitable as direct evidence for that split.

## Inspection record

A 4.2 mm radius probe cleared both outlets to the block. Screened 28 gallery cores and three passage volumes, including pressure and drain isolation. The outlet probe cleared the closest oil path by 13.47 mm. Intentional 4 mm offsets hit both walls. Pump and timing checks passed 721 crank positions. The engine, support and ATF checks each passed 3,640 coupled poses.

All coordinates below are reconstructed crank-local millimetres.

- The centerline passes through (83, −168, −146.88731), (83, −154, −146.88731), (73, −107, −142.35) and (73, −73, −142.35). The trial bore has a 4.6 mm radius and the added stock a 7.25 mm outer radius. The offset of the final leg avoids coincident triangulation at the bridge. The cross passage rises at X ±87 and Y −73.
- Both staged exports preserved all 1,259 combined occurrences. Only ez.centre.upper.oil.pan and oil.gallery.0 changed vertices. Both passed watertight volume and degeneracy tests. The two solids have 0.000318 mm³ of numerical overlap.
- A 1.85 mm axial sample behind the spindle intersects the probe by 100.84 mm³. The new bore probe overlaps the independent bridge core by 382.68 mm³. Each arm overlaps the outlet by 96.37 mm³ and its corresponding block coolant volume by 327.06 mm³. All three route probes and the pocket sample have zero measured obstruction in the registered 8,420-part assembly. No unintended overlap with the other 29 inspection volumes was detected. The 13.47 mm figure measures distance between probes. Actual casting thickness is unknown.
- A 1.3 mm shell test follows the pocket, inlet and branch, allowing the plate face, thermostat and cross passage openings. Residual missing volume is 0.000118 mm³ against a 0.001 mm³ numerical threshold. Omitting the front land exposes 531.53 mm³. A deliberate 4 mm transverse shift of the probe hits the pan by 1,957.08 mm³ and the sleeve by 93.85 mm³. These tests do not establish fluid tightness.
- The six bolts and 18 seats, gasket footprint and wheel clearances remain tested. The pan installation run covered 369 positions. Seven service access restrictions remain documented in the previous pan study. The 1,924 mapped geometries in 22 assets have 2,174,714 triangles with usable UV area.
- Visible Blender inspection uses a separate scene with three timeline positions for the probe, Z −144 section and fitted local solids. The clipped display is for inspection only. EngineExterior.blend and EngineOil.blend contain the complete installed geometry.

The independent case review found zero contacts in 360 poses. Local and Site checkout tests passed. Chrome checks covered timing and cooler views at 1,350, 1,024 and 390 px, plus the full assembly at 1,350 and 390 px. Physical devices remain unverified.

## Rebuild

1. Start with the fitted model at b3a3c68 and its [water pump inputs](phase06-water-pump.md). Keep the original pre-outlet .work/pump06/water.json and .work/water06/water.json. They supply the unmodified pan and sleeve. Use the project Python environment with the scripts directory on PYTHONPATH.
2. Run python scripts/pump_outlet.py, then Blender 4.5 in background with --factory-startup --python-exit-code 1 --python blender/scripts/water.py -- --outlet. Apply chain_lands.export(p,p) to the staged .work/outlet06/new/ez36.glb. Check the two GLBs against the installed pair before copying the approved GLBs and blend files. Run node scripts/pack-engine.cjs to regenerate both halves of the lossless engine bundle.
3. Run scripts/check_water_pump.py before building the viewer. It writes the route and sampled pocket to dist/water-pump.json. The viewer reads that same report. Rerun the oil, wet passage, thermostat, water, engine, cooler, chain land, timing, case, crank, installed access, sump, pan installation, pan mount, accessory and material checks. Rerun engine_fit, engine_motion, check_support_sweep, check_atf and cooler_cuts. Use background Blender for check_crank.
4. Build and test with npm run build and npm test, then run test-timing.cjs, test-anatomy.cjs and test-cooler.cjs in Chrome. Repeat npm test on the Site checkout. Keep local inspection files and private references out of the release.

## Remaining evidence

The pump to bridge centerline, bore, casting stock and wall allowance remain estimates. Verify against a sectioned 3.6 L pan. Trace the actual separator, both head paths, block restrictions and the return pipe. No coolant flow, pressure, thermal, sealing or service validation. Keep the crank, mount, access and accessory watchlists open. Phase 07 stays locked.

Next in Phase 06, identify the separate water return pipe, jumper hose and two clamps in CO-02659 items 7–9. Register the two pipe supports and the port near the thermostat against the installed HVAC, ATF, exhaust, steering and cooler lines before changing geometry. Preserve the oil cooler circuit and verify both coolant probes again.
