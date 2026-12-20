# Phase 06 · EZ36D firing order and piston inspection

20 December 2026 · February 2010 US Outback 3.6R Limited · Engineering preview

[Step through the firing order](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=none&cylinder=1&cycle=0#engine-crank) · [Piston 2](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=piston&cylinder=2#engine-crank) · [Crown](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=piston&surface=crown#engine-crank) · [Separate the rings](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=piston&surface=rings#engine-crank) · [Upper oil rail](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=piston&surface=oil.upper#engine-crank) · [Pin clip](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=piston&surface=front#engine-crank) · [Valve clearances](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/crown-clearance.json)

## Firing order

The EZ36D fires 1–6–3–2–5–4. The six numbered buttons in Mechanism jump to compression TDC at 120° intervals. The crank and valve exports distinguish both visits to top dead center. All six piston assemblies now have two front marks, four valve reliefs, open rings, separate oil rails and expander, drains, coated skirts and two wire clips. The inspection viewer has eleven views per cylinder. The full model has 8,374 parts.

The table gives compression top dead center relative to cylinder 1. These are crank positions. Actual spark advance depends on operating conditions.

| Cylinder | Bank | Compression TDC | Overlap TDC | Inspect |
| --- | --- | ---: | ---: | --- |
| 1 | RH | 0° | 360° | [Trace #1](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=none&cylinder=1&cycle=0#engine-crank) |
| 6 | LH | 120° | 480° | [Trace #6](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=none&cylinder=6&cycle=120#engine-crank) |
| 3 | RH | 240° | 600° | [Trace #3](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=none&cylinder=3&cycle=240#engine-crank) |
| 2 | LH | 360° | 0° | [Trace #2](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=none&cylinder=2&cycle=360#engine-crank) |
| 5 | RH | 480° | 120° | [Trace #5](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=none&cylinder=5&cycle=480#engine-crank) |
| 4 | LH | 600° | 240° | [Trace #4](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=none&cylinder=4&cycle=600#engine-crank) |

Each piston reaches the top twice per 720°. Each numbered button selects the matching cylinder and stops rotation. At the first position, switching the traced cylinder from 1 to 2 without turning the crank shows the distinction. At base cam timing, cylinder 1 has both valves closed and cylinder 2 has exhaust lift. The test classifies both visits from the exported travel and base lift rows for each cylinder. Both simulations use the same reference order, so ME-2 is the independent source. This check establishes consistency, without measuring the car's ignition.

## Drawings and part photos

The [2010 H6 manual, ME-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=110) gives ignition order. [ME-105](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=213) shows ring gaps, the front marks and valve reliefs. [ME-111](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=219) and [ME-112](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=220) cover grooves and ring checks. The [36D catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/piston_crankshaft.html) distinguishes grades A and B. The [12006AD651 replacement photographs](https://subarak.pl/en/engine-block/1969-std-a-piston-for-subaru-with-h6-36-legacy-outback-tribeca-12006ad651-engine.html) informed the skirt coating, wire clips and crown. Jesse’s piston grade is unknown.

[ME-4](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=112) gives the pin and clearance references. [ME-03958](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=123) identifies the parts. The illustrations ME-02066, ME-02067 and ME-03609 establish the initial arrangement. ME-00175 and ME-00591 show the retaining groove and ring sections. The catalog lists A 12006AD650 superseded by 12006AD651 and B 12006AD660 superseded by 12006AD661. No grade stamp was applied. The replacement photographs support shape and finish cues. No dimensioned piston CAD was used.

## What changed

The installed file contains 179 internal meshes. Each piston now has six contiguous casting sections, a hollow pin, two wire clips and five ring elements. The two oil rails are distinct from the formed expander. Old expander IDs remain available. The cast sections meet along boundary surfaces. The assembly model uses a common pin frame, with +X pointing toward the crown and −Y toward the front. RH rotates about Y so the marks still face forward. On the isolated crown, the front is to the left by default. The bench uses additional depth shading on the four pockets and two orientation marks. Those faces have floors.

The materials use generated color, normal and roughness/metallic maps for machined alloy, dark skirt coating, spring steel and polished steel. These are visual estimates. The live Blender inspection scene compares the complete first piston with the second ring pack spread apart. In the web viewer, tap an assembly part for an orange highlight or use the detail selector. Spread zero returns all five elements to their modeled heights. The five gap views center on actual cut ends. Eleven views per cylinder include the complete piston, crown, drains and both clip seats.

### Illustrated ring geometry

The reference angle starts at the rear of the engine and increases toward local +Z in the piston frame. For the initial crown view this means counterclockwise from the right. These are assembly illustrations. The running model does not simulate ring rotation, thermal growth or oil film.

| Element | Angle | Model gap | Geometry |
| --- | ---: | ---: | --- |
| Top | 180° | 0.225 mm | Bevel |
| Second | 0° | 0.450 mm | Step |
| Upper rail | 155° | 0.350 mm | Separate rail |
| Expander | −25° | 0.380 mm | Estimated split and 60 corrugations |
| Lower rail | 35° | 0.350 mm | Separate rail |

The four compression and rail values illustrate the middle of their reference ranges. The expander value is a placeholder. The 0.01 mm radial space to the 92 mm liner prevents coincident surfaces in the viewer. Axial room is 0.06 mm at the top groove, 0.05 mm at the second and 0.11 mm for the oil pack. The nominal 22 mm pin is modeled at 60 mm long in a 22.006 mm bore. Clip wire, 52° opening and seat locations remain estimates. Modeled pin-to-clip distance is about 0.184 mm and clip-to-groove space about 0.060 mm. These values do not specify assembly tolerances.

## Checks and limits

The 546 piston pairs showed no overlap above 0.001 mm³. All 30 ring openings and 60 modeled drains passed. The 24 valves cleared the crowns across 795,984 sampled combinations. Smallest modeled gaps were 1.239 mm intake and 1.512 mm exhaust. Both 3,640-pose vehicle sweeps returned zero contacts in their tested groups. The 180 crank frames and 360 case poses passed. Chrome covered the firing buttons and piston views at 390, 1024 and 1350 px.

- The piston check loads all 84 exported solids. It tests 91 pairs per piston, connected volumes, marks on the correct end, pockets, open passages, ring ends with witnesses on both sides, liner radius, clip opening and seat clearance. Moving each pin 0.6 mm toward a clip or shifting a clip outward 0.65 mm caused the expected interference.
- The valve check retained the conservative flat-plane bound of 0.591 mm. The new check uses the exported crown and valve triangles. It considers 721 crank positions for each of twelve intake valves over 51 phaser positions and twelve exhaust valves over 41. An axial lower bound discards poses unable to improve the minimum. The remaining 1,366 mesh distance evaluations determine the closest sampled positions. Deliberate inward offsets produced interference on all 24 valves. The minima occurred at the modeled extremes of +50° intake and −40° exhaust. The check excludes engine dynamics and tolerances.
- The crank comparison covers 4,326 rows. The 216 rod joint pairs, moving rod and case checks, cam and timing fits, oil and wet interfaces, main shells, journal study and crank lift passed their existing checks. Six straight E12 approaches are still obstructed by the case in the paired positions.
- The crank-axis and support-axis moving wheel sweeps reached respective minima of 94.355 and 84.7503 mm in the tested engine-to-front-wheel groups. These are not global clearances. The separate fixed-structure search still finds first contacts at ±2.247° about the crank and −2.9039° / +1.451° about the support pin. No safe travel limit follows from the wheel sweeps.
- The material audit covered 22 assets, 232 slots, 183 images and 1,904 mapped geometries. Full model inspection confirmed the new total, 2,794 engine-layer parts and the existing 15 cross-system contacts. Chrome checks also covered the main engine viewer, timing, journal and rod practice, and anatomy selection and hiding. Viewport checks use desktop Chrome. Physical phone, tablet and headset tests remain open.

## Reproduction

Use the existing project Python, Blender 4.5 and Node environments with the rod and oil layout prerequisites. Run the piston generator before the headless Blender export. Preserve the visible working scene separately. Recompute the reports before bundling because the viewer imports the inspection tables.

```text
python -B scripts/piston_layout.py
blender -b --factory-startup --python blender/scripts/ez36_internals.py
blender -b --factory-startup --python scripts/check_crank.py
python -B scripts/check_pistons.py
python -B scripts/check_valves.py
python -B scripts/check_crowns.py
python -B scripts/check_engine_case.py
python -B scripts/check_rods.py
python -B scripts/engine_fit.py
python -B scripts/engine_motion.py
python -B scripts/check_support_sweep.py
python -B scripts/check_mount_limits.py
python -B scripts/audit_materials.py
python -B scripts/check_systems.py
npm run build
npm test
node scripts/test-pistons.cjs
```

See [piston data](../dist/pistons.json), [valve distance data](../dist/crown-clearance.json), [inspection roadmap](crankshaft-roadmap.md) and [Phase 16](phase16.md).

Phase 16 needs physical measurements of the piston grade, relief locations and depths, ring gaps, pin and clip dimensions, port spacing, valve timing and hot running clearances. The model uses estimated 125 mm rods and 31 mm pin-to-crown height. Keep the mount limits, six blocked tool approaches and M7 thrust location open. No service or fit decision is authorized by this preview.

Next in Phase 06, compare the piston and rod removal paths with [ME-98 to ME-100](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=206). Check pairs 1/4, 2/5 and 3/6 with caps and bolts removed. Test liner, crank, crankcase and deck obstructions before adding guided motion. Keep the Phase 03 watchlist open.
