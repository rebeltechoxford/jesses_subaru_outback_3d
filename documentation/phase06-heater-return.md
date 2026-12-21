# Heater return pipe and supports

Phase 06 preview · February 2010 US 3.6R Limited · 21 December 2026

[Heater return](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=heater#engine-timing) · [Connector hose](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=heater&returnView=inlet#engine-timing) · [Front mount](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=heater&returnView=front#engine-timing) · [Rear mount](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=heater&returnView=rear#engine-timing) · [Bore probe](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=heater&returnView=probe#engine-timing) · [Fit data](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/heater-return.json)

Replaced the shortcut into the hot water outlet with a separate bent heater return pipe to the thermostat chamber. Added the rubber connector, two spring clamps and two bolted supports to the installed engine. The timing viewer now offers five views of the route, hose, supports and bore.

## Drawing and photos

[Subaru 2010 US H6DO, CO-02659, items 7–9](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=247) shows the separate hose, paired clamps and return pipe. The [36D catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/water_pump.html), [14165AA090 pipe photos](https://www.subarupartsdeal.com/parts/subaru-pipe-assembly-water-return~14165aa090.html), [14165AA091 replacement](https://www.subarupartsdeal.com/parts/subaru-pipe-assembly-water-retur~14165aa091.html) and [99078AA700 hose listing](https://www.subarupartsshop.com/oem-parts/subaru-connector-hose-99078aa700) support the part selection and general shape. The drawings and photos do not establish coordinates or dimensions.

The photographs show a dark tube with an offset upper elbow and separate mounting eyes. The clamp candidate is 805922090, quantity two. Verify the revision and clamp markings on the actual car. Do not use these dimensions to fabricate parts or choose tools.

## Changes to the installed model

The previous return intersected the hot outlet by 199.79 mm³ and its own end bead by 254.15 mm³. The new run starts at the existing LH heater hose, descends behind the LH head, passes along the pan and joins a separate nipple on the thermostat chamber. The hot outlet remains separate. The oil cooler hoses retain their previous route.

- Preserved the pipe, bead and thermostat seat IDs. Added the jumper, two spring bands with ears and two sets of tabs, pads and bolts. The exterior now has 1,234 meshes and the installed model has 8,429 parts.
- Modeled the steel tube with estimated outer and inner radii of 7.8 and 6.5 mm. The connector has a nominal outer radius of 10.6 mm. A 0.002 mm radial allowance separates the clamp bore from the modeled hose. This is a mesh tolerance.
- Reworked an early 11.65 mm bend. The minimum sampled centerline radii are 20.71 mm for the pipe and 31.00 mm for the hose. These require measurements and bend limits from the part manufacturer.
- In crank-local mm, the chamber reference is (145, −124, −165) and the matrix connection is (147, 264, 128). The estimated bolt seats are (150, 94, −134) on the pan and (215, 200, 36) at the rear of the LH head.

## What was checked

Screened 219 nearby pairs, 14 interfaces and 350 rigid roll trials. A 4 mm radius probe cleared the pipe and a 0.49 mm radius probe reached the pump side across 37 thermostat positions. The smallest gap in the roll trials was 1.65 mm to the steering pressure hose at +3° about the support axis. The engine, support and ATF sweeps each passed 3,640 coupled poses. Pump and timing passed 721 crank angles. The independent case check found no contact in 360 poses. Local and Site checkout tests passed. Chrome checks covered the timing and cooler views at 390, 1,024 and 1,350 px, the full assembly at 390 and 1,350 px, and alternator, compressor and belt service at 390 and 1,050 px.

The largest residual overlap in the local screen was 0.000871 mm³ against a 0.001 mm³ limit. The largest sampled seat gap was 0.006441 mm. The 5 mm displaced probe hit the wall as expected. The narrow chamber probe cleared the moving thermostat from 0 to 9 mm lift at 0.25 mm intervals. Both probes were checked against 29 non-jacket volumes out of the 31 gallery and passage volumes. A narrow path establishes geometric continuity only. Flow area, pressure drop, thermal expansion and sealing remain unknown.

Each row holds the surroundings fixed and rotates the return assembly from −3° to +3° in 0.25° steps about each of two axes. These screens exaggerate relative motion for some components that normally move together. They exclude deformation of the attached hose. Distances below are millimetres.

| Nearby part | Static | Minimum about crank | Minimum about supports |
| --- | ---: | ---: | ---: |
| Steering plumbing | 7.93 | 7.07 | 1.65 |
| Other HVAC parts | 166.22 | 160.97 | 166.06 |
| ATF lines | 53.53 | 53.34 | 52.99 |
| Exhaust | 38.34 | 29.78 | 29.58 |
| Cooler | 27.17 | 20.07 | 20.14 |
| Starter | 9.13 | 6.30 | 3.10 |
| Emissions | 8.52 | 7.64 | 8.50 |

## Access findings

A short 7.4 mm radius gauge fits around both heads. The 8.5 mm control hits each tab. Extending the smaller gauge to 115 mm from the seat hits the LH exhaust at the front and starter at the rear. Bare fasteners cleared 31 withdrawal positions each over 15 mm. This does not establish wrench access or the order of removal.

Pan positions 3, 5, 7, 9, 10, 11 and 12 remain restricted. At 7 the LH collector, return pipe, jumper and one spring band obstruct the modeled approach.

## Reproduce the checks

1. For a geometry rebuild start with efe64e8 and the original .work/pump06/water.json from the [pump build](phase06-water-pump.md). Set PYTHONPATH to the project dependencies and scripts directory. Run `python scripts/return_pipe.py` followed by Blender 4.5 with `-b --factory-startup --python-exit-code 1 --python blender/scripts/water.py -- --return-pipe`.
2. Apply `chain_lands.export(p,p)` to the staged .work/return06/new/ez36.glb. Verify that only the three retained parts above changed and nine were added. Promote the engine GLB and EngineExterior.blend together and run `node scripts/pack-engine.cjs`.
3. From the current installed export, run `python scripts/check_return_pipe.py` to write [the clearance data](../dist/heater-return.json). Recheck the pump, thermostat, water circuit, pan mounts and installation, case windows, cooler cuts, oil, timing, crank, installed access, engine motion, support and ATF sweeps. Repeat the accessory, cooling, HVAC and material checks. The audit covered 1,933 mapped geometries and 2,214,318 mapped triangles. The global 2,036 contact candidates still include intentional interfaces.
4. Run `npm run build` and `npm test`. Run the timing, anatomy, cooler and drive browser scripts in Chrome. Compare the packed Site checkout and rerun its tests. The two packed halves supply the Site engine. The unpacked GLB stays outside that checkout.

## Open checks

Phase 06 remains open. The LH exhaust and starter obstruct straight access to the front and rear pipe bolts respectively. The new hose, clamp and pipe also block the already restricted pan bolt 7. Confirm installed access, steering hose travel, bulkhead hose flex, actual pipe bends, attachment points, port walls, sealing and hot clearance on the car. Keep the crank, mount and other review items open.

Next in Phase 06, inspect the common hot outlet, gallery junction and bead for overlapping material. Check the connection to the upper radiator hose and trace the separator and both bank paths against the cooling drawings before recutting. Preserve the pump and heater probes.
