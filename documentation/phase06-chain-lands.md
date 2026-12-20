# Phase 06 · Chain case closure and matched cap motion

20 December 2026 · US 2010 Outback 3.6R Limited · Engineering preview

[Original underside angle](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?return=LH#engine) · [Opposite bank](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?return=RH#engine) · [Chain case inspection](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?access=seal#anatomy) · [Cap travel](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=install&scope=cap#engine-crank) · [Follow cap](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=install&scope=seat&sample=360#engine-crank)

## The gap visible from under the engine

The assembled engine showed the chains from behind because the gasket overhung the front castings. Five new cast aluminum regions support the joint at the heads, case halves and upper pan. The RH side has a relief for the filter and cup. The separate cap study shows the matched rod cap and bearing shell entering through the sump opening with both bolts absent.

The cover was open on the engine side by design. The previous check confirmed a perimeter seal against the cover but missed the opposite side of the joint. A rear underside view exposed the guides, sprockets and chain around the lower edges of the heads. Checking only solid bodies for collisions could never detect this missing metal.

[Subaru ME-03499](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=161) and [104-H6 photo 146](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=52) show the joint across the heads, cylinder block and upper pan. [ME-03545](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=162) shows the liquid gasket route. [ME-03437](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=214) and [technician photos 213–216](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=72) show the matched rod split, bearing halves and underside access. The [open crankcase photographs](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73) locate the journals and webs. The photographs do not specify the depth of the casting returns or the cap trajectory.

## Reconstructed cast surfaces

The [generator](../scripts/chain_lands.py) reads the installed cover profile and forms five regions with the original cast aluminum PBR material. They move with their parent parts in the split view. They represent cast features, with separate mesh IDs for inspection. There is no separate service plate or new physical part number. The 4 mm depth, edge rounding, split boundaries, pump clearance, shaft openings and filter relief are estimates. Their front plane is at engine Y = −181 mm, against the existing modeled RTV layer. The generator removes occupied volumes and excludes disconnected cavities behind the front plane.

Use [the section check](../scripts/check_chain_lands.py) with the installed model. It samples the film at its midplane and the supporting surfaces 0.02 mm behind the joint. The calculation uses polygon areas from the actual exported triangles. Removing the five additions reproduces 7,866.38 mm² of unsupported area in a 9,245.07 mm² projected film. With the additions the residual falls below 0.001 mm². Six openings larger than 0.01 mm² remain in the projected interior, at the crank nose, pump drive and four camshafts. The [support report](../dist/chain-lands.json) retains nearby pairs, including small residuals at triangulated mating surfaces. No moving shaft or chain is used as a plug. Oil retention under pressure, internal bead continuity and actual tolerances require physical review.

The first version cut cup clearance to 0.630 mm. A tapered recess on the RH underside now clears the 86 mm cup envelope without undercutting the projected film. Across 310 initial samples the filter reached a minimum 3.1344 mm to the new head land. The tightest cup gap remained 2.5505 mm at the timing cover in the 601-sample test. The 794-sample switch route still reaches a modeled 2.0 mm minimum. The 119-location alternative switch survey now records both the RH crankcase and upper pan flange at the rejected photograph-derived position. The installed switch location did not move.

## Matched caps at the installation angle

In **Piston install**, choose **Cap travel** for the section, or **Follow cap** to track a particular shell. The pin is orange. The journal, web and case readings describe the moving pair of meshes. The motion starts with the rod seated on its pin. The two fasteners are absent. Returning to the main installation timeline keeps the fitted fastener snapshot separate.

The [cap travel check](../scripts/check_cap_travel.py) uses the same six crank angles as the [piston installation](phase06-piston-installation.md) endpoints. Earlier cylinders follow the installed crank. The cap and cap-side half bearing share their original orientation. A straight move along the split normal reaches the opposite casting after 65 mm on cylinder 2 and 97.75 mm on the other five. A second deliberate fault turns too early and strikes each pin. Neither path is shown as a successful installation.

The inferred route first rises 180 mm from below the open sump in 0.5 mm increments, then moves 35 mm along the split normal in 0.25 mm increments. It assumes external support. The 501 sampled poses per station clear both block representations, the case hardware, crank and neighboring assemblies. Coincident rod faces belong together at the last sample. The five new casting regions lie outside the entire axial extent of the traveling cap. Minimum distances were 4.10 mm to the installed case and hardware, about 0.10 mm to a web, and 0.017 mm to the pin at seating. These values describe mesh separation and cannot determine bearing fit. See [sample distances and fault witnesses](../dist/cap-travel.json).

## Release checks

The projected unsupported gasket area fell from 7,866 mm² to under 0.001 mm². The openings for four cams, the crank and the pump remain. The filter cup clears by 2.55 mm in 601 samples. The timing check covered 721 angles and both 3,640-pose sweeps returned zero wheel-group contacts. All six straight cap paths hit the case. The estimated two-stage path passed 3,006 poses. Both underside angles and cap controls were checked at 390, 1024 and 1350 px.

The 1,210 exterior occurrences passed face, volume and attachment checks. The installed engine now contains 2,785 meshes before system replacements. There are 2,266 candidate exterior contacts including the intended mating surfaces. The material audit checked 1,909 mapped geometries and 1,876,044 textured triangles across the main asset set. The two coupled wheel sweeps reached minima of 94.355 and 84.7503 mm. The separate fixed structure checks still flag the clevis at ±2.247°, the brake pipe at −2.9039° and the motor bridge at +1.451° under the respective modeled rotations.

The Blender review scene is **BR | EZ36 chain case returns**. The original model and guide scenes remain available. After a fresh Blender export run the generator before packaging. A Sites checkout carries the losslessly compressed engine.

```powershell
python -B scripts/chain_lands.py
npm run build
python -B scripts/check_chain_lands.py
python -B scripts/check_engine.py
python -B scripts/engine_fit.py
python -B scripts/check_engine_case.py
python -B scripts/check_timing_fit.py
python -B scripts/check_valves.py
python -B scripts/check_oil.py
python -B scripts/check_cover06.py
python -B scripts/check_installed_access.py
python -B scripts/check_extraction.py
python -B scripts/check_cap_travel.py
python -B scripts/engine_motion.py
python -B scripts/check_support_sweep.py
python -B scripts/check_mount_limits.py
python -B scripts/audit_materials.py
npm test
node scripts/test-chain-lands.cjs
node scripts/test-insertion.cjs
node scripts/test-timing.cjs
node scripts/test-engine.cjs
```

Phase 16 needs measured casting profiles, internal seal routes, filter relief and independent oil containment review. The support test measures projected area only. Nominal mating faces have small mesh residuals below 0.02 mm³ per pair. The cap path assumes a stripped, supported engine. Bolt and hand access remain unverified. Six E12 paths remain blocked at the paired removal poses. Keep M7 thrust, fixed mount contacts and the Phase 03 watchlist open.

Next in Phase 06, check the twelve rod bolts separately at the six installation endpoints against the cap recesses, crank webs and case. Distinguish actual shank travel from socket clearance at the earlier paired removal angles. Keep the cap and bearing identity tied to the rod tray. Do not claim service readiness or advance to Phase 07.

[Crankshaft roadmap](crankshaft-roadmap.md) · [Phase 16](phase16.md)
