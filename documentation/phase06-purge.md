# Manifold purge valve and throttle clearance

Phase 06 preview · February 2010 US Outback 3.6R Limited · 21 December 2026

[Purge valve](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=purge#engine-timing) · [Old hose motion](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=purge&purge=roll#engine-timing) · [Clearances](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=purge&purge=gap#engine-timing) · [Bolt access](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=purge&purge=driver#engine-timing) · [E4 contacts](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=purge&purge=copper#engine-timing) · [Fit report](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/purge-fit.json)

The earlier 0.39 mm gap came from holding the original manifold hose fixed while the proposed throttle rolled. With both ends attached to the engine, that gap stays at 1.33 mm. A separate 22-part purge assembly now gives 5.42 mm from its nipple to the trial throttle flange and 9.16 mm from hose B to the flange. Compare both roll assumptions, trace the two passages and inspect the E4 terminals and copper. The installed model stays unchanged.

## What to inspect

- **Fit** shows the manifold, runner, throttle stay, EGR, loom and [throttle comparison](phase06-throttle.md) around the valve. The pipe support and saddle are trial shapes. Leaving the study restores the 2,825 visible pieces in Engine · assembled.
- **A · Pipe** follows the evaporative line to the local pipe end. Tap again for the axial tool test. **B · Inlet** follows the other hose to the intake manifold.
- **Gap** alternates between the nipple and the hose. The orange segment connects the two closest points on the meshes.
- **Roll** holds the throttle in view. Switch between Fixed and Mounted and scrub either axis. This compares the original hose against the proposed throttle.
- **E4** shows a blue two-way plug with pin 1 yellow/blue and pin 2 red/green. Tap again to see separate terminals, seals and copper cores. Wire gauge, contact section and receptacle geometry are estimates. The extension ends at the installed loom. No valve coil or operating mechanism is modeled here.

## Evidence and limits

2010 US [FU-04653](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=2) identifies parts 6–9 and pipe assembly 12. [Manifold removal](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=25), [EC-02614](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=90) and [FU-02133](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=38) support engine attachment, destinations and the EGR motion assumption. [WI-25520](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page=141) and the [engine harness legend](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page=245) identify blue connector E4 and the YL and RG circuits. The [BRF underside photo](https://store.shopping.yahoo.co.jp/zipapngauto-dc-shop/2657sb020-b1.html) shows the pipe and loom arrangement on another EZ36. The [US parts catalog](https://parts.subaruonlineparts.com/v/2010/subaru/outback/emission-control--switches-solenoids-and-actuators) lists 16102AA500. Neither reference provides dimensions for this car.

EC-02614 labels A to the evaporation pipe and B to the inlet. The installed view guides the upper mounting ear and the order of the ports. The bench illustration EC-02562 is schematic and the fore/aft routing needs a direct rear photograph. The trial bends A up toward the local pipe and loops B down to a proposed nipple under the flange. The factory view shows a descending A and a lateral B. The simplified plenum and pipe locations prevent treating this comparison as a factory route. Do not use it to identify hoses for service.

## Measurements on the model

Eleven original overlap flags. No replacement pair over 0.001 mm³ in 184 nearby external and 231 internal checks. All 30 seats within 0.157 mm. Two clear 1.38 mm radius probes with blocked offset controls. Both roll axes sampled at 25 angles each. Both 3,640-pose wheel sweeps clear. Chrome checked at 390, 1024 and 1350 px. Local and Sites checkout tests passed.

| Test | Observed result |
| --- | --- |
| Stock geometry | 11 pairs above the reporting threshold among four simplified originals and their neighbors. The [report](../dist/purge-fit.json) retains their IDs and volumes. Some are joints between solid proxies. |
| Trial at rest | Maximum internal overlap 0.0000058 mm³. Largest seat gap 0.156571 mm at a seal. The 184 external checks use overlapping bounding boxes in the original assembly after excluding superseded parts and sheet references. The 25 proposed throttle pieces are evaluated separately by closest surface distance. |
| Bores | A and B each clear a 1.38 mm radius probe up to the modeled ends. A 2.8 mm sideways shift produces 69.29 and 246.86 mm³ of material overlap respectively. The tightest modeled centerline radii are 9.70 and 13.25 mm. Hose compliance and minimum permissible bend radius are unknown. |
| Bolt approach | An estimated 8.15 mm radius socket and 5 mm radius shank overlap A by 220.42 mm³. Removing the hoses from this local test clears the approach. A 7 mm radius axial envelope also clears over 31 mm. The orange overlay represents the assumed tool size. Hand access and the complete removal path are untested. |
| Roll about crank and supports | −3° to +3° at 0.25° increments per axis. Fixed original hose B reaches 0.38857 mm at +3° about the crank. Rigid engine attachment preserves 1.3322 mm. The trial nipple stays 5.4233 mm from the flange. The nearest other fixed neighbor in the local search is the blow-by hose at 11.22258 mm. |
| EGR sensitivity | Attaching the EGR and E4 lead to the engine follows the observed mounts. Artificially fixing EGR in space generates 15 contact poses. Real lead motion and strain remain unknown. |
| Coupled steering, suspension and engine | Each of two axes covers 3,640 combinations. Minimum engine-to-wheel separation was 94.355 mm about the crank and 84.7503 mm about the support axis. These sweeps cover wheel interactions with the trial engine. Local hose checks are separate. |

Chrome passed the purge, throttle and timing suites at all three viewport widths. The GLB has 22 manifold meshes and 60,176 triangles with mapped normal and roughness detail. Blender 4.5.3 opened the saved scene in a separate visible window. The live MCP connection was unavailable. The original throttle scene and installed assets remain intact. The viewer loads the comparison GLBs on demand. Reopen online if either asset is missing.

## Reproduction

1. With the geometry dependencies and cached system exports available, run `python scripts/purge.py` then Blender 4.5 with `-b --factory-startup --python-exit-code 1 --python blender/scripts/purge.py`. The authoring file stays local under `.work/purge06`.
2. Run `python scripts/check_purge_sweep.py` then `python scripts/check_purge.py`. The second script exports the fit report and context. Both comparison GLBs must match the sweep hashes for the tests to pass.
3. Run `npm run build`, `npm test`, `node scripts/test-purge.cjs` and `node scripts/test-throttle.cjs`. The browser checks require Chrome and the project Playwright setup. Check the original timing views with `node scripts/test-timing.cjs` and direct screenshots to a local scratch folder through JOURNAL_SHOTS.

Phase 06 remains open. The trial bends differ from EC-02614. Port positions, nipple and pipe coordinates, mounting boss, bolt access, clips and wire thickness need direct confirmation. The trial ends at a pipe stub and leaves the original downstream vapor line conflicts with EGR, fuel hardware and the charge line unresolved. No strain, flow, thermal or service validation. Keep both candidate assemblies separate.

The [follow-up preheat comparison](phase06-preheat.md) tests both takeoffs. The original valve and vapor hose obstruct those trial paths. Confirm the actual routes and supports before adopting either assembly. Keep the crankshaft acceptance checklist and Phase 03 watchlist open.
