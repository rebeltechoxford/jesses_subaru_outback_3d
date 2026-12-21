# Phase 06 · Crankshaft installation into the stripped case

The [rear seal tool study](phase06-seal-tools.md) adds guide, fastener and installer travel to the final stage. Tool dimensions and lip behavior remain unverified.

The [case bolt study](phase06-case-install.md) adds two stages between RH closure and seal installation. The original three-stage results below describe the stripped mechanism. The seal view now includes the fitted fasteners.

20 December 2026 · February 2010 US Outback 3.6R Limited · Engineering preview

[Crank install](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=shaft&travel=0#engine-crank) · [LH web minimum](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=shaft&travel=74.25#engine-crank) · [RH approach](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=case&travel=186.5#engine-crank) · [Rear seal contact](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=seal&travel=34.5#engine-crank) · [Seated model](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=seal&travel=44#engine-crank) · [Fit report](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/crank-assembly.json)

## Inspect the assembly

Choose **Crank and pistons → Crank install**. Scrub **Travel** toward the seated pose. **Near seat** jumps to the approach, **Seat** moves to the endpoint and **Next** opens the next independent study. The stage list also works directly. Orange highlights the bearing halves, then the incoming seal. Tap a shell for its identity and modeled seat gap. Stage changes do not mark a real repair complete.

Crank install uses three separate studies. The crank approaches seven LH shells with the RH bank and seal absent. The RH bank carries its seven shells to the joint. A new rear seal approaches the joined case after the assumed fastening stage. The seal was present during case separation in the earlier removal study. Simply replaying that sequence backwards would introduce it too early.

The 2010 US H6 service manual [ME-101](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=209) identifies the supporting half, [ME-102–103](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=210) shows the joint and transverse pattern, and [ME-104](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=212) places the new seal after the fasteners. [Subaru 104-H6 photos 219 and 220](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73) show the exposed shaft and its throws. These references establish sequence and identity. The model supplies all travel distances and reported gaps.

## Geometry checks

The [assembly checker](../scripts/check_crank_assembly.py) reads the exported engine, case, internals and seam assemblies. It reuses the [removal study](phase06-lift.md) part list and checks the installation paths independently. The crank is held at the model's zero-degree pose. Negative crank-local X points up on the bench and positive Y points aft. Every component starts from its installed transform. The checks sample a rigid translation in 0.25 mm increments including endpoints.

| Stage | Visible parts | Samples | What stays fixed |
| --- | ---: | ---: | --- |
| 120 mm crank descent | 56 | 481 | 27 LH parts, including the original seven shells |
| 240 mm RH approach | 83 | 961 | LH group and all 29 shaft parts |
| 44 mm seal approach | 84 | 177 | Both joined halves and the crank |

The RH and LH meshes remain on opposite sides of the split plane. Triangle checks compare the shaft to each bank throughout approach. Minimum surface distance is sampled separately across all twelve webs. The rear web of throw 6 comes within 0.039994 mm of the modeled thrust faces. The reported samples are 45.75 mm above the LH seat and 53.5 mm before RH closure. A distance sampled from the current mesh cannot establish manufacturing tolerances, oil film thickness or a unique physical minimum.

For the seal, the checker selects candidate solids using the full swept bounds and compares their intersecting volumes against 0.001 mm³. The largest pair volume was 0.00000288 mm³. The rigid surfaces touch both rear housing halves, then the shaft outlet and both casting faces. Contact is classified within 0.001 mm. The preview assumes the case is already secured and omits the ME-00570 tooling. Printed dimensions, dynamic seal behavior and oil tightness require separate evidence.

Negative controls displaced each journal 0.1 mm into its corresponding bearing half. All fourteen intersected. Moving the seal 0.5 mm toward the LH housing also caused interference, about 293.34 mm³.

## Reproduction

- Run `python scripts/check_crank_assembly.py` in the project's geometry environment. Inspect [crank-assembly.json](../dist/crank-assembly.json) alongside [crank-lift.json](../dist/crank-lift.json).
- Run `python scripts/engine_motion.py` and `python scripts/check_support_sweep.py`. These check the installed vehicle. The stripped engine on the stand is a separate view. The coupled sweep outputs were unchanged.
- Run `npm run build` and `npm test`. The viewer test compares each visible group, bank membership and frame transform at every sample. Run `node scripts/test-crank-assembly.cjs` and `node scripts/test-crank-lift.cjs` with Chrome and Playwright available. These cover stage controls, direct links, transitions, reset and original removal views. Touch was emulated.
- The live Blender scene **BR | EZ36 crank installation** uses the same 84 parts. The imported bounds were matched against all 84 source boxes. Frames 1–481 lower the shaft, 482–1442 bring in the RH assembly and 1443–1619 show the seal. Checked visibility and selected translations at frames 1, 298, 481, 482, 1228, 1442, 1443, 1581 and 1619. Frame 298 is the LH minimum sample. The scene is in the current Blender session. The repository stores the source meshes, transforms and test data.

All 1,619 assembly samples passed at 0.25 mm steps. The closest sampled web gap was 0.039994 mm from the rear web of throw 6 to each M7 shell. Both housing halves first contacted the rigid seal at 9.5 mm remaining, the outlet at 9.25 mm. All 15 deliberate offsets produced interference. Both 3,640-position coupled sweeps reran with zero wheel contacts and minimum gaps of 94.355 and 84.7503 mm. Build, milestone tests, Site checkout and 390, 1024 and 1350 px Chrome checks passed.

## Release limits

Support, crank orientation, shell retention, liquid gasket, fastener installation, seal guide, driver and lip deformation remain outside this study. The 0.04 mm M7 gap is a modeled separation. Confirm thrust location, actual clearances, rear oil wall, rod tool paths, mount limits and sealing on physical parts in Phase 16. Physical device checks, synchronization, expert review and Phase 03 watchlist items remain open.

Next in Phase 06, bring the fourteen transverse stacks and five upper bolts into the assembly study between case closure and seal placement. Verify the approach and washer identities against ME-03432 and ME-03433, probe the tool envelope and keep torque sign-off disabled. Jesse authorized moving to the existing Phase 07 cooling preview only after Phase 06 passes its acceptance checks with evidence. If only physical or review blockers remain, document them and pause.
