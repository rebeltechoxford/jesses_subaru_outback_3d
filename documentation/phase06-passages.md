# Inside the EZ36D castings

19 December 2026 · Phase 06 engineering preview

[Oil and coolant](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/#engine-passages) · [Cylinder jackets](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?circuit=coolant&walls=liners#engine-passages) · [Oil feeds inside the engine](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?circuit=pressure&walls=ghost#engine-passages) · [Evidence](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/passages.html)

![Colored inspection volumes in the common crank frame](../screenshots/passages-all-1350.png)

## Scope and controls

Select Full model → Engine → Oil & coolant. Choose an individual circuit or all three, then use the surrounding parts menu and Slice. Uncut restores full depth and the passages-only layout. Blue shows coolant, amber shows the pressurized feed and red shows the two independent gravity returns. The colored fills are the shapes of the cavities. Full model contains the actual cuts and excludes display volumes from the physical part count. There are still 2,713 engine parts and 6,564 vehicle parts.

The two crankcase halves, deck faces, head gaskets and heads share aligned openings. The separate section model uses the same crankcase halves and decks. The existing upper water gallery has a bored receiver. The engine crank origin and front accessory, pump, rear mating plane and head positions are unchanged.

## Reference limits

- Subaru’s [parallel flow diagram, figure 232](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=80) establishes simultaneous block and head cooling on the 3.6. The [pump and split-case photos](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=74) and [CO(H6DO)-3](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=247) locate the pump and water plumbing. The reconstruction splits the lower feed between the banks, surrounds each group of three liners with connected jacket cavities and uses separate head passages before collection. The distinction between jacket and head feed is important. A serial head-only return would misrepresent the diagram.
- [Photos 182–187](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=62) show front cap screens, cam ports and oil control valves. [Photos 234–238](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=81) show the pump. [LU(H6DO)-3](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=274) shows upper pan, cooler and filter hardware. [Photo 210](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=71) identifies the block-to-pan sealing interface. These sources support component relationships. They do not dimension the internal galleries or specify the modeled branch positions.
- Model coordinates are crank-local millimetres. The layout uses provisional 50.55–53.85 mm jacket radii, a gallery below the crank and an offset around each main bolt. The rear feed narrows to a 0.86 mm bore to pass through the trial 13 mm saddle. This is a particularly weak assumption. The nominal material between the feed and the bolt bore is only about 0.15 mm. Do not infer durability, oil delivery or service feasibility. Measure the bolt, bearing, feed and surrounding casting together. The two drains are also estimated.
- The study ends at the block, head and bearing interfaces. A colored fill ends at an opening. There is no complete sealed loop through the upper pan, thermostat, cooler, oil filter, crankpins, cam caps or AVCS spool internals. The ten seal positions in the training reference are separate from the 34 modeled openings across all casting boundaries. No pump delivery, pressure loss, gas entrainment, thermal behavior or sealing performance has been validated.

## Inspection history

1. The first pressure feed crossed main bolt holes, the front coolant crossover leaked into a crank bay and a return met a pressure branch. Moving the crossover inside the front web, offsetting the bearing feeds and revising the head paths separated all three circuits. The geometry check measures material outside the original castings and classifies its endpoints.
2. Tiny faces at the bearing exits failed the UV test. Extending the cutters past the saddle surface removed the slivers. Display shapes stop at the actual saddle and stepped cam recess faces.
3. A separate check of the fluid volumes against the assembled engine found ten contacts. The upper water receiver was solid. The rear crossover and returns touched the rear bellhousing, fastener seats, ribs and pan flange. A second pass left the LH rear jacket against the front lip of the bellhousing. The trial flange now projects 4 mm forward of its center instead of 10 mm. Its rear mating face is unchanged. Confirm that depth before accepting the model.

## Checked results

- [Volume check](../dist/passage-report.json) and [port table](../dist/passage-ports.csv) show one connected coolant region, one pressure gallery and two drains. The coolant has two block interfaces. The pressure network has one inlet, seven saddle exits, sixteen cam feeds and four control feeds. Each drain has two ends. The table lists cutter exit centers, not sealing dimensions.
- All three pairwise intersections of the cutting volumes measured zero. The summed difference between intended volume removal and exported solids is −3.092 mm³ across about 500,618 mm³. The residual overlap from tessellation totals less than 0.8 mm³. No exported fill had a surface contact with the other 2,705 engine objects at crank zero. This is a mesh test, not a leak test.
- Material audit covers 18 GLBs, 186 slots, 144 images, 1,731 mapped geometries and 1,195,414 mapped triangles. Display fills use individual metallic and roughness factors. No new material treatment was assumed for the actual castings.
- The visible Blender scene named BR | Phase 06 verified passage fit contains the display volumes and six liners. Reveal the case halves and deck objects for context. The previous study scene is a historical layout.

The final [engine movement sweep](../dist/engine-motion.json) covered 520 neutral and 3,640 coupled moving-corner poses at fixed crank zero. The moving corners stayed clear, with a 94.355 mm minimum in the roll sweep. The 42 translation sensitivity checks retained the 1 mm minimum ABS gap. Mount ears at ±2° and ±3°, alternate-axis intake and coil contacts and the +3° downward shift coil flag remain unresolved. Crank-to-case motion passed 360 positions, the installed timing sweep passed 721 samples and the valve check retained a modeled 0.591 mm intake-to-piston plane gap. Recheck this on physical components.

Build, npm tests and Chrome checks cover the passage, timing and engine viewers at 1350, 390 and 1024 px. The full model browser checks cover 1350 and 390 px. The physical headset and iOS hardware are untested.

## Rebuild

Use the [Phase 06 valve environment](phase06-valves.md) with manifold3d 4.0.0, trimesh, numpy, scipy, python-fcl and Blender 4.5. Run from the repository root. Use disposable background Blender scenes. Keep a known-good exterior available for the case material library.

1. Regenerate the original uncut exterior with blender/scripts/ez36_case.py followed by blender/scripts/ez36.py, each with the Blender arguments `-- --uncut` after the Python script. Keep the existing valve layout and timing data. Copy dist/assets/ez36.glb to .work/station06/unported.glb. For this release the source is the original GLB from Git commit bee0cc7.
2. Run scripts/passages.py to create the working solids. Rerun the two Blender generators without the uncut flag. Package .work/ez36-source.blend with blender/scripts/package_engine.py.
3. Run scripts/check_passages.py, blender/scripts/ez36_passages.py in Blender, then scripts/check_wet_fit.py. Audit the final GLBs with scripts/audit_materials.py. These tests check volume accounting, connected regions, openings, casting consistency, mesh quality and contacts against the rest of the engine.
4. Rerun check_engine.py, engine_fit.py, engine_roll.py, engine_motion.py, engine_mounts.py, check_timing.py, check_timing_fit.py, check_engine_case.py and check_valves.py in scripts. Build after generating the reports. Run npm run build, npm test and Node scripts/test-passages.cjs, test-engine.cjs, test-anatomy.cjs and test-timing.cjs.
