# Phase 06 · RH seal tracks and crankcase separation

**20 December 2026 · Inspection preview for the US Outback 3.6R**

[Open the case](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=parting&gap=140#engine-crank) · [Seal tracks](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=seam#engine-crank) · [M7 lower ring](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=seam&seat=M7.low#engine-crank) · [Rear web sections](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=web#engine-crank) · [Geometry report](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/seam-fit.json)

Added a reversible RH case inspection with the crank held on the LH side. The two case halves and upper pan now have separately selectable rear web sections. Revised both castings so that all sixteen estimated seal tracks fit the common face. The narrowest modeled margin is 0.250 mm at nominal width and 0.150 mm at the upper width, both at M7.

## What to try

Open **Crank and pistons** and choose **Open the case**. Move the RH gap slider from zero to 140 mm and back. The front and rear shaft ends stay with the crank. The rear seal stays in place for this view. The highlighted shells follow their assigned banks. The rest of the engine is hidden for this inspection. No repair step is recorded.

In **RH seal tracks**, pick the upper run, rear return or any of fourteen bolt rings. Pink identifies the two revised M7 lands. **Show finish** replaces the diagram colors with an estimated grey silicone material. The open face shows the uncompressed bead. It disappears in the assembled view.

In the rear web view, select the RH bank, LH bank or upper pan. Orange, blue and grey identify the assignments. **Show finish** restores the metal finishes. The original installed parts remain in the full model.

## Evidence and uncertainty

The 2010 US H6 [ME-100](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=208) and [ME-101](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=209) establish RH orientation and the order of separation, seal removal and crank lift. [ME-102, drawing ME-03431](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=210) gives the seal track layout and uncompressed application diameter. [ME-04340](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/9.%20New%20Car%20Information.pdf#page=62) locates the rear iron reinforcement. The [H6 training photographs](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73) give context for how the case separates. Dimensions of the cast lands, physical retention and finish remain estimates. [ME-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=110) gives ignition order 1–6–3–2–5–4.

[Training photos 219–220](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73) and [photo 221](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=74) show the retained crank and exposed webs. The case bolt view ME-03430 shows the deck with the front on the right. The mating face in ME-03431 has the front on the left. The inspection camera faces the mating surface. It does not simulate gravity or a stand.

The drawing has two open paths and fourteen closed rings. The generator reads the thick vector strokes and registers the seven stations to the modeled 49.2 mm pitch. The maximum horizontal station error is 0.7402 mm. The approximately 6.98 mm scaled ring radius is a drawing estimate. The paths are fitted to the common material on both sides of the split using sections 0.01 mm inside the castings. All estimated features stay at evidence level E.

## What changed in the solids

| Centerline outside common material | Before | Revised casting, original projected line | Fitted path |
| --- | ---: | ---: | ---: |
| Upper run | 237.918 mm | 33.818 mm | 0 mm |
| Rear return | 34.374 mm | 0 mm | 0 mm |

The baseline is Git revision 1124500. The upper rail now reaches Z 118 mm through the center span. A pair of bridges behind the seventh main carries the two tracks past the rear recess. Directly projecting the printed drawing still crosses some openings. The fitted paths deviate from the projection by up to 13.23 mm on the crown and 10.05 mm on the return. These offsets and the registration error exceed the available edge margins. The fit only establishes that the proposed routes fit these particular solids.

With the initial 13 mm rear saddle and ring radius 5.925 mm the M7 tracks left only 0.075 mm at nominal width. They ran 0.025 mm beyond the edge in the wide case. The revised casting extends just the upper and lower bolt pads to Y 140.05 mm, outside Z ±41 mm. This preserves the inner thrust region. The M7 ring radius is now 6.80 mm. The other twelve rings use 6.64 mm. The rear face of crank web 6 ends at Y 139.60 mm. Each of the four exported castings therefore provides a 0.45 mm axial gap from this web to the new pad, assuming zero shaft end float.

| Location | Nominal margin at 1.0 mm | Margin at 1.2 mm |
| --- | ---: | ---: |
| Upper run | 0.317 mm | 0.217 mm |
| Return | 0.500 mm | 0.400 mm |
| M1–M6 | 0.360 mm | 0.260 mm |
| M7 | 0.250 mm | 0.150 mm |

The check subtracts the uncompressed radius from the shortest centerline distance to an edge. It also tests the projected triangle edges of each shipped bead, separation between tracks, continuity and positive solid volume. The drawing gives a 0.8–1.2 mm diameter band. No squeeze, spread, oil contamination, thermal distortion or leak model is included.

## Part identity and separation

Seven rear solids crossed X 0 or the upper pan plane at Z −106 mm. The inspection replaces these with sixteen cut solids and reuses twenty intact parts. Each child references its original parent. All fourteen RH, fourteen LH and eight pan features connect to their own parent assemblies. The maximum symmetric volume difference after recombination was 0.000462 mm³. No pair of sibling pieces had measurable shared volume at the reporting precision.

The stripped inspection uses 27 moving and 27 fixed bank parts, 29 crank parts and one rear seal. RH moves toward negative X in 0.5 mm increments. All 281 positions at crank angle zero cleared the shaft. The seal shoulder had face contact in 64 samples with zero measured overlap volume. These tests assume the shells follow their castings and the crank remains supported. They do not prove the parts would stay there on a bench.

## Reproducing the checks

1. Stage the 2010 H6DO manual at `.work/datum03/h6.pdf` and use the existing engine build environment. Run `scripts/passages.py` and `scripts/rear_joint.py`. Run the Blender scripts `ez36_case.py` and `ez36.py` in that order. Package the source blend with `package_engine.py`.
2. Run `scripts/case_seam.py`, build `blender/scripts/ez36_seam.py` in Blender and run `scripts/check_case_seam.py`. The inspection blend is `blender/systems/CaseSeam.blend`. The web report is `dist/seam-fit.json`.
3. Rerun case, rear joint, upper bolts, passages, wet fit, rods, oil, timing, valves, crank, engine, mount and support checks. Run `scripts/audit_materials.py`, `npm run build`, `npm test` and the Chrome scripts for case seam, journals, anatomy and engine. The visible Blender scene **BR | EZ36 split face** shows six RH meshes and sixteen tracks.

## Regression results

All 281 RH positions cleared the shaft. The rear seal touched at 64 positions with zero modeled penetration. Both 3,640-position coupled sweeps found zero wheel contacts with minimum gaps of 94.355 and 84.7503 mm. The 360° crankcase sweep, 180 crank frames, 720° timing and firing sequence, 42 ports, 208 oil pairs and 366 rear candidates passed their regression checks. Verified 1,792 mapped geometries and 1,629,732 textured triangles. The mount tests still reproduce the known movement limits.

The ignition regression checks compression to power transition, piston TDC and both sets of valves every 120° through 720°. The 1–6–3–2–5–4 order starts with cylinder 1 at zero. The 15 previously reviewed cross-system contacts in the 8,362-part inventory are unchanged. At the mounting limits the isolator still meets the clevis at ±2.247° about the crank. About the pin, the intake runner reaches the brake pipe at −2.9039° and the coil meets the bridge at +1.451°. The wheel sweep by itself cannot establish installed clearance across the entire vehicle.

Chrome passed the new case views, journal records and whole-car anatomy at 390 and 1350 px. Engine, oil, passages and timing also passed at 1024 px. The extra slider exposed ambiguous selectors in older tests. Those now address the main control by ID. The passage view accounts for both iron inserts, and the installed timing view counts 2,768 meshes. No seal tracks or partition duplicates appear in that total. These are desktop browser viewport checks. Native iOS and Quest use remain unverified.

## Limits and next inspection

Inspection only. Confirm the actual land widths, bead route, shell retention, seal lip, end float, case support and rear parting planes. Physical separation, sealing and reassembly remain unverified. Keep the M7 thrust discrepancy, 0.495 mm modeled oil wall, tool paths, intake height, alternator gap and engine movement limits open for Phase 16.

Next in Phase 06, study rear seal extraction and crank lift independently with the LH case retained. Check shaft ends, both sets of shells and support orientation before linking the states. Keep the repair walkthrough locked.
