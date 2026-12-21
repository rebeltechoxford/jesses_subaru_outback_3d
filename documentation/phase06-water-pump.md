# Phase 06 preview · EZ36D water pump and upper pan inlet

[Watch the impeller](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=impeller#engine-timing) · [Explode the pump](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=pumpStack#engine-timing) · [Inspect the recess](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=pocket#engine-timing) · [LH drive](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=LH#engine-timing) · [Open the thermostat](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?oil=thermostat&display=slice&slice=50&lift=9#engine-oil) · [Pump checks](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/water-pump.json)

## Inspection

The previous 3 mm wall blocked the thermostat outlet. Rebuilt that part of the upper pan and its front mating surface. Added a recessed pump housing, grooved orange seal, bearing sleeve, shaft seal, eight-vane impeller and six bolts to the installed model. The impeller follows the LH sprocket in reverse. The timing viewer has wet-side, exploded and pan recess views.

Open **Water pump · wet side** and press **Turn**. The pump turns opposite the crank in this estimated chain layout. The four existing drive parts and five new pump parts are visible here. The six bolts appear in **Water pump · exploded**. Choose **Water pump · pan recess** for the opening and mounting holes behind them. Depth shading helps identify the recesses. **Valve** links to the lifted thermostat. In the full model, search for water pump to isolate the fitted assembly.

In Blender, the separate inspection scene has frames 1–3 for the wet face, inspection spacing and upper pan. Orbit to the front for the recess on frame 3. The saved EngineExterior.blend is the fitted source. As with earlier passes, chain_lands.py creates the additional front casting returns on GLB export.

## Reference basis

[2010 US H6 CO-02659](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=247) locates the pump, upper pan, single shaped seal, thermostat and separate return pipe. [CO-02376 and CO-02377](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=258) give the six mounting positions and orientation relative to the drive. The [36D catalogue](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/water_pump.html) supersedes 21110AA510 with 21110AA511. [Subaru bulletin 09-83-21R](https://static.nhtsa.gov/odi/tsbs/2022/MC-10209924-0001.pdf#page=3) shows the revised pump and 21114AA100 gasket. Its wet-face photographs informed the vane count, recess, pilot, orange seal and two fastener loops. The pump fitted to Jesse’s car is unknown.

The revised orange elastomer inherits the rubber normal and packed roughness maps. The photos do not provide calibrated color, surface roughness, vane dimensions, a casting scan or a gasket cross section. The two-loop profile represents the later service part. The shaft and sleeve are simplified. The bolted joints use smooth shanks in blind bores and no individual threads.

## What passed

The 8,415-part assembly passed 82 local pump pair checks, 18 seating checks and 721 crank positions. Both gasket faces have full projected support. A 6 mm diameter gauge clears the new inlet elbow. A separate 0.98 mm gauge reaches the pump inlet from the radiator neck at 9 mm lift and stops at the cold poppet. Rechecked both 3,640-pose wheel sweeps, 50 ATF roll states, 37 valve positions and 1,982,892 textured triangles. Tested timing at 390, 1024 and 1350 pixels and the full model at 390 and 1350 pixels in Chrome.

| Check | Installed result |
| --- | --- |
| [Pump report](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/water-pump.json) | Six bolt heads and six shank ends seated. Six further housing, gasket and sleeve interfaces met. No pump pair exceeded 0.001 mm³ overlap. |
| Gasket footprint | 514.658 mm² of section. No missing projected area against either face. Shifting the gasket 1.5 mm generated 252.710 mm³ interference. |
| Water and oil separation | A 1.23 mm thick test shell around the inlet and chamber left 0.0000114 mm³ uncovered out of 7,401.66 mm³. Removing the chain land left 531.533 mm³ unsupported. This is a local modeled wall test. |
| Rotation | Minimum modeled gaps of 0.013323 mm at the journal, 1.600012 mm from impeller to housing group and 0.778245 mm from drive spindle to housing group. Moving the impeller off axis by 0.35 mm created 19.184 mm³ interference. These values describe the tessellated model and are unsuitable as rebuild tolerances. |
| [Front casting returns](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/chain-lands.json) | Six previous ports retained. Six new fastener holes and a 1,283.83 mm² pump opening. Chain perimeter missing area stayed below 0.001 mm². The export leaves a 0.04 mm transition lip to avoid coincident triangles. |
| [Thermostat report](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/thermostat-fit.json) | At full test lift the small gauge reaches the side lobe via the space around the cage. At cold it meets the poppet. This route demonstrates connectivity only. |
| Vehicle | Both wheel sweeps retained minima of 94.355 and 84.750 mm. The separate 5AT line comparison still has 2.196 mm modeled clearance to the timing cover. Seven straight pan tool approaches remain restricted. |
| Export | 1,220 exterior meshes, 2,795 engine meshes with internals and drives, 8,415 installed components. Material audit covered 233 slots and 1,919 mapped meshes with positive UV area. |

The driven spindle and impeller are separate exports. Their axes and rotation were compared at each integer crank degree from 0 through 720, accounting for the different object origins. The spindle stops 0.020 mm short of the modeled journal end to avoid coincident faces in the exports. The bearing fit, seal compression, fluid flow and engine roll are estimates. The two existing flagged mount cases remain on the watchlist.

## Next connection

The discharge to the water jacket and the separate return pipe remain unfinished. The casting, vane angles, gasket profile, sleeve, bolt seats and modeled 0.020 mm split between shaft exports need physical checks. The split is a rendering allowance. No coolant flow or seal performance has been verified. Keep the seven pan access restrictions, cooler pad gap, mount and hose motion, crank measurements, device tests and expert review open. Phase 07 remains locked.

Next in Phase 06, verify the pump discharge path to the jacket bridge, then trace CO-02659 items 7–9 separately from the oil cooler hoses. Four trial paths reached the jacket core but crossed the pump back wall and the gallery sleeve. Preserve oil separation and repeat the installed checks. See documentation/phase06-water-pump.md for coordinates and the rebuild order.

The model probes used crank-local millimetres. From the side lobe at (83, −170, −146.887), test a 4.2 mm radius path through (83, −149, −142) toward the LH jacket bridge at (87, −73, −142). The trial entered the jacket core by 383.10 mm³ but intersected the pan by 167.90 mm³ and oil.gallery.0 by 178.88 mm³. Three alternate bends at X 83 or 87 and Z −146 or −142 also hit both solids. These are geometry experiments. No outlet was cut. Identify the fluid behind each wall before changing either solid. Check all 28 gallery cores, pressure and drain isolation, and support for the new wall. The current pump guard assumes a closed back until an independently checked outlet replaces that region.

## Rebuild and check

1. Keep the staged pre-pump upper pan and thermostat seat from the [cooler water study](phase06-water.md) in .work/water06/water.json. Run `python scripts/water_pump.py`.
2. Use Blender 4.5 with `--background --factory-startup --python-exit-code 1 --python blender/scripts/water.py -- --water-pump`. Apply `chain_lands.export(p,p)` to the staged .work/pump06/new/ez36.glb. Compare all other solids before promoting the GLB and EngineExterior.blend. Run `node scripts/pack-engine.cjs`.
3. Run the Python checks check_water_pump, check_thermostat, check_water, check_chain_lands, check_engine, audit_materials, check_oil, check_wet_fit, check_cooler, check_timing_fit, check_engine_case, check_installed_access, check_sump, check_pan_install, check_pan_mounts, check_case_windows, engine_fit, engine_motion, check_support_sweep and check_atf. Check the rotating assembly in background Blender with scripts/check_crank.py. Regenerate the cooler sections with scripts/cooler_cuts.py.
4. Run `npm run build`, `npm test` and the test-timing, test-anatomy and test-cooler browser scripts. Verify the packed Sites checkout against dist and run its tests before a private preview release.
