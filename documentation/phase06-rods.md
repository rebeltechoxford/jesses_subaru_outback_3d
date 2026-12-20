# Phase 06 · Connecting rod and socket inspection

**20 December 2026 · Inspection preview**

[Fitted rod](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=p1&bearing=rod#engine-crank) · [Separate the cap](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=p1&bearing=cap#engine-crank) · [E12 paths](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?journal=p4&bearing=tools#engine-crank) · [Tool results](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/rod-fit.json)

Rebuilt the six big ends with inclined cap seams, recessed shanks, bolt seats and bores. The twelve external E12 heads replace round placeholders. Each cap and both bolt positions now have separate observation fields. The installed engine and inspection views share the same asset.

Under Crank and pistons → Inspect journals, choose a pin. Rod shows the assembled joint. Cap split offsets its cap and matching shell 47 mm, and the two bolts 89 mm. Tap either bolt to identify it. These are display offsets, without any simulated release of the rod from the engine. E12 paths locks the model to a study pose. Amber represents the socket travel envelope. The red dots show where the two tool centerlines first cross the case.

Record retains the previous 113 fields and adds 18 optional position checks for a total of 131. A and B identify the negative and positive transverse offsets in the inclined local frame, respectively. They are viewer labels. The front of the engine is towards negative vehicle Y. The export maps each recorded position to its original 3D occurrence. Browser-only storage, unknown values, JSON export and the absence of a service decision carry over from the [journal preview](phase06-journals.md).

## Evidence

- [Subaru ME-98](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=206), [ME-99](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=207) and [ME-100](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=208) connect the two E12 fasteners per cap, the cylinder and front marks, and the three inspection groups 1/4, 2/5 and 3/6. [ME-106](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=214) illustrates the inclined axes in ME-03437. Reassembly has its own sequence.
- [Subaru 104-H6 photos 210–212](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=71) show the bottom openings and beam section. [Photos 213–216](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=72) show the fractured mating faces, external drive and extension through the underside.
- The [2010 36D parts diagram and list](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/piston_crankshaft.html) identifies twelve 12109AA070 bolts. [12100AA480 product photos](https://subarak.pl/en/engine-block/1842-connectiong-rod-assy-for-subaru-with-h6-36-engine-12100aa480.html) show the bosses, taper and recess. These identify form and application, without specifying thread or bolt length.
- [HAZET 880-E12](https://www.hazet.de/en/products/hand-tools/nut-driver/socket/product/ean-4000896039197) supplies the socket length and both end diameters. Its transition and internal engagement are approximated.

## Geometry decisions

The earlier seated bolts occupied solid material. The old sweep grouped every rod with its own cap and screws as one moving body, which hid the interference. A separate solid-volume test on the previous exported asset found six interfering pairs per rod. Four involved shanks passing through uncut bosses. The other two were the rod beam penetrating the two round ends.

[The new solids](../scripts/rod_layout.py) preserve the 125 mm estimated center length and existing crankpin, wrist, piston and shell identities. The fitted model uses 67.2 mm bolt spacing, 13.5 mm from the fracture plane to the head seat and a nominal 7.9 mm shank. The cap has a through bore and the rod has a blind, unthreaded bore representing the thread envelope. Profile, seating depth, flange and thread dimensions are estimates. The six lobes are a visual approximation. The real fracture is unique to each pair. The model represents it by a common plane and retains the cap's cylinder association.

For scale, photo 3936 at 800 px has approximate eye centers (231,378) and (647,489), giving a projected rod slope near 15°. The upper boss edge from about (130,243) to (260,236) slopes roughly −3°. The lower boss is closer to horizontal. A 17.5° working inclination fits this range. The sign reverses between banks in the rotating rod frame so both sets of heads face the sump. Perspective, oblique surfaces and the unseen machining axes preclude an exact value.

## What failed

All twelve straight E12 paths cross the estimated case. Nine socket envelopes clear when seated. The other three intersect before any extension is added. Subaru shows access from below, but the current casting closes the underside of the crank bays. The 17.5° inclination, bolt dimensions, opening profiles and loaded clearances remain unverified. Do not use the preview as a repair procedure.

The [access audit](../scripts/check_rods.py) used the 167 internals and ten case parts with pan and heads off. It tested all six rods in place. For each pair it places the first piston halfway through its travel on the lower crank arc. It applies the same pose to its partner as a hypothesis. A 28 mm socket with 14.9 and 17 mm outer diameters changes size at an assumed 10 mm. The path test sweeps that volume outward 210 mm. It excludes the engaged bolt. The extension is represented by the swept outside diameter. No hand, ratchet, flex, load, thread motion or extraction test is implied.

| Pair | Study angle | Socket already intersecting at rest | Straight access |
| --- | ---: | --- | --- |
| 1 and 4 | 280.4863° | 1B | 0 of 4 |
| 2 and 5 | 79.5137° | 2A | 0 of 4 |
| 3 and 6 | 160.4863° | 3B | 0 of 4 |

Of 4,320 one-degree bolt poses, 1,632 directed the far end below Z = −125 mm in the crank frame. No candidate passed the full path test. In 24 independent seated and approach comparisons at the three study angles, the installed engine and cutaway castings agreed on the obstructing sides. First centerline hits occur about 18.28, 49.73, 74.95 or 105.23 mm from the socket face. These distances are distinct from the first outer-surface contact. Some hit the floor at Z = −92 mm. Others reach a chamfer or the side wall near |X| = 86 mm.

The [case generator](../blender/scripts/ez36_case.py) stops its bay pockets at −92 mm above the −106 mm lower flange. Photo 210 visibly contradicts this continuous floor. A floor cut alone would leave the side hits. Reconstruct the windows and inspect boss and extension geometry before relying on the approach. The real engine is serviceable through openings that the preview currently lacks.

## Validation

Removed 36 positive-volume overlaps inside the six rod assemblies. All 216 same-rod pairs were below the 0.001 mm³ reporting threshold. The 360-position rod and installed case checks, 4,326 kinematic samples, 180 inter-body frames, timing, oil and valve checks passed. Both 3,640-position coupled wheel sweeps passed with the previous 94.355 and 84.7503 mm minima. Earlier mount and pipe contact limits remain open.

The independent volume test uses all nine parts of each rod. The 12 seats, through holes, local split planes and shell sides also pass the export checks. Timing ran over 721 angles. All 39 journal and shell identities remain aligned. The wheel sweep minima describe the closest running part, separate from the earlier crank-axis shell contacts near ±2.247° and support-axis contacts at −2.9039° and +1.451°. Rerunning the sweeps changed a few equally near point coordinates in the reports. The distances, part pairs and contact flags agree with the previous release.

A separate visible Blender scene imports the shipped asset and shows #1 with its matched shell, cap and both fasteners separated. Chrome at 1350 and 390 px checked seven views, all pin selections, access locking, direct links, persistence, position export and return to the case. The desktop test selected both bolts. Anatomy passed at both sizes. Engine regressions also passed at 1024 px. Physical iOS and Quest checks remain open.

## Reproduction

Use the existing motion Python environment and staged oil geometry. The prior asset at commit 0e6f2ca can be read separately with the audit function's verify flag set to false to reproduce the pre-fix pair count.

```
python -B scripts/rod_layout.py
blender -b --factory-startup --python-exit-code 1 --python blender/scripts/ez36_internals.py
python -B scripts/check_journals.py
python -B scripts/check_rods.py
blender -b --factory-startup --python-exit-code 1 --python scripts/check_crank.py
python -B scripts/check_engine_case.py
python -B scripts/check_timing_fit.py
python -B scripts/check_valves.py
python -B scripts/check_oil.py
python -B scripts/engine_motion.py
python -B scripts/engine_mounts.py
python -B scripts/check_mount_limits.py
python -B scripts/check_support_sweep.py
npm run build
npm test
node scripts/test-engine.cjs
node scripts/test-anatomy.cjs
node scripts/test-journals.cjs
```

Next, reconstruct the six underside openings from ME-03422–03424, ME-03437 and 104-H6 photos 210 and 215–216. Compare the casting and upper pan mating faces, ports and saddle widths before modifying both case exports. Check the side walls as well as the floor. Revisit E12 access only with new geometry or evidence, then trace the case bolts. Keep the mount brace parked for measurements.
