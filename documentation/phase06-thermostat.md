# Phase 06 preview · EZ36D thermostat and pump interface

[Cold valve](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?oil=thermostat&display=slice&slice=50&lift=0#engine-oil) · [Half travel](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?oil=thermostat&display=slice&slice=50&lift=4.5#engine-oil) · [Minimum full lift](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?oil=thermostat&display=slice&slice=50&lift=9#engine-oil) · [See inside](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?oil=thermostat&display=ghost&lift=9#engine-oil) · [Travel checks](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/thermostat-fit.json)

## Try the section

The old thermostat looked seated but its 8 mm cage opening blocked the 12 mm capsule as soon as the valve moved. Rebuilt the guide, capsule and spindle in the installed engine. In Oil system → Thermostat, drag the lift control or switch between Cold and 95 °C min. The spring, poppet, capsule and section faces move together.

The blue valve leaves its seat as the orange capsule slides inward on the fixed yellow spindle. The upper yellow jiggle pin stays up. The preset at 50% has moving cut faces. Other section positions use live clipping. **Uncut** restores the outside of the assembly and **See inside** reveals the moving hardware. The slider sets lift in quarter millimetres. It does not predict lift from temperature.

## Evidence and limits

[Subaru CO(H6DO)-15 and 16](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=259) show the upper jiggle pin, the 80–84 °C start band and a minimum lift of 9 mm at 95 °C. [CO-02659 and CO-02609](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=247) distinguish the pump seal, return pipe, thermostat and upper heater connections. The [2010 36D parts catalogue](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/water_pump.html) identifies 21200AA170 and the 21210AA080 gasket set. [Thermostat photos](https://www.subarupartsdeal.com/parts/subaru-thermo-assembly~21200aa170.html) show the stepped capsule and cage. [Subaru bulletin 09-83-21R, pages 1 and 3](https://static.nhtsa.gov/odi/tsbs/2022/MC-10209924-0001.pdf) identifies the revised pump 21110AA511 and gasket 21114AA100 and shows the grooved face and impeller. The bulletin does not establish which pump is on Jesse’s car.

Checked 37 lift positions against 33 installed candidate pairs. Both spring seats stayed engaged. At 9 mm lift the modeled spindle still engages by 6 mm. A 2.7 mm gauge stops at the cold poppet and clears its edge at full test lift. Both 3,640-pose coupled wheel sweeps and the 50-position ATF check passed without new contacts. Rechecked 8,404 installed parts, 42 static water joints, five port gauges, 369 upper pan positions, timing, bearings, crank, valve motion and 1,966,748 textured triangles. Chrome tests passed at 390, 1024 and 1350 pixels.

The cold export has 1,209 exterior parts. Only the spring cage, wax capsule and spindle changed geometry. The 13.3 mm cage bore, 12 mm body, 8.8 mm nose, 4.6 mm blind pocket and 4.4 mm pin are working estimates in the model. Two accidental cold contacts were removed, bringing the exterior count to 2,227 candidate pairs. The spindle now runs inside the capsule. The cage supports the spring clear of the moving body.

- The 37 snapshots use actual installed triangles. The three travelling meshes were checked against their swept bounds and neighbours. Cross sections and the viewer share the same fractional-turn calculation. The spring uses the original five-turn helix, with a diminishing pitch and bounded end travel. The smallest axial gap between wire bands was 0.594 mm. The model omits load, spring stresses, the internal wax diaphragm and elastic deformation of seals.
- Restoring the old cage web at 9 mm gave 125.50 mm³ of overlap. A 0.5 mm lateral shift of the spindle gave 9.50 mm³. The viewer regression measures both spring contacts and stem engagement from the packed engine while scrubbing forward and backward and compares every original vertex on return.
- Wheel clearance minima on the two roll axes were 94.355 and 84.750 mm. The existing two flagged crank-axis mount cases remain open. The 50 ATF checks retained the 2.196 mm bracket gap. Wheel and engine sweeps use the cold exterior. Valve travel is separately sampled inside the rigid housing. These are geometric checks, independent of thermal expansion and coolant pressure.
- The upper pan access study still flags positions 3, 5, 7 and 9–12. Keep the removal dependencies in the checklist. The collision-free valve stroke provides no evidence that the housing is watertight or that the pump has a working coolant path.

## Pump interface

The 2.7 mm diameter bent gauge reaches the inboard side of the open poppet. It stops at the poppet when closed. It tests only the primary inlet path. It does not measure flow or prove a perfect cold seal.

A separate trial route from inside the chamber to the spindle encounters the rear web at X 120–123 mm, upper pan wall and chain land. The 15, 20 and 25 mm radius surveys around the installed spindle test packaging only. Even the smallest crosses the wall and land. The largest also intersects the thermostat boss. None of those sizes is a factory impeller dimension. Do not subtract a cylinder through the pan. Reconstruct a closed shoulder and water pocket and verify separation from the oil cavity before opening the route. CO-02659 items 7–9 must be traced separately from the short hose on the cooler crossover.

The valve geometry is estimated. A probe still meets a 3 mm blind wall behind the thermostat. The pump body, water passage and return pipe require a separate fit check. Verify actual lift, pin engagement, spring and cage sizes on a loose part. Keep the seven upper pan access restrictions, cooler pad clearance, mount motion, hose uncertainty, crankshaft measurements, physical device testing and expert review open. Phase 07 stays locked.

Next in Phase 06, use CO-02659, the pump mounting view and Subaru bulletin 09-83-21R to build and check the pump, seal groove and isolated water chamber around the existing driven spindle. Preserve the oil pan and chain cover sealing surfaces. Trace the separate return pipe and hose against the installed engine and chassis.

## Reproduction

1. Run `python scripts/water.py --thermostat` then run Blender 4.5 in background with `--factory-startup --python-exit-code 1 --python blender/scripts/water.py -- --thermostat`. This stages the three meshes in `.work/thermo06/new`. Preserve the rest of the exterior and separate oil model.
2. Run `chain_lands.export(p,p)` on the staged ez36.glb, compare the new and previous assemblies, copy the validated EngineExterior.blend and GLB to their normal locations and run `node scripts/pack-engine.cjs`.
3. Regenerate sections with `scripts/cooler_cuts.py`. Run `scripts/check_thermostat.py`, `scripts/check_water.py` and the engine, wet circuit, pan, installed access, timing, cooler, material and crank checks. Recompute both coupled sweeps with `scripts/engine_motion.py` and `scripts/check_support_sweep.py`. Run `npm run build`, `npm test` and `node scripts/test-cooler.cjs`. Inspect the two section poses in a new visible Blender scene.
