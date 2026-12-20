# Phase 06 · Piston installation and ring compression

20 December 2026 · February 2010 US Outback 3.6R Limited · Engineering preview

[Start #1](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=install&cylinder=1#engine-crank) · [Ring compression](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=install&scope=rings&sample=420#engine-crank) · [Top gap](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=install&scope=gap&sample=460#engine-crank) · [Piston guide](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=install&scope=guide#engine-crank) · [Crankpin](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=install&scope=pin&sample=716#engine-crank) · [All six](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=install&scope=block&cylinder=6&sample=717#engine-crank) · [Path data](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/insertion.json)

The installation viewer follows cylinders 1 through 6. Watch the five ring elements contract in a section through guide 398744300, inspect the changing top gap and follow the rod onto the orange crankpin. The matched cap appears in a separate fitted pose. Whole block retains the earlier cylinders. The new tool and temporary ring geometry belong to the installation study only.

## Using the preview

Choose **Play** in Bore section to follow one cylinder. The slider selects the calculated poses. Ring pack follows the top of the piston through the sleeve. Top gap hides the back of the top ring to expose the split. Piston guide isolates the downloadable [guide model](../dist/tools/398744300.glb). Crankpin centers the split end of the rod. At the fitted pose choose **Next** for a new station. Each station begins with the crank repositioned and its own guide on the deck. No interstation handoff is animated.

At the bare assembly the five rod pieces include the rod-side bearing. The cap, its shell and the two fasteners appear together only at the last snapshot. The viewer retains each cylinder’s 14 piston components, including the clips and wrist pin. The crown dots point forward on both banks. Compare [the original crown and ring study](phase06-pistons.md) and [paired removal](phase06-piston-paths.md).

## What the references establish

[Subaru ME-20, ST-398744300](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=128) identifies the sleeve. [ME-105](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=213) shows the ring arrangement, front dots and insertion in ME-02066, ME-02067, ME-03609 and ME-03435. [ME-106](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=214) covers the matched cap and order. The [Subaru H6 technician photographs](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=71) show the open block, rods and crank. The [Company23 515 photo](https://www.prospeedracing.com.au/products/company23-piston-ring-compressor-subaru-wrx-sti-fxt-lgt-ej20-ez36-515) supports the turned metal appearance and a gradual taper. Its adjustable hardware belongs to the aftermarket tool. The factory drawing shows a plain sleeve.

See also the [journal and open block photographs](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73). Photographs inform orientation, visible features and finish. They do not establish tolerances. No reference images are included in the release.

## Inferred motion and geometry

All spatial values below describe the digital model in mm. The 92 mm bore and the deck plane at 202 mm from the crank axis set the sleeve exit. The assumed sleeve is 40 mm long with a nominal 110 mm outside diameter. A 6 mm straight throat leads to a taper with 48 mm radius at 39 mm and a small entry bevel. Both collision and display geometry use the same 192-sided circumscribed profile. The [tool builder](../scripts/build_piston_guide.py) verifies one closed volume, 6,144 triangles, mapped UVs and three packed 512 px PBR textures. The assembly remains independent of the installed engine download.

| Sample | What changes |
| --- | --- |
| 0–308 | The uncapped rod leads. Wrist distance decreases from 384 to 230 in 0.5 mm increments. |
| 309–540 | Wrist distance falls to 172 in 0.25 mm increments. The five ring elements compress at different axial stations. Sample 420 is the visible Blender cross-section. All reach modeled bore size by 504. |
| 541–580 | The rod inclines while the crank stays parked. |
| 581–716 | The pin rotates toward the open rod while separation along the split normal decreases to zero. The final pose matches the running kinematic model. |
| 717 | Separate static check of the matched cap, bearing and both bolts. The sleeve is hidden. |

The crank angles in the [path report](../dist/insertion.json) are relative to the bank. The chosen 135° parked and 65° seated positions are inferred for this study. The path follows the bank sign and firing reference. The initial free radial increments are 1.35 for the top ring, 1.25 for the second, 0.96 for both oil rails and 0.65 for the expander. Each rail follows its leading edge on the taper. The spacer follows the leading oil rail. The angular sweep changes to preserve the neutral arc length while the radial section stays constant. The displayed top gap is a neutral-radius chord estimate. At bore size it returns to 0.225 mm. The viewer restores the original shared geometry on exit.

The [analysis](../scripts/check_piston_install.py) uses the exported triangle meshes, both banks and both versions of the case. The coplanar guide seat is tested with a 0.0001 mm axial separation to distinguish deck contact. Moving tests use the seated sleeve. Each previous piston and rod follows the shaft. Checks cover the active assembly and the tool against the surrounding parts. The deliberate controls leave the rings loose in the taper, tip the rod into the liner and offset the seated rod into its crankpin. Each fault is detected on all six stations.

## Results

The six paths passed 4,302 sampled poses against both block representations, 45 case hardware pieces, the crank, bearings, neighboring assemblies and guide. All 18 deliberate faults triggered contact. Minimum modeled distances were 2.700 mm from rod to liner and 46.810 mm from rod to crankpin before shaft rotation. At seating the shell-to-pin mesh gap fell to about 0.017 mm. Both 3,640-pose vehicle sweeps returned zero wheel-group contacts. Chrome tested six views at 390, 1024 and 1350 px.

| Cylinders | Minimum rod to liner | Minimum rod to pin before rotation | Seated shell to pin |
| --- | ---: | ---: | ---: |
| 1, 5 | 2.69956 | 46.80973 | 0.01735 |
| 2, 4 | 2.69957 | 46.80973 | 0.01735 |
| 3, 6 | 2.69956 | 46.80972 | 0.01734 |

Digits are for test reproduction. The pin distance includes the rod-side bearing. The liner distance excludes the piston and rings. Sampling provides no continuous collision guarantee, and the mesh gap does not account for bearing crush, oil films, thermal growth or load.

The fixed structure still reaches the clevis at ±2.247° about the crank and the brake pipe and motor bridge at −2.9039° and +1.451° about the support line. The moving wheel groups stayed at least 94.355 and 84.7503 mm away in the two separate sweeps. The crankcase and rod checks covered 360 angles, the valve sweep covered 721 crank positions and the crown test included the phaser ranges. All six modeled crowns retained the front dots and the installed ring and clip checks passed. Regression tests cover both banks, the six viewer modes, station navigation, browser playback and return from the removal study.

## Reproduce

Run from the project root with the existing geometry environment and Chrome.

```powershell
python -B scripts/build_piston_guide.py
python -B scripts/check_piston_install.py
python -B scripts/check_pistons.py
python -B scripts/check_engine_case.py
python -B scripts/check_rods.py
python -B scripts/check_valves.py
python -B scripts/check_crowns.py
python -B scripts/engine_motion.py
python -B scripts/check_support_sweep.py
python -B scripts/check_mount_limits.py
npm run build
npm test
node scripts/test-insertion.cjs
node scripts/test-extraction.cjs
node scripts/test-pistons.cjs
node scripts/test-engine.cjs
```

Phase 16 needs actual guide and ring dimensions, spring behavior, liner and journal measurements, support and tool paths. Six straight E12 approaches remain blocked in the paired inspection poses. The preview assumes support and a stripped block. It cannot establish bearing oil clearance, safe installation, torque or hand access. Keep the fixed mount contacts, M7 thrust location and Phase 03 watchlist open.

Next in Phase 06, test the approach of each matched rod cap and bearing half against its journal, webs and case at the seated poses in ME-03437. Keep cap travel separate from bolt access and record obstructed approaches without moving the casting to gain clearance.

[Crankshaft roadmap](crankshaft-roadmap.md) · [Phase 16](phase16.md)
