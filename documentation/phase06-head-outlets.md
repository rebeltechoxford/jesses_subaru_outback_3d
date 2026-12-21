# Cylinder head outlets, upper hoses and heater supply

Phase 06 preview · February 2010 US 3.6R Limited · 21 December 2026

[Both head outlets](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot#engine-timing) · [LH](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot&headView=LH#engine-timing) · [RH](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot&headView=RH#engine-timing) · [Temperature sensor](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot&headView=sender#engine-timing) · [Heater supply](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot&headView=heater#engine-timing) · [Bore probes](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot&headView=probe#engine-timing) · [Fit report](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/head-outlets.json)

Replaced the provisional rear crossover with two front cylinder head outlets, separate molded upper hoses and four clamped sleeves. The rear chamber now supplies the heater. The upright coolant temperature sensor seats on a separate washer at the LH outlet. The new viewer shows the plumbing against the belt drive and isolates each connection.

## How the references changed this model

Subaru [CO-02604](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=249) and [CO-02605](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=265) show separate LH and RH upper hoses. [CO-02609](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=248) distinguishes the heater supply, sensor and gasket. [FU-05055](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=27) locates the upright sensor beside the compressor. [104-H6 figure 232](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=80) shows the separator and parallel head and cylinder paths. Compared [front view with hoses](https://jdmenginedirect.com/cdn/shop/files/IMG_9460_1024x1024.jpg?v=1709308250), [exposed outlet pair](https://dmvjdmdepot.com/cdn/shop/files/2010-2011-2012-2013-2014-subaru-outback-engine-ez36-36l-h6-ez36r-jdm-motor-475095_2048x.jpg?v=1739923780) and [45161AJ080 hose](https://www.subarupartsdeal.com/parts/subaru-hose-radiator-inlet~45161aj080.html). The donor engines are visual references only.

The two disconnected front necks are visible on either side of the accessory drive in the exposed-engine photograph. The photograph with hoses shows the long RH bend crossing toward the center. The preliminary model joined the two upper hoses and ran them over the intake to the rear of the engine. That connection was unsupported. Removed p07.header, p07.LH.header and p07.RH.header. The existing cooling preview is now registered to the revised engine. This is an engine correction within Phase 06.

The previous water gallery penetrated the LH case by 3,935.75 mm³, the outlet by 3,568.33 mm³ and the horizontal sender by 1,362.59 mm³. The bead and outlet also shared 1,097.65 mm³. The sender and plug shared 487.15 mm³. The replacement assembly uses hollow fittings and separate seating faces. The gallery, water outlet and bead IDs now refer to the heater supply only. Its pipe ends under the existing heater hose. The [separate heater return](phase06-heater-return.md) still meets the thermostat.

## Installed checks

The 8,429-part assembly passed the local screen of 245 pairs and 25 joints. Both 1.6 mm head probes and the 3.4 mm heater probe reached the coolant core. A first LH hose trial hit the fan wiring at +3°. After changing its curve, 100 flex samples cleared with a minimum 6.01 mm to the wiring and 6.51 mm to the belt. Engine, support and ATF sweeps each passed 3,640 poses per tested axis. Both fans cleared 360 positions. Timing passed 721 crank angles, the Blender crank study passed 4,326 samples and the independent case sweep passed 360 poses. Chrome, local and Site checkout tests passed. The Blender MCP connection timed out. Verified four inspection frames in Blender 4.5 and opened them in a separate window to preserve the original scene.

| Quantity | LH, compressor side | RH, steering side |
| --- | ---: | ---: |
| Estimated head port X, Y in crank-local mm | 210, −154 | −215, −172 |
| Estimated spigot tip X, Y, Z in mm | 219, −280, 133 | −248, −280, 146 |
| Hose centerline at rest | 286.08 mm | 319.06 mm |
| Minimum sampled centerline radius | 31.19 mm | 35.49 mm |
| Smallest gap to moving belt envelope in the roll study | 6.82 mm | 6.51 mm |
| Smallest gap to fixed surroundings | 6.01 mm, fan wire | 17.83 mm, fan jumper |
| Change in path length over the two axes | −15.45 to +16.37 mm | −18.52 to +18.90 mm |
| Nearby meshes screened | 184 | 257 |

The sampled angles run from −3° through +3° in 0.25° steps about the crank and the estimated support line. The radiator sleeves stay fixed. The other collars and clamps follow engine rotation. A smooth blend along the curved span estimates wall motion. The belt stays seated. This test excludes belt release, elastic contact, fluid loading and thermal expansion. The first LH route reached the fan power lead at +3° about the crank. Moving the bend rearward cleared that trial. Real deformation and the installation path require further checks.

The largest joint gap in the local study was 0.04487 mm at a clamp. Maximum shared solid volume was 0.0006313 mm³ against a 0.001 mm³ mesh tolerance. These are numerical modeling checks. Clamping preload and compression remain unknown. Both head probes end at the radiator mouths. The existing tank walls and the heater matrix interiors were outside this test. All three probes intersected only the coolant space among 31 registered gallery and passage volumes. Moving them 7 mm sideways produced metal interference in every control.

The negative-space audit now counts five cooling openings, 35 pressure openings and four drains in eight castings. It found no shared volume between circuits and no display-core contact with 2,802 other engine meshes. The coolant display volume was 451,250.28 mm³ against 451,250.69 mm³ removed. An initial flat trim lost about 13 mm³ at the sloping LH roof. The updated display follows both casting faces. The figure 232 separator and the block restrictions are still estimates. No coolant distribution or pressure drop has been calculated.

## Inspection and reproduction

1. Start with 0aafc1d. Copy the original ez36.glb and unpacked cooling07.glb to .work/hot06/old. Retain the original station06 passage and head inputs. Set PYTHONPATH to the project dependencies and scripts directory.
2. Run `python scripts/hot_outlets.py`. In background Blender 4.5, run blender/scripts/water.py with `-- --hot-outlets` and blender/scripts/cooling07.py. Run `chain_lands.export(p,p)` on .work/hot06/new/ez36.glb. Compare the staged GLBs against their inputs. Nine retained exterior meshes changed, including the two regenerated head lands. Three new engine meshes replace the three retired cooling pipes in the installed count.
3. Promote EngineExterior.blend, Cooling07.blend and the two corresponding GLBs together. Run `node scripts/pack-engine.cjs` and `python scripts/register_system.py cooling07`. Run scripts/check_passages.py, blender/scripts/ez36_passages.py in background Blender and scripts/check_wet_fit.py in that order. Keep the head extension cutters separate from the earlier baseline.
4. Run scripts/check_hot_outlets.py for [the raw pose results](../dist/head-outlets.json). Repeat check_chain_lands, check_engine, check_accessories, check_water, check_water_pump, check_thermostat, check_return_pipe, check_cooling07, check_systems, check_hvac12, check_electric11, check_drive10 and check_installed_access. Recheck the sump, pan mounts and approach, cooler, case windows, oil, timing, crank, engine fit, engine motion, supports and ATF. Audit materials. The 1,936 mapped geometries contain 2,223,584 mapped triangles. The global 2,040 contact candidates include intentional fits.
5. Run the viewer build and regression tests after regenerating the reports. The timing study loads the 16 registered upper-hose parts on demand from the cooling pack. The Engine panel can still display its own fittings without the pack. Chrome timing, drive, anatomy, cooler and Cooling subsystem checks covered desktop and phone widths. Timing and cooler also ran at 1,024 px. The physical devices and headset remain untested.
6. The local inspection file .work/hot06/Head-outlets.blend has frames for the accessory drive, hoses and castings, heater supply and passage gauges. The four visibility counts are 331, 21, 3 and 3. Local photos and intermediate assets remain outside the release.

## Remaining evidence

Phase 06 remains open. The paths and hose sections are estimates. The RH riser is particularly narrow. Verify the actual separator, head castings, sender and connector, spring clamps, hot hose motion and radiator entrances. The largest modeled change in hose length was 18.90 mm. A clear route does not establish acceptable strain, flow or sealing. Retain the crank, access and mount watchlists.

Next in Phase 06, follow FU-05055 and the engine wiring diagrams from the LH coolant sender to its connector and harness. Compare the shell, keying, wire colors, loom and access with parts photos. The current plug is a simplified envelope. Check its pull path against the compressor, belt and fuel crossover before adding the lead. Keep the heater preheat branches and full separator review open.
