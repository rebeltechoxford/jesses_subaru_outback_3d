# Phase 06 · Piston and connecting rod removal study

20 December 2026 · US 2010 Outback 3.6R Limited · Engineering preview

[Start with #1](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=extract&cylinder=1#engine-crank) · [Pin separation](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=extract&cylinder=1&sample=130#engine-crank) · [Closest liner gap](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=extract&cylinder=1&scope=gap#engine-crank) · [Reposition #4](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=extract&cylinder=4&scope=pair#engine-crank) · [Pair 2/5](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=extract&cylinder=2&scope=pair#engine-crank) · [Pair 3/6](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=extract&cylinder=3&scope=block#engine-crank) · [Path data](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/extraction.json)

## What the viewer shows

The removal viewer follows the modeled pairs 1/4, 2/5 and 3/6. Play a path, drag the slider or jump to a stage. Follow rod shows the changing distance to the liner. Liner gap marks the two nearest surface points. The moving assembly keeps its rod-side bearing, wrist pin and clips. Each study starts with both caps, their bearing halves and bolts already off.

The six views are **Bore section**, **Follow rod**, **Liner gap**, **Bare assembly**, **Pair & shaft** and **Whole block**. Open Liner gap for a section through the closest modeled approach, then choose Track to follow that rod. The two orange dots mark the surface points. The crankpin is orange in the wider views. Click the exposed parts in the section to identify them. At the end of a path, Next switches to the next cylinder in the manual's order. A move between pairs starts a new inspection with the next two caps already removed.

The assembly contains 14 piston parts and five rod parts. The cap, two fasteners and cap-side bearing half are absent on both current cylinders. Later pairs retain their hardware. The second assembly in the current pair stays with its crankpin under assumed external support until its turn. The next inspection starts at the preceding shaft angle within a pair. The section camera isolates the chosen station. Whole block shows the rest of the modeled mechanism and a transparent block. Panning and orbiting the inspection do not change the analysis datum.

## Evidence

[Subaru ME-98](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=206) identifies the three pairs. [ME-99](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=207) and [ME-100](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=208) distinguish separating the crankpin from pushing the piston assembly outward. [104-H6 photos 210–212](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=71) show the block underside and assembled rod, while [213–216](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=72) show the cap split and tool access. These establish relationships and order. The motion coordinates are inferred.

The relevant marks are ME-03421 through ME-03424 for the supported engine, lower face and paired cap access, ME-03425 and ME-03426 for cylinder 1 and ME-03427 and ME-03428 for cylinder 4. The drawings distinguish the initial crankpin release from travel through the cylinder. The photos show the geometry of the split faces, the asymmetric rod and the piston on its wrist pin. The second and third pairs repeat the illustrated relationship. The visible front marks and the supported engine orientation are separate issues. This viewer uses engine coordinates with +X toward LH, +Y aft and +Z up, and does not calculate weight, support load or operator reach.

[Rod and cap geometry](phase06-rods.md), [underside openings](phase06-bays.md), [piston and ring sections](phase06-pistons.md), [rod practice](phase06-rod-tray.md) and [crank lift](phase06-lift.md) supply the related models. The study leaves the installed meshes unchanged. The source photos and manual are linked as evidence.

## Modeled path

The main datum is the crank axis. Each row below gives model crank rotation relative to the existing cylinder 1 datum, modulo 360°. These are illustrative poses for inspecting the digital model. No tool settings or service angles follow from this table.

| Cylinder in sequence | Bank | Reposition samples | Start of separation | End of separation | Total samples |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | RH | 0 | 280.49° | 230° | 578 |
| 4 | LH | 180 | 319.51° | 10° | 758 |
| 2 | LH | 0 | 79.51° | 130° | 578 |
| 5 | RH | 180 | 40.49° | 350° | 758 |
| 3 | RH | 0 | 160.49° | 110° | 578 |
| 6 | LH | 180 | 199.51° | 250° | 758 |

- The first cylinder of each pair picks up the existing midstroke tool pose. For the second, samples −180 to −1 trace the supported assembly back to a corresponding midstroke pose. The crankshaft remains common to the other installed rods.
- Samples 0–130 increase modeled separation along the estimated split normal in 0.5 mm increments as the crank turns. The solver holds the wrist on the bore axis and conserves rod length. The 45.5 mm throw, estimated 125 mm rod and estimated 17.5° split angle determine the path. A 65 mm separation and a bank-relative 130° end angle are modeling choices.
- Samples 131–170 straighten the rod about the wrist with the wide shoulders still inboard. Narrow portions of the shank can already occupy the bore. At 170, wrist distance from the crank axis reaches 171.5 mm.
- Samples 171–577 move the centered assembly in 0.5 mm increments to a wrist distance of 375 mm. At the illustrative endpoint the trailing rod edge lies 35.88 mm beyond the 202 mm deck. That final distance is chosen display travel, independent of the liner gap.
- Every ring retains its installed diameter. No opening of the rings, oil film, friction, bearing deformation, impact or gravity is simulated. Moving the slider backward reviews the same geometric samples. Independent insertion with a guide has separate constraints.

## What was checked

Across 4,008 sampled poses, the active assemblies cleared the crank, neighboring parts, two versions of the block and 45 case hardware pieces. The smallest modeled rod-to-liner distance was 2.70 mm. All 12 deliberately misaligned poses produced contact. Both 3,640-pose vehicle sweeps returned zero wheel-group contacts. The fixed-structure mount limits remain open. Chrome checked six views at 390, 1024 and 1350 px and confirmed that switching from crank lift restores the shaft position.

The numerical checks use the exported triangles from the engine, the section asset and the internals. For each moving piston and rod, they include the 12 installed castings, inserts, liners and decks, 45 case joint components, the corresponding 12 inspection meshes, crank, main shells, neighboring assemblies still present, and the piston-to-rod interface. The collision check covers the active assembly at each sampled pose. No continuous clearance guarantee follows between the samples.

The nearest modeled big-end shoulder occurs first at sample 227 on all six paths. At that pose the wrist is 200 mm from the crank axis. For #1, the facing surfaces lie at approximately 43.306 and 46.005 mm above the axis. The triangle distance ranges from 2.69956 to 2.69957 mm across the six bores. The conservative radial bound of 2.6938 mm uses a 46 mm circular bore and the rod's maximum transverse radius after centering. Facets account for the small difference. **This is the rod-to-liner gap during removal.** It does not describe piston-to-wall clearance or a wear limit.

The negative controls force a 5 mm straight displacement on a seated crankpin and a 6° inclination inside a liner for each cylinder. The expected pin and liner respectively reported contact in all cases. Two cuts per station yield 36 filled section faces. Each triangulated area is checked against the sliced solid. The gap close-up hides the back wall so its projection cannot fill the space between the two markers.

The crank-axis and support-axis vehicle sweeps reached 94.355 and 84.7503 mm minimum distances to the sampled wheel groups. The separate fixed-structure tests still flag the clevis at ±2.247° about the crank, the brake pipe at −2.9039° and the motor bridge at +1.451° about the support line. Carry those results into the mount review. No physical operating limits were inferred.

## Viewer and release checks

- The JavaScript tests independently reconstruct all 4,008 positions and check rod length, wrist axis, pin engagement before separation, frame continuity, cap membership, clearance endpoints, and the transitions within each pair.
- Desktop Chrome tested the six views, 24 key positions, playback, pause, replay, switching cylinders, recovering from bad links, selecting an exposed piston through the cut block and returning from a lifted shaft. A cropped mobile-width comparison checked the restored shaft after a 120 mm lift. Mobile sizes here are emulations. Physical device testing remains open.
- The engine, firing order and piston viewers were regression tested. Blender has a separate 65-mesh scene for the 1/4 pair at sample 227. No working scene was overwritten.
- The Sites checkout exposed differences in CSV line endings and the packaged engine. Milestone tests accept LF or CRLF, verify the lossless engine bundle and compare the raw export whenever present. Two prior interference reports remain test fixtures in the Site source, outside the viewer directory.

### Reproduction

Use the existing Python geometry environment and the current installed assets from the repository root.

```text
python -B scripts/check_piston_paths.py
python -B scripts/extraction_sections.py
python -B scripts/engine_motion.py
python -B scripts/check_support_sweep.py
python -B scripts/check_mount_limits.py
npm run build
npm test
node scripts/test-extraction.cjs
node scripts/test-pistons.cjs
node scripts/test-engine.cjs
```

See [sampled motion and distances](../dist/extraction.json), [cut faces](../dist/extraction-sections.json), [acceptance criteria](crankshaft-roadmap.md) and [Phase 16](phase16.md).

Phase 16 needs measured rod and liner profiles, pin release angles, tool paths, ring behavior, gravity and support checks. Six straight E12 approaches remain blocked in the paired poses. The modeled path assumes support and a stripped block. Real removal and reassembly require independent service review. Keep the Phase 03 watchlist, mount travel and M7 thrust location open.

Next in Phase 06, examine independent piston installation using [ME-105–106](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=213), the 398744300 piston guide and technician photographs. Compare the front marks, ring entry and clearance from the exposed crankpin. Keep the installed ring diameters and the loose ring state distinct. Do not infer safe installation by reversing this preview.
