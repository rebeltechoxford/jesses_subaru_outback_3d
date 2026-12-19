# Phase 06 · A moving crank inside a split case

[Current Phase 06 registration and evidence](phase06-registration.md) · The installed engine and cutaway now use the same bore stations.

**19 December 2026 · Inspection preview.** [Trace cylinder 1](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?cylinder=1&cycle=65#engine-crank) · [Compare the two sets of axes](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=compare#engine-crank) · [Full model](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/)

## What survived review

Claude's [first pass](phase06.md) is a useful mechanism study. I reproduced the exported crank motion, all 4,326 kinematic rows and the original contact report from the GLBs. The 167 meshes form 14 rigid groups. All six pistons travel 91 mm. The original sweep checks group pairs every 2° through a revolution with finer samples near selected minima. A 720° cycle is needed to distinguish strokes, while the rigid poses repeat after 360°.

The biggest problem was packaging. Putting that assembly inside the old solid exterior produces 265 intersecting mesh pairs at the initial angle, counting both castings and the six liners. That count describes the combination of two models. It says nothing about faults on Jesse's car.

## How to inspect it

Start in **Full model → Engine → Inspect crank & pistons**, or use the links above. Pick a cylinder, then use **Turn** or drag the angle slider. Dragging pauses rotation. TDC and BDC take you to that cylinder's firing top and following bottom. The displayed stroke distinguishes the two revolutions.

Selecting the other bank switches the cutaway to that side. Ghost, solid, axes and mechanism-only views keep the selected mode. **Trace** toggles the orange highlight. Pick an individual part to read its basis. **Case checks** gives the before/after evidence. **Case GLB** and **GLB** download the case and mechanism separately in the same frame.

[Desktop trace](../screenshots/engine-crank-trace-1350.png) · [Phone trace](../screenshots/engine-crank-trace-390.png) · [Axis comparison](../screenshots/engine-crank-compare-1350.png) · [Transparent case](../screenshots/engine-crank-ghost-1024.png)

## Geometry and evidence

The [2010 US H6 engine manual](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=110) sets the bore, stroke and firing order. [ME-03958](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=123) shows the split halves, crank, bearing positions and piston assemblies. [ME-03430](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=209) and [ME-03431](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=210) help identify the deck, banks and openings. These figures support the arrangement. There are no usable dimensions there for the complete casting.

| Question | What this model uses | What could change |
| --- | --- | --- |
| Bore and throw | 92 mm nominal bore, 45.5 mm throw, 202 mm deck height | Grade, wear and running fit are outside this model. |
| Where are the cylinders? | The [secondary 98.4 mm pitch](https://australiancar.reviews/subaru-ez36d-engine/) and an equal-spacing assumption give 49.2 mm between adjacent pins. | Seven mains alone cannot determine this. Measure both #1 to #2 and #1 to #3. |
| What conflicts? | Old axes use 18 mm stagger. The new proposal shifts RH 15.6 mm forward and LH 15.6 mm aft. | Check heads, ports, covers, headers, mounts and pipe paths before changing the installed model. |
| Rod and piston | 125 mm rod, zero pin offset and 0.5 mm deck clearance imply a 31 mm compression height. | All depend on unverified dimensions. A measured rod and piston would resolve them. |
| How deep are the liners? | Inner ends at 86 mm from the shaft axis, beyond the earlier modeled 80.15 mm motion envelope in the liner wall region. | This is a trial cut. Actual skirt length, reliefs, webs and counterweights need measurements. |
| Which main takes thrust? | No thrust flange assigned. | Resolve #4 versus #7 using an identified block or bearing set and the conflicting manual evidence. |

The [case generator](../blender/scripts/ez36_case.py) builds two hollow castings with seven split main supports, two decks and six liners. These ten volumes have mapped finishes. The moving parts retain their original parameter-based metal materials. Surface texture, casting details, oil and coolant passages and actual bearing fits still need work. The full 5,035-mesh assembly, including its 1,184-piece installed exterior, stays unchanged.

## What the tests establish

- [Case fit](../dist/case-fit.json) checks the exported volumes, degenerate faces, liner positions and nominal bore dimensions. Axis errors are under 0.001 mm in the digital frame.
- [Independent checker](../scripts/check_engine_case.py) derives poses from firing order and transforms the exported triangles. FCL found zero intersecting mechanism-to-case pairs in 360 one-degree samples. The fixed main shells need one test. The old comparison uses the starting pose only.
- This discrete surface test can miss an event between samples or a fully enclosed solid. It gives no operating clearance, thermal growth, oil film or load guarantee. The [original sweep](../dist/crank-report.json) measures vertex-to-surface distances as upper bounds on the true minimum.
- Browser regressions cover six TDC/BDC pairs in firing order, bank switching, the case modes, part selection, direct links, downloads and navigation. Chrome uses 1350, 390 and 1024 px for the engine and 1350 and 390 px for anatomy. Device and headset testing remain open.
- The [material inventory](../dist/materials.csv) covers 15 GLBs, 161 material slots, 138 images and 1,654 mapped geometries. A mapping check cannot establish photographic accuracy.

## Reproduce from the repository root

Use Blender 4.5, Python with the existing motion dependencies including numpy, trimesh and python-fcl, Node dependencies and Chrome with playwright-core and http-server. Keep the raw exterior GLB available locally for the comparison. Blender generation uses isolated background scenes.

```powershell
$b = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
& $b -b --factory-startup --python-exit-code 1 -P blender/scripts/ez36_internals.py
& $b -b --factory-startup --python-exit-code 1 -P blender/scripts/ez36_case.py
& $b -b --factory-startup --python-exit-code 1 -P scripts/check_crank.py
python -B scripts/check_engine_case.py
python -B scripts/audit_materials.py
npm.cmd run build
npm.cmd test
node scripts/test-engine.cjs
node scripts/test-anatomy.cjs
```

## Next work

Keep [06-A through 06-C](phase16.md) open. Prioritize independent station measurements, then reconcile deck and head registration. Preserve this experiment as the comparison when revising the installed case. Repeat the Phase 05 coupled checks after any installed geometry changes. Timing drive and oil pump work can then use that registration. [Crankshaft replacement](crankshaft-roadmap.md) still needs validated service evidence and a separate procedure.
