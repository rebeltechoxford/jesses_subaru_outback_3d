# Phase 06 · Case bolt travel and socket access

20 December 2026 · February 2010 US Outback 3.6R Limited · Engineering preview

[M4 inlay](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=main&seat=M4.high&view=head&travel=238#engine-crank) · [M7 plain washer](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=main&seat=M7.low&view=head&travel=238#engine-crank) · [Socket envelope](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=main&seat=M7.low&socket=1#engine-crank) · [Upper bolt U5](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=upper&seat=U5&travel=180#engine-crank) · [Case overview](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?case=assemble&stage=main&seat=M7.low&travel=99&view=block#engine-crank) · [Fit report](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/case-install.json)

## Using the model

Crank install now places fourteen transverse stacks and five upper bolts between RH case closure and the rear seal. Section follows each bolt along the bore. Head exposes the washer and rubber inlay or the plain M7 washer. Case shows the other seated stacks. Socket OD shows a translucent 18.5 mm outside envelope. Upper labels run front to rear and imply no tightening order.

Open **Crank and pistons → Crank install**. Stages 3 and 4 are independent fit studies. Choose a station, scrub **Travel** or use **Near seat** and **Seat**. **Next** follows the illustration numbers for the transverse group and the model labels for the upper group. Choosing **Socket OD** seats the selected stack for the access check. Moving the slider leaves the probe view. The blue cylinder is the outer boundary of a clearance test. The head is visible through it.

The section and head views use a 16 mm deep slice cut through the selected axis. The cut extends 24 mm above and below that axis in vehicle Z. Its planar ends are inspection cuts. Both views use a half washer so the inlay can be inspected. The other locations can be selected from the same lists. The whole case view restores complete washers, the crank and both banks. The final seal study now includes all 45 pieces of hardware.

## Drawing cross-check

The 2010 H6 service manual [ME-03432](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=210) identifies the fourteen transverse positions and [ME-03433](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=212) marks the five upper locations. [Subaru 104-H6 page 73](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=73) distinguishes the rear two washers. [Photo 221](https://www.submariner.org/thepno95/Documents/Subaru%20H6%20Technician%20Reference%20Manual.pdf#page=74) shows the split casting. The probe size, approach distances and fit numbers come from the reconstruction.

Read the two rows with the engine front toward the right as in ME-03432. The installation numbers differ from the disassembly drawing. The [crosswalk](phase06-case-bolts.csv) supplies the two numbering schemes. The model uses the later [installed seat corrections](phase06-case-joint.md) for geometry.

| Transverse row | M7 | M6 | M5 | M4 | M3 | M2 | M1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| High | 14 | 8 | 6 | 1 | 3 | 9 | 11 |
| Low | 12 | 10 | 4 | 2 | 5 | 7 | 13 |

M1 through M6 use twelve modeled sealing washers and twelve inlays. Both M7 positions have plain washers. The five flanged upper bolts use the previously reconstructed [upper joint](phase06-upper.md). Their dimensions, drive form and actual variant still need measurement.

## Reproducible checks

All 18,087 sampled positions passed in the stripped case. Moving each bolt sideways by 0.35 mm produced interference at all 19 sites. The minimum modeled socket gap was 0.240 mm for the main group, 0.589 mm at U1–U4 and 1.950 mm at U5. Both 3,640-state coupled sweeps returned zero wheel contacts and minimum gaps of 94.355 and 84.7503 mm. Build, local and Site regression suites, 57 Blender key positions and Chrome at 390, 1024 and 1350 px passed.

- Run `python scripts/check_case_install.py` in the geometry environment. It loads the exported case, engine, crank internals and seam. It checks the drawing IDs, axis centers and washer kinds against the actual exported hardware. Each tip starts at crank-local X = −210 mm. Fourteen transverse stacks translate 238 mm in 953 positions each. Five upper bolts translate 237 mm in 949 positions each. The path includes the seated endpoint.
- Every 0.25 mm before the endpoint, test the whole stack against candidate meshes in the joined case, including nearby webs, ribs and other installed stacks. Upper bolts are absent during the transverse study. At the seat, verify bearing contact and test positive solid overlap against the stripped assembly and corresponding installed casting, deck and iron. The acceptance threshold is 0.01 mm³ per checked pair. The displaced controls produced at least 11.59 mm³ of modeled intersection.
- The 96-sided socket envelope reaches from X = −210 mm to the head shoulder at X = −107.15 mm or −39.95 mm. It excludes its own stack. The more finely divided probe gives slightly different surface gaps from the earlier 64-sided check. No socket interior, extension angle, handle, glove, thread rotation or preload is tested. The smallest modeled clearance should be treated as a measurement priority.
- Run `python scripts/case_install_sections.py` after the path check to generate the local sections. Positions are stored relative to the station in integer micrometres for compactness. This encoding does not establish physical accuracy.
- Run `python scripts/engine_motion.py` and `python scripts/check_support_sweep.py` for the installed vehicle. The coupled reports remained unchanged. Run `npm run build`, `npm test`, `node scripts/test-crank-assembly.cjs` and `node scripts/test-crank-lift.cjs` for the bundle, station transforms and browser paths. Touch is emulated in Chrome.
- The live Blender scene **BR | EZ36 case fastener checks** has 128 meshes and 19 markers, with one 61-frame interval per independent approach. The start, midpoint and endpoint were checked for each stack. Frame 697 shows the M7 low approach. The scene stays in the live Blender session. The Git files hold the geometry, path data and viewer.

## Release limits

The straight rigid paths assume a supported bare case. Verify the actual socket, engagement, washer stack, inlay compression, thread profiles and tightening stages before service use. Installed accessories obstruct four upper paths in the earlier check. Phase 16 retains the M7 thrust discrepancy, seal and guide dimensions, pressure wall, mount contacts, six blocked rod tool paths, physical device validation and expert review. The Phase 03 watchlist remains open.

Next in Phase 06, inspect the rear seal guide and installer against ME-00570 and tool photos. Check how the guide locates on the shaft and how the driver reaches the joined housing. Study reach and clearance independently of lip deformation. Keep unknown dimensions explicit. Continue the Phase 06 acceptance review before starting Phase 07. Document and pause if the remaining checks require physical evidence or expert review.
