# Phase 06 preview · Cooler mounting pad and oil ports

20 December 2026 · US February 2010 3.6R Limited · EZ36D

[Oil ports](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?oil=saddle&display=slice&slice=50#engine-oil) · [Three backing checks](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?oil=saddle&display=slice&slice=45#engine-oil) · [See inside](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?oil=saddle&display=ghost#engine-oil) · [Hose study](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?oil=hoses#engine-oil) · [Fit report](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/cooler-fit.json)

Closed the two 0.02002 mm splits and the missing wall at the RH cooler pad. A second 0.020 mm stand-off at the seal groove was corrected. The machined step now surrounds the filtered return without blocking the feed. The cooler sections show oil direction, coolant and all three old gap locations. Rerouted the hose studies clear of the timing cover, trimmed the two bands and separated all eight fins from the exchanger body.

## What to look at

Open **Oil system → Cooler saddle**. Select **Oil ports** to see a section through the connector at Y = −152 mm. The upper arrow points from the pump toward the cooler. The lower arrow points from the filter back into the engine. Amber represents the oil passages. Cyan identifies the separate coolant layers. The deep blue region is the cooler mounting pad. Teal shows the gallery wall. These are inspection colors. The installed engine uses the mapped finishes.

Select **Backing** to move 7 mm toward the nose. The three white points mark the original failures at Y = −159 and Z = −188, −184 and −181 mm. Each marker sits at the modeled pad split, X = −129 mm. The two presets show filled section faces from actual exported meshes. Other slider positions use live clipping. Choose **See inside**, **Paths only**, **Uncut** or orbit and select a part to inspect it. The hose view crops the transverse pipe after the first bend.

## Reference boundaries

[LU-02384 and LU-02562](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=287) show the cooler stack and underside connections. [LU-02508](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=274) separates the connector, cooler, seal, elbow, clips and water pipe. [ME-04263](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=164) shows the two brackets on the chain cover. [Subaru 104-H6 photo 209](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=70) shows the exposed RH pad with the offset passage and a black elbow aft of it. [Upper pan 11120AA080](https://www.subarupartsdeal.com/parts/subaru-oil-pan-complete-upper~11120aa080.html) is a catalogue comparison. The internal section is reconstructed.

The close-up of 209 shows the engine inverted, with the bores below the pan in the photograph. The smaller hole is below the central return in that image and above it in installed coordinates. The casting continues around the cooler seat. The drawing shows the seal between the exchanger and the pan, not between two independent metal parts at the inner split. The blue pad and gray pan remain separately selectable regions of one casting.

The earlier [cooler and relief study](phase06-relief.md) identifies 21311AA140 and 21317AA070 as comparison parts. The existing 60 × 66 × 5 mm seal is a cross-reference model. No measured compression, production groove depth or actual bore diameters are asserted.

## Installed checks

The 8,362-part registered model passed 26 backing sections, both continuous passage checks and the pump shaft opening test. Both ring lips and the opposite face have support in the model. The minimum pad-to-cover gap is only 0.077 mm. The two hose gaps are 2.340 and 0.705 mm. Both 3,640-position coupled sweeps, 721 timing positions, the 360-angle case test, 4,326 crank samples, material audit and 390, 1024 and 1350 px Chrome checks passed.

The pad previously ended at X = −129.00002 mm while the saddle cutter stopped at −128.98 mm. At Z = −181 mm the original taper did not even meet the pad. The reworked wall adds a local backing with underside draft and a shared cut plane. A step behind the connector leads to the smaller return passage. The front relief protects the seal track behind the chain cover. The cooler groove floor now sits at X = −164 mm and meets both nominal lips.

| Test in exported meshes | Result |
|---|---|
| Three original rays | All three reach backing at the end of the pad. Absolute differences below 0.0001 mm |
| Inboard projection | 2,950.844 mm² tested beyond the front return and above the lower land. Less than 0.001 mm² unsupported at each of 26 sections between X = −128.999 and −123 mm |
| Pump feed | 3.4 mm radius probe clear for 36 mm. Continuous surrounding band from 3.7 to 6.8 mm radius |
| Filter return | 3.9 mm radius probe clear for 36 mm. Continuous band from 6.5 to 7.23 mm radius |
| Displaced controls | A 1 mm shift intersects the gallery by 33.69 and 42.08 mm³ respectively |
| Pump shaft | An 18.4 mm radius probe passes the opening. The displaced probe strikes the return. Shaft, pin and coupling tested separately |
| Two lips and opposite seat | 178.466 and 593.337 mm² of projected contact. No missing area above 0.001 mm². Largest axial gap below 0.0001 mm |
| Front seal | About 0.000114 mm² of projected residual at float precision. All six designed openings preserved |
| Lower pressing | All 369 positions clear with the same 2.409 mm pump minimum |
| Upper mounting sites | Seven straight approaches still blocked at 3, 5, 7, 9, 10, 11 and 12 |
| Coupled wheel clearances | Minimum 94.355 mm about the crank axis and 84.7503 mm about the estimated support axis |
| Material audit | 1,892 mapped geometries and 1,943,104 triangles. A sliver at the fillet needed local UV axes. Rechecked with identical triangle positions |

These tests check the static model and sampled motions. The 0.07722 mm minimum between the pad and chain cover is too small to call verified on the actual vehicle. No seal preload, surface finish, thermal growth, pressure loss or deflection is modeled.

## Intersections and remaining work

| Pair | Prior intersection mm³ | Revised mm³ |
|---|---:|---:|
| Pad and timing cover | 1,793.96 | 0 |
| Pad and chain seal | 52.28 | 0 |
| Short hose and pad | 1,812.13 | 0 |
| Short hose and cover | 938.53 | 0 |
| Long hose and cover | 968.23 | 0 |
| Second clip and cover | 157.49 | 0 |
| Long hose and crossover | 41.59 | 0.00014 |
| Eight fins and body combined | 871.87 | 0.00725 |

The eight fins are partitioned against the exchanger. Two interrupted fins each have two separately supported arcs around the necks. Both arms of every cut fin touch the cooler body. The two estimated tubes meet their modeled necks and the clamps sit on straight runs. The diagram does not provide bend radii or dimensions. The two current modeled hose names should not be used to infer coolant flow direction.

The tight pad-to-cover gap needs physical confirmation. The new hose study retains provisional end assignments. LU-02562 and photo 209 suggest a short aft elbow and a forward crossover connection. The water stub ends inside the pad. Crossover supports and LH thermostat parts still overlap. Do not use these routes for service. Seal compression, internal dimensions, pressure performance, physical access, device tests and expert review remain open. Keep the Phase 03 watchlist.

For the next pass compare the enlarged LU-02562 underside view and the two clamps around elbow 5 on LU-02508 against 209. The black fitting just aft of the cooler in 209 is a stronger position clue than routing to the nearest available metal. Verify whether the cooler neck assignments should swap and where the water pipe changes to rubber. The current short hose doubles back to a provisional front stub. The long run wraps beneath the cooler to an abbreviated rigid pipe. These paths clear the model but still need that comparison.

The untouched crossover has approximately 381.5 mm³ of interference with the LH cover and 731.5 mm³ at the thermostat seat. The two pipe clamps, feet, thermostat housing and ears also share volume. Classify cast joins versus separate parts before trimming. Revisit the two attachment points in ME-04263 and the water neck in ME-04496. The seven upper pan access findings remain in the repair prerequisite list.

## Reproduction

1. Preserve the [lower pan workflow](phase06-sump.md). Use the pre-saddle exterior and oil exports from 314cb82 in `.work/saddle06/old` and the unrounded upstream casting data in `.work/sump06/sump.json`. Run `python scripts/saddle.py` with the project motion libraries on the Python path.
2. Apply the fourteen solids in background Blender 4.5 using `blender/scripts/saddle.py`. Run `chain_lands.export(p,p)` on the staged `.work/saddle06/new/ez36.glb`. Compare all 1,193 exterior IDs, the modified faces and the derived upper pan return before promoting the authored EngineExterior scene and GLB together. Repack via `node scripts/pack-engine.cjs`.
3. Run check_sump before check_cooler. Regenerate cooler_cuts. Run check_engine, audit_materials, check_chain_lands, check_pan_install, check_pan_mounts, check_oil, check_wet_fit, check_case_windows, check_installed_access, check_timing_fit, check_engine_case, engine_fit, engine_motion and check_support_sweep. Run check_crank in Blender. Keep all other work in the live session intact.
4. Build the viewer, run the project tests and `scripts/test-cooler.cjs`. Check all three widths and the existing Site checkout. Preserve the private audience. The visible Blender inspection has 21 meshes in frame 1 including passage volumes, 15 in frame 2 with those volumes hidden and 19 in the frame 3 hose study.

Next in Phase 06, reconcile both cooler hose ends with the enlarged underside view LU-02562, exploded LU-02508 and photo 209. Trace each connection from the exchanger to the actual water pipe and jacket. Resolve the crossover, its two brackets, LH thermostat seat, lower neck and cover intersections. Preserve the RH saddle, port gauges and O-ring contact checks. Read documentation/phase06-cooler-pad.md before regenerating. Phase 07 remains gated.
