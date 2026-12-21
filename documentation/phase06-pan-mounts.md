# Phase 06 · Upper pan mounts and access

20 December 2026 · February 2010 US Outback 3.6R Limited · Engineering preview

[Bolt map](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=pan&pan=bolts&bolt=1&travel=45#engine-crank) · [Bolt travel](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=pan&pan=seat&bolt=1&travel=18.25#engine-crank) · [Rear well](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=pan&pan=seat&bolt=2&travel=45#engine-crank) · [Cooler interference](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=pan&pan=bolts&bolt=9&travel=45#engine-crank) · [Gasket](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=pan&pan=land&bolt=1&travel=0#engine-crank) · [Access report](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/pan-mounts.json)

The installed engine now has all twelve upper pan sites in ME-03440 order. Replaced the fourteen side stacks with hollow supports and socket bolts. Added matching case receivers, four rear access wells and a revised sealing path. In Crank install choose Upper pan, then Bolt map or Bolt detail. Select a site to see its access warning.

## Evidence and registration

The 2010 H6 [ME-03422 and ME-03438](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=214) show the block-mounted rings and the open-front sealant trace. [ME-03440](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=215) locates twelve mounting sites from below. [Subaru 104-H6 photo 209](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=70) shows the casting and [photo 210](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=71) shows the exposed block, six feeds, front transfers and perimeter supports. The drawing projections use estimated scale and registration. [LU-02508](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=274) shows the assembly. The [2010 Outback oil pan catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/oil_pan.html) lists twelve A40810 socket bolts, 800408100. An [earlier H6 listing for that part number](https://www.megazip.net/zapchasti-dlya-avtomobilej/subaru/legacy-2159/bpeb-6463/bpe-yuu-117091/oil-pan-1078412) gives 8 × 40 × 22. This is supporting evidence for the modeled size. Verify the actual bolts and drive size.

The former [14-site comparison](phase06-evidence/pan-pattern.csv) remains the baseline. The [registered comparison](phase06-evidence/pan-registered.csv) transfers the ME-03440 identifiers to the opposite face in ME-03438. RH appears on the left looking up at the pan with the nose at the top. Six feed centers provide five pitch intervals. The outline and feed-column alignments give different X coordinates. The distance from the adopted centers to the two projections ranges from 0.17 to 11.83 mm and 0.80 to 15.00 mm respectively. These are residuals between reconstructions, not tolerances on a production engine.

The eight perimeter extensions are part of the two case halves and the flange. Four rear sites have deeper wells and access through the lower land. The liquid gasket passes inboard of all four. Annuli from 4.6 to 7 mm radius at the adopted locations have full projected support on both faces, clear of the bead. The modeled gasket footprint is 3,707.771 mm². The two drawing registrations repeat the same support check at the chosen sites. They do not independently establish physical fit.

The first front RH ear blocked the moving pressure switch. Site 9 now lies at X −186, Y −168 mm in crank coordinates. Its narrower root keeps the existing pressure-switch path clear by a modeled 2.201 mm. The first rear wells also had a roughly 0.000015 mm skin at their exits because the original lower surface extended past its nominal plane. A longer cutter opened all four. The final browser test casts a ray upward to the socket of every fastener. The geometry check independently probes the rear openings over their full depth.

## Access and measurement limits

| ME-03440 sites | Installed model with a straight approach |
|---|---|
| 1, 2, 4, 6, 8 | No obstruction in the modeled envelope |
| 3 | Level switch fastener |
| 5 and 7 | RH and LH collectors |
| 9 | Oil cooler assembly and ATF supply |
| 10 and 12 | LH and RH exhaust pipes |
| 11 | Lower water neck and ATF return |

The viewer isolates a stripped study and reports installed obstructions from the separate full assembly test. The other bolts remain seated while one moves. The buttons follow figure numbers for inspection. No tightening, tool force, friction, service order or safe on-car removal is simulated.

The socket head and recess use estimated dimensions. The 40 mm under-head length follows the part-number comparison. The last 22 mm are a nominal smooth envelope. Modeled depths into the case are 11 mm in the four deep wells, 21 mm at site 9 and 17 mm elsewhere. None is an approved thread engagement. The straight probe has a 10 mm diameter. It stops short of the head, excluding actual key engagement and handle sweep. The rim and shank checks cover a 45 mm axial approach with no thread model.

All 2,172 sampled bolt positions cleared in the stripped model. Each of twelve off-axis controls failed as expected. The 8,361-part installed study found seven obstructed straight approaches. Ten O-ring paths, 369 pan positions, 480 groove probes and 4,326 crank samples passed. The 520-position fit run and both 3,640-position coupled sweeps reported zero wheel contacts. Coupled minimum gaps were 94.355 and 84.7503 mm. The build, both regression suites, Blender inspection and Chrome at 390, 1024 and 1350 px passed.

The crank-axis and support-axis sweeps retain earlier movement assumptions. The installed engine has 1,192 exterior meshes and 2,767 across the five principal engine files. The exterior connectivity check found zero detached parts, zero invalid solids and six expected exhaust face contacts. The port check excluded the ten casting comparison pieces and screened 2,757 other meshes. The oil check reported zero unintended overlaps across 218 candidate pairs. The material audit covered 1,891 mapped meshes and 1,896,312 triangles. The independent case check covered 360 poses and the timing check reached 720°. The firing sequence stayed 1–6–3–2–5–4. Phone and tablet checks used Chrome touch emulation.

The Blender scene **BR | EZ36 twelve upper pan bolts** has 65 inspection meshes and 2,172 keyed positions. The start, middle and end of every bolt stroke were checked in the scene. Frame 2,172 shows the seated pattern. The preceding upper pan scene remains as a historical comparison. The current exterior, case and oil source files and distributed models carry the new geometry.

## Reproduction

1. Retain or rebuild the base inputs from the earlier [groove study](phase06-pan-install.md), including the unmodified oil layout and rear joint solids. The exterior generator still produces the legacy precursor. Always apply this postprocess before shipping regenerated engine files.
2. Run `python scripts/pan_mounts.py` to generate the revised solids in the ignored working directory. Run Blender 4.5 in background with `blender/scripts/pan_mounts.py`. It takes the three source files in blender/systems and writes staged copies to .work/panbolt06/new. The original legacy stacks and prior generated mount meshes are removed from the staged exterior before rebuilding.
3. Using the project Python path, run `chain_lands.export(p,p)` with `p=Path('.work/panbolt06/new/ez36.glb')`. The nominal −118 mm plane is normalized before front return triangulation. Inspect the staged three GLBs, verify only intended IDs changed, then promote the three Blender sources and three GLBs together. Pack the engine with `node scripts/pack-engine.cjs`.
4. Run check_pan_install before check_pan_mounts, then check_pan_pattern. The checks use installed meshes and compare the case copy with the exterior. Both rigid envelopes and 181 positions on each of twelve actual bolt meshes are checked. Each 0.75 mm lateral shift must interfere with its receiver. The pan study retains all ten block-mounted seals and checks their floors. Run the case, engine, passage, oil, access, crank, timing, fit and coupled checks before the build and Site regression.
5. Run the viewer tests including `scripts/test-pan-install.cjs`. Test map orientation against the underside drawing. Check each rear socket visually, including after resize. The packaged engine must decompress byte for byte to the GLB.

## Outstanding work

Straight approaches to sites 3, 5, 7 and 9–12 meet the level switch hardware, exhaust, cooler, water neck or ATF lines with the engine installed. The largest projection discrepancy is 15 mm at site 9. Coordinates, seat depths, drive recesses, smooth shanks and a 10 mm tool envelope are estimates. The lower land overlaps the wall within the segmented casting. Sealing, thread engagement, physical access and expert review remain open. Phase 03 watchlist retained.

The current lower land and wall share about 35,713 mm³ within one casting represented by multiple meshes. The upper flange and wall also share about 2.05 mm³. This is separate from fastener clearance. Partition the cast pieces and recheck the mating seal, pan ribs, cooler pad and rear wells before evaluating oil containment. Keep the mount and thrust discrepancies, physical device checks, synchronization and complete reassembly review open. This preview cannot authorize service.

Next in Phase 06, inspect the lower sump joint against LU-02377 and ME-03441 on ME-108. Separate the modeled upper casting skins at the lower land and ribs, check for gaps, verify the stamped lip, drain, magnet and 13 lower fasteners, and test approach with the pickup in place. Preserve the upper pan rework when regenerating the engine. Read documentation/phase06-pan-mounts.md first. Keep Phase 07 gated on the full acceptance review.
