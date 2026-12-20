# Phase 06 · Both exhaust flanges and ten threaded studs

Engineering preview · 2010 US Outback 3.6R Limited · December 20, 2026

[Follow a stud and nut](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=threads#anatomy) · [LH head](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=flangeLH#anatomy) · [RH head](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=flange#anatomy)

Select a number from Subaru drawing EX-02573. **Wide** shows the selected location from below. **Close-up** shows the thread through a translucent mounting face. Slide to withdraw the orange flange nut, then the stud. **Next** advances four turns at a time. Only one fastener is studied at a time. The model omits the tool and the loads on the joint.

## Why the joint changed

[Subaru EX-02538 and EX-02573](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=241) show five fasteners per side. The [three-port gasket photographs](https://www.subarupartsdeal.com/parts/subaru-gasket-exhaust-pipe-front~44011ag040.html) show the asymmetric ears and sealing rings. [EX-02586](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=237) identifies the front pipe assembly. The LH bank now uses its own machined face, fitted gasket and plate with two inboard and three outboard fasteners, replacing the previous rectangular six-position layout. The LH and RH cylinder castings remain distinct.

The [2010 Subaru cylinder head catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/cylinder_head.html) lists 11063AB451 for the 36D left head, superseded by 11063AB452. It calls for ten 800910390 studs. The [replacement 800910680](https://www.subarupartsdeal.com/parts/subaru-stud-10x42-5~800910680.html) is 10 × 42.5 mm. [RalliSpec](https://www.rallispec.com/products/exhaust-stud-cylinder-head) gives M10 × 1.25. The [packaged part photo](https://e-subaru.pl/en/25l-ej255/5169-800910680-subaru-sruba-szpilka-ukladu-wydechowego-wydechu-glowica-kolektor-800910550-stud-10x425.html) shows bright metal and a long threaded section. The viewer uses this replacement as a reference. The original production stud fitted to the car has not been measured.

| EX-02573 position | Bank and side | Lateral X (mm) | Fore-aft Y (mm) |
| --- | --- | ---: | --- |
| 1, 2, 3 | LH outboard | 285 | −104, −43, 104 |
| 4, 5 | LH inboard | 223 | −52, 52 |
| 6, 7 | RH inboard | −223 | −52, 52 |
| 8, 9, 10 | RH outboard | −285 | −104, −43, 104 |

The drawing gives the pattern and reference numbers. Coordinates are fitted to the existing 82 mm port pitch, measured in the crank frame with positive X to the left and positive Y aft. Each stud projects 13.5 mm into a 15 mm pad. A 3 mm relief continues into the head. The carrier is 1.9 mm thick with 2 mm sealing rings. The plate is 12 mm thick with 11.2 mm clearance holes. These are model dimensions. They are unsuitable for drilling or ordering hardware.

## What the fine sweep checks

The earlier stud floated inside its 11.2 mm head bore. Its smooth surface also intersected the nut. Matching helices now run through the mounting face, nut and integral bearing flange. The stud uses a plated-metal finish. The crest and root flats, chamfer, pitch diameter, bright finish and 0.065 mm radial allowance on the female cutters are modeling choices. The allowance is distinct from the shortest three-dimensional surface distance.

The first mesh passed 45° increments but crossed at intermediate angles. Rebuilding the mesh edges along the helix removed that sampling error. Each moving piece now travels 20 mm in 16 turns. The sweep samples every 7.5° plus every whole degree of the first 45°, counting duplicate angles once. This gives 810 moving poses per piece and 16,200 across all ten nuts and ten studs. Separate checks cover the seated positions.

- The installed mesh check includes the adjacent exhaust runners. For stud travel it removes the nut and its bearing flange. It retains the head, plate and gasket. Nominal axes are fixed.
- Each bank has a separate 28-solid check with 378 pair comparisons, including the pan and switch context. Each checks 15 thread interfaces and three sealing planes. The thread pairs need positive clearance below 0.07 mm and shared volume below 0.001 mm³. The three ring contacts allow coordinate rounding across the two exports.
- The thread motion is a fit demonstration. It cannot confirm a thread class, tool access, tightening order, preload, heat expansion, corrosion, hardware extraction in service or a repair procedure. The Phase 03 watchlist, larger roll contacts and physical pressure switch clearance remain open.

## Reproducing the result

Use the project Python and Blender environments. Run `valve_layout.py` and `passages.py` before generating and packaging the engine. Rebuild the upstream pack from the current FrontExhaust material library. Run `upstream_materials.py` and `upstream_sweep.py` with static, LH, RH and merge in sequence. Stage the installation with `check_systems.py`. Run `check_rh_seat.py` for both banks, then `check_exhaust_threads.py` to regenerate the viewer motion data in `dist/exhaust-threads.json`. Keep the joint and angular checks separate from the coupled chassis sweep. Rebuild the evidence page and viewer, then run the milestone, access and anatomy browser tests.
