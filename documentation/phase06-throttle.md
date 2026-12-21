# Throttle body and preheater inspection

Phase 06 preview · February 2010 US Outback 3.6R Limited · 21 December 2026

[Throttle study](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot&headView=throttle&plate=35#engine-timing) · [Plate and shaft](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot&headView=throttle&air=shaft&plate=80#engine-timing) · [Coolant ports](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot&headView=throttle&air=ports#engine-timing) · [Installed comparison](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=headsHot&headView=throttle&air=installed#engine-timing) · [Fit report](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/throttle-fit.json)

The 14 installed throttle pieces have eight overlapping pairs. A separate 25-part comparison removes those overlaps and adds the missing flange seal, six connector pins, plate screws and two hollow preheat fittings. The original 8,442-part assembly stays in place while the hose routes are unresolved.

## Comparison

In Head outlets & hoses, choose **Throttle**. Drag the slider to move the two screws, slotted spindle and plate together. **Shaft** fades the housing, **Ports** exposes the two nipples and the blue passage probe, and **Installed** returns to the original geometry for comparison. Tap the selected button again to return to the trial assembly. This is an inspection model. It does not specify a service procedure or command range.

Subaru [FU-04915](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=5) shows the seal and four mounts. [FU-05046 and FU-05047](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=18) show the connector and hose pair. [CO-02609](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=248) marks A and C for the throttle and B for the cabin heater. [16112AA320 photos](https://brillbuy.co.uk/product/subaru-legacy-tribeca-outback-mk4-10-14-36-petrol-throttle--TFBHQkEwMDAwMDAzODIzNDM1NjU) show the six pins, two plate screws and dissimilar nipples. [A036001216 and molded 21204AB130 photos](https://e-subaru.pl/en/36l-ez36d/14503-21204ab130-throttle-body-coolant-return-hose-subaru-legacy-outback-tribeca-36l-h6-ez36d-2120486755787.html) distinguish the long hose from 8AA28. The [catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/water_pipe.html) lists 99078AA280 and clamp 092313102. Confirm applicability to this build.

The catalog drawing traces 21204 toward Fig. 035 and 8AA28 to a small branch on 14070. Both terminate at Fig. 050. A and C are destination labels. The evidence does not establish flow direction, the exact pairing to the two stubs, or either as-built hose centerline. Keep the cabin heater connection separate.

## Findings

The installed actuator penetrates the body by 5,227.43 mm³. The shaft overlaps the body, plate and actuator by 894.48, 646.71 and 271.39 mm³ respectively. The four bolt heads each enter a washer by about 12.20 mm³. The comparison uses a bored casting, slotted spindle, bolt holes, annular seats and independent motor housing. Hardware and shaft clearance are simplified. The motor, terminals and seal have no electrical or compression model.

The first straight tube hit the purge hose by 152.55 mm³. The first connector shell also clipped the intake boot. Shortening the outlet and moving its axis to Y = 222 mm cleared the static test, then hit the purge hose during support roll. The current test uses Y = 227 mm. This is a packaging estimate in crank coordinates. The reduced boot gap is checked with the boot end following the engine. Other non-engine neighbors including the purge line stay fixed for the sensitivity test. Roll and plate opening were sampled separately.

The candidate cleared 183 surrounding pairs, 91 plate angles, 50 roll positions and both 3,640-position coupled sweeps. A 1.9 mm radius probe passed through the proposed channel. Moving it 3 mm into the wall gave 585.81 mm³ interference. The closest moving plate assembly gap was 0.136 mm. Chrome checks covered 390, 1024 and 1350 px layouts.

The 25 textured meshes have 17,596 triangles with nonzero UV area. The separate Blender 4.5 scene opened visibly after the workstation restarted during inspection. The live MCP session was unavailable at restart.

The probe only demonstrates geometric continuity between the tube ends. The blue line does not assert flow or cooling performance. The assembly, materials and reference photos do not certify fit on the car.

## Reproduce

1. Create `.work/preheat06` and run `python scripts/throttle.py` with the project geometry environment.
2. Run Blender 4.5 in background mode with `blender/scripts/throttle.py`. The script reads the exterior material library and saves a separate local inspection scene and [viewer GLB](../dist/assets/throttle06.glb).
3. Run `python scripts/check_throttle_sweep.py` then `python scripts/check_throttle.py` with the cached system assets available. The sweeps replace the 14 entries in memory. The [fit report](../dist/throttle-fit.json) records both the baseline and the local trial.
4. Run `npm run build`, `npm test` and `node scripts/test-throttle.cjs`. Check the installed engine count after exiting the comparison.

Phase 06 remains open. The original 0.39 mm result assumed the purge hose was stationary at +3° about the crank. The [follow-up comparison](phase06-purge.md) places both ends on the engine and gives 1.33 mm. Check real hose deformation, port locations, bends, clamps and bracket seats before promoting the study. The illustrated 0–90° motion and the internal coolant path are estimates.

The [coolant comparison](phase06-preheat.md) traces the two proposed takeoffs and checks the four seats. Verify the actual hose assignments and purge route before merging these trials. Keep the E75 sensor, crankshaft and mount checks open.
