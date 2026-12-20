# Phase 06 · Main bearing shells and saddle pockets

20 December 2026 · 2010 US Outback 3.6R Limited · EZ36D · Inspection preview

[M7 saddle](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=shells#engine-crank) · [Plain M2](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=shells&main=2&bank=RH&roll=78.5#engine-crank) · [Locking lip](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=shells&main=7&bank=RH&surface=lip#engine-crank) · [M3 pressure feed](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=shells&main=3&bank=LH&surface=feed#engine-crank) · [Shell checks](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/main-shells.json)

Open Crank and pistons → Main shells to select a bearing half by bank and station. See it in its saddle, inspect both faces, zoom in on the locking lip or trace an oil opening. The installed twin now has fourteen matching pockets and lips, relief at the split and two modeled openings per half. The display sections come from the installed case geometry.

## Reading the inspection

Select a main from M1 at the timing end to M7 at the rear. Switch banks to see the other half at that same journal. The shell ID is shared with the crank lift and journal inspection views. The crank and the other case half are absent in this study.

- **In saddle** shows a closed section of the actual modeled seat. Roll the shell up to 180° and back in half-degree steps.
- **Shell only** removes the surrounding section so the back, parting edges, groove and flange faces are visible.
- **Locking lip** restricts travel to the first 16° for a closer look at engagement.
- **Oil openings** seats the shell. The highlighted LH core is a cut from the model’s pressure gallery. An empty hole alone cannot establish where oil flows.

The inspection layer contains 14 short seat sections and seven pressure cores. These are separate display assets. They do not duplicate mass or surfaces in the installed vehicle. Each section is the intersection of its parent with a 19 mm axial window, with the rear shell seats taken from the iron inserts. The largest symmetric volume difference between a regenerated cut and its exported mesh was about 0.0381 mm³.

## Evidence and reconstruction

Subaru’s 2010 US H6 [ME-03958, items 15–17](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=123) shows grooved M1/3/5, plain M2/4/6 and the flanged M7. [ME-101](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=209) identifies the locking lip and the need to keep positions straight. [ME-115](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=223) gives center thickness ranges but its thrust description conflicts with the drawing. Compare Subaru training [photos 219–220](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73) and [photo 221](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=74) for saddle and groove appearance. The photos provide visual context only.

| Main positions | Drawing item | Geometry represented on both banks |
| --- | --- | --- |
| M1, M3, M5 | 15 | Circumferential groove |
| M2, M4, M6 | 16 | Plain center band |
| M7 | 17 | Groove and two flange faces on each half |

The center thickness ranges in ME-115 are 1.996–2.013 mm for M1–6 and 1.992–2.009 mm for M7 across the listed standard grades. The single 2.000 mm model target is a visualization choice. No bearing grade, oil clearance or wear judgment comes from this mesh. The thrust location remains provisional.

The former 96-sided body lost about 0.027 mm of lining in the polygon approximation. Both concentric profiles now use 384 sides. A section 4 mm aft of each center avoids the ports, reliefs, groove and flanges. Across 354 rays per half, mesh thickness was 1.999866–1.999997 mm. This gauges the mesh away from the center and cannot certify an actual bearing at the factory measurement point. The modeled radial seat gaps are approximately 0.01955–0.01977 mm.

The modeled lip sits toward +Z on LH and −Z on RH. Recessing its edge 0.16 mm from the split removed unintended intersections at the mating plane. Matching pockets are cut in both the isolated casting and the installed engine. Split relief and hole positions are estimates. The two 4.8 mm holes use −66.5° and +32° in local XZ, rotated by 180° for RH. Seven existing LH feeds were retained. No extra galleries were inferred for the remaining holes. The silver satin finish uses repeatable 512 px color, normal and packed occlusion, roughness and metallic maps. It does not establish the bearing alloy or wear condition.

## What was tested

All 14 shells cleared the stripped bank across 5,054 half-degree samples. Each lip caught in the reverse-direction control. Seven modeled LH feeds cleared the lining by at least 0.726 mm at the gauge. Both 3,640-pose sweeps had zero wheel contacts, with minima of 94.355 and 84.7503 mm. The browser checks covered 390, 1024 and 1350 px.

- Each shell moved relative to 26 stationary parts on its own stripped bank. The control rotated each shell 12° the other way and produced about 6.7754 mm³ of interference at each pocket. The animation is a geometric study. Tools, assembly force and interference fit remain outside this simulation.
- The final oblique LH drill probes extend through the lining. The narrowest modeled edge margin was 0.72629 mm, rising to about 1.172 mm at M7. The rotating oil mouth study sampled 11,536 positions over two turns. It cannot predict pressure or flow.
- The case sweep covered 360 crank positions. The crank check covered 180 frames and 4,326 kinematic rows. Rechecked 42 wet openings, 208 oil hardware candidate pairs, the rear joint, split case and 1,619 crank lift study positions. Mount travel remains limited by existing modeled contacts. Wheel separation alone does not clear those limits.
- The [2010 US ignition order table](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=110) gives **1 → 6 → 3 → 2 → 5 → 4**. The cycle regression checks power TDC every 120° over 720°, piston and companion travel, compression and valve state at base timing. [Open cylinder 6 at 120°](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?cycle=120&cylinder=6#engine-crank). This is mechanical phasing only.
- Inspected grooved, plain and flanged examples in visible Blender. Browser tests covered all 14 IDs, both banks, four views, roll and reversal, view changes and the visible LH pressure cores. Browser widths simulate device layouts. Physical headset and touch checks remain open.

## Reproduction

1. The existing oil layout build uses [main_shell.py](../scripts/main_shell.py) for bodies, lips, pockets and finish. Use the original staged internal export as input. Rebuild the oil layout, passages and rear joint, then the Blender case, exterior, packaged engine and internal exports.
2. Run the case seam and crank lift checkers, then [check_main_shells.py](../scripts/check_main_shells.py). It reads both seat exports, checks the crank lift IDs and writes [the station report](../dist/main-shells.json).
3. Run `python scripts/shell_sections.py`, export with [ez36_seats.py](../blender/scripts/ez36_seats.py) in Blender, then run `python scripts/shell_sections.py --verify`. Recheck the material audit, crank, case, timing, oil, wet paths, rear joint, engine fit, motion, support sweep and mount limits.
4. Rebuild the viewer and run `npm test`. Against the engineering server run `node scripts/test-main-shells.cjs` and the lift, seam, journal, engine, timing, oil, passage and anatomy browser checks.

## Open evidence

Verify a marked, loose set and both bare case halves before relying on lip size, pocket depth, split relief, port diameter or orientation. Seven of 28 openings align with modeled direct pressure feeds. The other 21 have no verified direct feed. Resolve the thrust position and measure the thin M7 wall (0.495 mm in the model). Shell roll assumes a stripped case without bearing crush, preload or tools. This preview cannot determine fit or approve a repair.

Next in Phase 06, keep each shell tied to its original bank and station through removal, inspection and return in a local practice record. Test recovery after a reload alongside existing journal entries. Keep service approvals locked, and retain the rod access and mount travel checks for Phase 16.
