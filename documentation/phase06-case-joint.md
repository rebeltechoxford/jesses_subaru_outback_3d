# Phase 06 · Case joint and ignition sequence

**20 December 2026 · Inspection preview**

[RH bores](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=seats#engine-crank) · [Bolts fitted](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=fastened#engine-crank) · [All 14](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=bolts#engine-crank) · [Sealed M1](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=bolts&seat=M1.high#engine-crank) · [Plain M7](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=bolts&seat=M7.low#engine-crank) · [Fit results](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/case-joint.json)

Opened all fourteen RH case bolt paths and replaced the mirrored LH recesses with blind receiver holes. Added fourteen bolts, fourteen washers and twelve rubber inlays to the installed engine and Full model. The rear two positions use plain washers and the closer spacing shown by both Subaru drawings. The crank viewer can isolate any of the fourteen stacks.

In **Crank and pistons**, choose **RH bores**, **RH fitted** or **Case bolts**. With Case bolts selected, choose any main and level, rotate the assembly or tap a part. In the individual view, the washer moves along X by 156 mm and its inlay by 176 mm for inspection. These offsets are display choices. The full engine and complete assembly retain the seated coordinates. The eight earlier vertical placeholders remain in the engine for a separate upper-joint review.

## Evidence

[Subaru ME-03429 and ME-03433](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=208) show the RH deck facing up and five arrows along the upper joint. [ME-03430](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=209) and [ME-03432](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=210) show different number sets for the same fourteen locations. [104-H6 photos 219–220](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73) and [photo 221](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=74) show the retained shaft and the exposed webs. The training text distinguishes the two rearmost washers. [Subaru ME-04340](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/9.%20New%20Car%20Information.pdf#page=62) identifies the rear journal reinforcement.

The [2010 Outback parts catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/cylinder_block.html) shows the six-cylinder block on sheets 1 and 4. Callout 10941 maps to 10941AA020, quantity fourteen. The twelve 11034AA010 sealing washers correspond to M1–M6. Sheet 1 pairs the rear bolt with D01012, listed as 803010120, 10.5 × 18 × 2 mm. Its assignment to both M7 positions follows the training exception. Do not assign the plain washer dimensions to the other twelve.

[Subaru ME(H6DO)-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=110) and the [2010 six-cylinder specification](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/9.%20New%20Car%20Information.pdf#page=16) give the ignition order. [HAZET 880-12](https://www.hazet.de/en/products/hand-tools/nut-driver/socket/product/ean-4000896038923) gives 17 and 18.5 mm end diameters for the example 12 mm socket. The fastener drive size remains an estimate.

The [pre-cut study](phase06-case-bolts.md) and [drawing crosswalk](phase06-case-bolts.csv) preserve the old geometry and the reason for rejecting a mirrored recess. The current dimensions below are reconstruction inputs in crank-local mm. All installation values require independent verification.

| Feature | Implementation | Basis |
| --- | --- | --- |
| Center positions | Y from −147.6 to +147.6 in 49.2 steps. High and low Z at ±60 on M1–M6 and ±49.3 on M7 | Six-pitch scale applied independently to the deck and split views |
| RH access | 19 diameter from the deck to X −105, 10.7 diameter from the seat to the split | Estimated clearance and seat depths |
| LH receiver | 10 diameter, 33 deep. Thread tip reaches X +28 | Envelope with 5 mm end allowance. Female threads omitted |
| Bolt | 12 across flats, 135 under head, final 20 modeled with 1.25 pitch | Estimated head and right-handed thread with a reduced shank |
| M1–M6 | 12 plated washers and 12 separate rubber inserts | Catalog identity and training text. Inlay shape and exposed diameter estimated |
| M7 | Two plain washers at 10.5 × 18 × 2 | D01012, assigned using the exception in the training text |

## Firing order

[Open cylinder 6 at its firing TDC](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?cycle=120&cylinder=6#engine-crank). The cycle starts at cylinder 1 firing TDC. The 120° spacing is a crank angle. Each companion is at its other TDC, starting intake in the four-stroke display.

| Crank angle | Power starts | Companion | Bank firing |
| ---: | ---: | ---: | --- |
| 0° | 1 | 2 | RH |
| 120° | 6 | 5 | LH |
| 240° | 3 | 4 | RH |
| 360° | 2 | 1 | LH |
| 480° | 5 | 6 | RH |
| 600° | 4 | 3 | LH |
| 720° | 1 | 2 | RH |

The regression in `scripts/test-milestones.mjs` checks an independent factory sequence against both crank and valve data. It verifies bank, zero piston travel, the preceding compression stroke, the transition to power, four closed valves at base cam timing and the companion piston at TDC entering intake. Existing tests separately compare exported crankpin centers to the kinematic model. The animation does not simulate ECU ignition advance or combustion.

## Geometric acceptance

Verified the EZ36D firing order 1 → 6 → 3 → 2 → 5 → 4 through 720° with piston travel, compression and all four valves checked at each power TDC. All fourteen 18.5 mm socket probes cleared the headless casting. The oil, passage, crank, valve, timing, material and browser checks passed. Neither 3,640-position wheel sweep found wheel contact. The minimum gaps remained 94.355 and 84.7503 mm.

- The two exports agree on fourteen open RH axes terminating in the LH half. The 4.98 mm radius probe passes from outside the headless deck to 32.95 mm depth. The first solid along the centerline is at X +33. The probe excludes the bolt geometry.
- A cylinder of 18.5 mm diameter conservatively represents the outside of the example socket over the approach from X −207 to −107.15. Minimum clearance to the case is 0.2497 mm. The socket test excludes the head, gasket, actual drive engagement, handle swing, tolerances and loading.
- Installed bolt, washer, inlay and casting intersections remained below 0.01 mm³ per tested pair. All 64 added engine contact candidates are at the new joints. All 1,224 exterior parts connect. The minimum reconstructed void gaps are 1.50275 mm to coolant, 0.495 mm to pressure oil and 8.94036 mm to the return. The thin pressure walls warrant physical investigation.
- The through-bays, pan bead and ten transfer rings still pass the section checks. The 42 ports retain three separate fluid circuits. No oil hardware overlap in 213 candidates. Rod cap E12 access remains a separate issue.
- Rechecked 4,326 kinematic rows, 180 inter-body frames, the installed revolution at 360 positions, timing at 721 positions and 24 springs at 2,163 crank and phase samples. Earlier hard limits in the separate mount tests remain at ±2.247° about the crank and +1.451° and −2.9039° about the pin.
- The PBR audit found 1,777 mapped geometries and 1,487,908 triangles with nonzero UV area across 20 assets. Verified the installed GLB in visible Blender on the RH deck and split sides. Journal and Full model tests passed at widths 390 and 1350, with the engine suite also passing at 1024. Inspected all fourteen selector states and deep links. The rebuilt application matched the tested bundle.

## Reproduction notes

1. With existing local generation inputs staged, run Blender in background with `blender/scripts/ez36_case.py -- --case-blank`. This writes the unbored castings and decks to the local staging area without replacing the viewer. Keep the original staging inputs for the gasket and head solids.
2. Run `python scripts/passages.py`. It substitutes the blank block, opens the lower bays and cuts the joint before subtracting the reconstructed fluid cores. Build the case again without the flag, then build `ez36.py` and package the disposable engine scene with `package_engine.py`.
3. Run `scripts/check_case_joint.py`, `check_case_windows.py` and `check_passages.py` against the exported geometry, then the wet, oil, engine, motion, crank, rod, timing, valve and browser suites. The historical audit requires the previous geometry. Its CSV is source evidence for the position map.
4. Rebuild the site bundle and compressed engine after final reports. Keep the uncompressed GLB in the local project and repository. The viewer loads the packed copy.

## Outstanding

The model leaves only 0.495 mm between the lower M7 receiver and the pressure feed, and 0.58 mm at the other six lower receivers. Measure the drillings, wall thickness, LH engagement, recess depth, bolt profile, tool size and inlay section. The modeled socket has about 0.25 mm of radial clearance. These are geometric estimates. The six blocked rod-cap tool paths and the mount, bridge and brake pipe limits remain open.

Next, trace the five upper fastener bosses and raised rear ear against ME-03433 and the 36D catalog before retiring the eight vertical placeholders. Inspect bellhousing and timing-cover fit, then the rear journal insert and case separation dependencies. Preserve the suspended crank and bearing identities in any separation study. Remain in Phase 06.

[Phase 16](phase16.md) · [Crankshaft roadmap](crankshaft-roadmap.md)
