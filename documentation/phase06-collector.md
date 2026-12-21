# Phase 06 · Collector cover bracket and blow-by hose

February 2010 US Outback 3.6R Limited · EZ36D · December 21, 2026

[Bracket and bolt B](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=retainer#engine-timing) · [Sleeve and shank](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=retainer&section=1&pose=14#engine-timing) · [Blow-by hose](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=vent#engine-timing) · [Vent section](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=vent&vent=bore#engine-timing) · [Earlier wiring collision](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=vent&vent=control&pose=end#engine-timing) · [A1 interference](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=vent&vent=a1#engine-timing) · [A1 with boot removed](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=vent&vent=a1&pose=end#engine-timing) · [Audit](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/release-fit.json)

The 45-part throttle preview now includes the boot support, a sleeved mounting ear, two drilled bosses, bolt shanks, a cored pocket and a hollow blow-by hose. Eight interferences in the previous bracket assembly were resolved in the comparison. The earlier hose contacted the E18 wire at 18 mm of pull. The rerouted hose clears it through all 25 sampled positions. The A1 gauge clears the hose after 12 mm but still hits the resonator until the boot is removed.

## How to inspect the trial

Open **Throttle access** in the timing viewer. **Mount** shows bolt B and the estimated socket envelope. Tap **Bracket** to see through the ear and the crossmember. Drag the bolt and washer together. The numbered throttle fasteners are still in **Bolts**.

**Vent** starts at the new hose. Tap **Hose** for a transparent section and a seated cyan bore gauge. Move the cuff to expose the retention bead. Tap **Bore** to compare the earlier lead collision. A red ring marks its final position. **E18** resets the comparison. Orange identifies the wiring reference, independent of the factory insulation colors.

**A1** shows the preheater clamp at the straight throttle connection. Tap **Pull**, then **Boot off**, to distinguish obstructions on the same approach. These are visibility and displacement studies. The last step hides the loosened boot assembly and requires prior removal of bolt B. The **Clips** link opens the older [coolant study](phase06-preheat.md), which uses its own boot geometry. The **Boot** tab tests two extraction paths with the vent hose parked. All motion can be reversed in the viewer.

## Evidence and interpretation

The US 2010 H6 manual shows [collector, resonator, support and vent in IN-02774](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=101) and [two bands, a bracket bolt and the blow-by connection in IN-02760/61](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=106). [The 2010–12 H6 catalog](https://www.subarupartsdeal.com/parts/subaru-boot-air-intake~14457aa540.html) identifies boot 14457AA540. The [LKQ Atracco upper and underside photos](https://www.autoparts24.at/item/D_0122_2936184/?pos=24) show the small beaded side outlet near the throttle, a sleeved ear with three ribs, a pocket under the bend, four visible bellows and a separate side chamber. They are unscaled donor photographs. The bracket profile, shared bolt axis, spigot dimensions and hose centerline are trial geometry. [WI-25520 on page WI-143](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page=141) identifies E18 as a dark gray six-position EGR connector. Its mating geometry is still missing.

The earlier [throttle access preview](phase06-release.md) had seven narrow folds, no sleeve and a solid-ended hose touching the outer wall. The new study uses four wider folds, a hollow molded pocket, three stiffeners behind the eye, a metal sleeve, the beaded vent and a repositioned side chamber. Both main duct endpoints, the manifold runner positions and the upper part of the cross-stay are inherited. The pocket and side chamber contours still need scans. The first photo establishes the side of the outlet. Neither photo determines depth, durometer or coating thickness.

Bolt B passes through the boot ear and the RH end of the bracket in this reconstruction. The LH fastener holds the other foot. A common axis through the RH foot follows the drawing and uses an existing support location. Verify against the actual support before accepting that stack. The cross-stay carries the earlier trial purge pipe support. This study has no collector cover, grommets, tightening torque simulation or thread profile.

## Installed comparison

All figures are in engine coordinates and describe exported triangles. The full installed model is retained separately. Positive X is toward vehicle LH, positive Y is forward, Z is up. Each row below compares the two sides of the original bracket assembly before relief. Volumes are in mm³.

| Original overlap | RH | LH |
| --- | ---: | ---: |
| Mounting tab with runner | 761.70 | 747.51 |
| Tab with cross-stay | 691.61 | 658.22 |
| Tab with washer | 4.30 | 1.98 |
| Washer with bolt head | 12.20 | 12.20 |

The comparison trims each support to its runner, relieves the bracket at the purge pipe support, opens two tower bores, and uses continuous shanks and separate washers. No pair exceeded 0.001 mm³ in the 1,120 static candidates. These are nearby solid candidates for the changed parts. Structures and sheet references are handled separately in the motion screens. Forty existing interfaces and fourteen additional ones were checked, including sleeve contact, runner attachment and the LH hose end.

Keeping B in place and moving the boot just 1 mm strikes the shank. Lifting the bolt and washer by 56 mm in 1 mm samples clears. Minimum sampled clearance was 0.09987 mm. A 9 mm radius socket envelope with a narrower extension was tested with open access assumed. The result does not include the ratchet arc or hand clearance.

## Independent checks on the export

- **Fasteners.** At 96 directions per plane the modeled shanks clear both tower holes by 0.100 mm, the stay by 0.440 mm and the sleeve by 0.370 mm. The five sections total 480 rays.
- **Hose.** Four stations with 96 radial directions each give 384 more samples. The minimum sampled spigot wall was 1.189 mm to three decimals and hose wall at least 2.484 mm. The sampled radial separation fell from 0.489 mm on the stem to 0.159 mm on the bead. These small display gaps allow motion. They provide no evidence of an airtight fit.
- **Vent.** A 3.49 mm radius straight gauge occupied 152.81 mm³ of the old boot. It now passes through the wall and hits the first bend if carried straight to X = 99 mm. A curved gauge following the full hose clears through to the head end. Translating it 3 mm upward creates 1,747.33 mm³ of overlap. The head port itself is outside this check.
- **Main duct.** The 64 mm probe still clears through the revised bend and throttle entrance. A 4 mm offset hits the duct, bell and casting. The resonator side probe still passes.
- **Service access.** With B removed and the hose retracted, the boot clears 268 sampled offset positions and the throttle clears 278. Both reach 180 mm lift. Straight lifts still reach the steering return at 29 and 53 mm respectively. The alternate paths assume open hood access.

## The E18 interference and the clamp

The first trial carried the free end displacement through the first bend. At 18 mm it reached the estimated E18 wire. At 24 mm the two solids shared 49.55 mm³. The comparison keeps this earlier shape for inspection. The new hose bends down sooner, runs lower beneath E18 and climbs over the LH loom. The displacement now tapers to zero at X = 170 mm. The head end stays fixed. The minimum to E18 during the 25 withdrawal poses was 18.46 mm. This trial changes both the routing and the displacement field. Actual bend strain, rubbing and springback are unknown.

The 85 mm A1 gauge overlapped the seated hose by 171.30 mm³ and the resonator by 68.39 mm³. At 11 mm pull, hose overlap was 1.21 mm³. From 12 through 24 mm only the resonator obstructed the gauge. With the boot removed and the hose held at 24 mm the same gauge cleared. This result applies only to the modeled tool shape.

The installed E18 reference enters the EGR actuator by 113.82 mm³ and the harness bundle by 195.21 mm³. The bundle junction may represent a branch. The actuator termination needs an actual socket. The wire is retained for a conservative obstacle comparison. The hose fits around this reference, which is still provisional. The throttle preheater hoses also still require compliant bead release.

## Coupled checks

Checked 1,120 static candidate pairs, 54 interfaces, 56 bolt positions, 864 radial samples and 50 roll poses. The curved vent probe and the 64 mm main path cleared. Minimum fixed clearance was 5.15 mm at the E18 lead. Both coupled wheel sweeps passed all 7,280 poses. Blender opened the separate Collector scene while live MCP remained unavailable. The build, local and Site checkout tests and Chrome layouts at 390, 1024 and 1350 px passed. All 67,454 mapped triangles passed UV checks.

The 50 local poses use two axes and ±3° with the meter held fixed. The least separation to the hood reference was 37.12 mm. Minimum clearance to the return line was 11.97 mm. The E18 minimum occurred at −3° about the support axis. The separate wheel tests move the engine and trial together. The full lateral projections overlap by 51.631 and 61.385 mm. All 3,613 high outboard intake triangles clear the spinning wheel bound vertically by at least 56.79 mm. Remaining triangles clear laterally by at least 40.07 mm. The minimum direct engine to wheel distances were 94.355 and 84.750 mm. These results cover the modeled samples and omit tire and bushing compliance.

## Reproduce

1. Run `python scripts/release_fit.py` with the project libraries. The new geometry lives in [collector.py](../scripts/collector.py). Run Blender 4.5 with `--background --factory-startup --python-exit-code 1 --python blender/scripts/release_fit.py`. Open the resulting local `.work/release06/Collector.blend` in a separate window. The scene is only the replacement group.
2. Run `python scripts/inspect_release_bore.py` and `python scripts/inspect_collector.py` on the finished GLB. Run `python scripts/check_release_sweep.py` followed by `python scripts/check_release.py`. The latter verifies hashes for four trial assets before saving [fit data](../dist/release-fit.json) and [inspection context](../dist/release-context.json).
3. Create the ignored scratch directory `.work/collector06` for screenshots. Run `npm run build`, `npm test` and `node scripts/test-release.cjs` with Chrome and Playwright available. Browser screenshots go in the ignored local collector work directory. The browser suite checks the new controls and direct links, the earlier throttle modes, E57 pin selection, view switching, and restoration of all 2,825 visible parts in the assembled engine view. Chrome widths do not test physical iOS, Quest, offline or AR use.

## Distribution budget

The uncompressed Site checkout passed the geometry tests but exceeded the 256 MiB expanded archive limit. The build now losslessly compresses both release06.glb and release-context.json. Source files remain available here. The viewer decodes both on demand and creates a downloadable GLB from the same bytes. Local tests compare the original data to the decompressed files. The checkout tests run with only the packed pair, and the browser checks the 9,618,788-byte download. The static directory holds 267,811,057 bytes. Allow for archive overhead and reduce repeated texture data before the next model pack.

Phase 06 remains open. The 8,442-part installed assembly is unchanged. The E18 lead still terminates inside the reference actuator. Confirm the vent connection at the head, clip access, boot and cover attachment, hose deformation, wire slack, actual engine movement and steering return before promotion. The gaps and withdrawal distances describe the preview only.

Next in Phase 06, use WI-25520 and the EGR drawings to reconstruct E18 and audit the actuator, connector and loom interfaces in the installed export. Recheck the vent against the corrected termination. Keep the steering return, coolant hose bead release, crankshaft checklist and Phase 03 watchlist open.
