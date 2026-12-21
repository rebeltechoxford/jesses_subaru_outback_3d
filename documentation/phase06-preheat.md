# Throttle body coolant hoses and clamp access

Phase 06 comparison · February 2010 US Subaru Outback 3.6R Limited · 21 December 2026

[Coolant hoses](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=preheat#engine-timing) · [Bore probe](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=preheat&preheat=core#engine-timing) · [Hose clearance](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=preheat&preheat=gap#engine-timing) · [Original vapor line](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=preheat&preheat=oldC#engine-timing) · [Resonator access](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=preheat&preheat=clips&clip=A1#engine-timing) · [Boot access](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=preheat&preheat=clips&clip=C1#engine-timing) · [Audit](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/preheat-fit.json)

The new comparison connects two throttle hoses to hollow takeoffs in copies of the heater supply and return pipes. A continuous probe now crosses both takeoffs, hoses and the throttle. Four spring bands have selectable 8 and 85 mm gauges. Both throttle-side approaches are obstructed at 85 mm with the intake boot assembly present. All four clear when it is hidden. Red overlays show the shared volumes.

## How to inspect it

- Tap **Fit** twice to widen the view from the throttle to the return pipe and its two mounts.
- **Short** isolates the proposed 99078AA280 leg. **Long** shows the molded 21204AB130 leg. The black rubber uses a diagonal fabric imprint mapped along the bends.
- **Bore** shows a continuous geometric probe from one parent pipe through the throttle to the other pipe. The path ends at the two junctions. Direction and pressure are unknown.
- Tap **Gap** three times to inspect the closest pair on the revised assembly, the original purge valve and the original vapor hose. Red shows the common volume of the solids. The two original conflicts rule out dropping the hoses into the existing engine unchanged.
- **Clips** selects A1 and C1 at the throttle and A2 and C2 at their respective pipe ends. Toggle the intake boot assembly and switch between the short jaw check and the longer approach. The orange shape is an assumed tool envelope. Red marks its overlap with installed parts.

## What the drawings establish

The 2010 US H6 drawings show [the two throttle hoses and boot dependency in FU-05046 and FU-05047](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=18), [the heater pipe branch in CO-02609](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=248) and [the smaller upright takeoff on item 9 in CO-02659](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=247). Compare [A036001216 and molded 21204AB130 photos](https://e-subaru.pl/en/36l-ez36d/14503-21204ab130-throttle-body-coolant-return-hose-subaru-legacy-outback-tribeca-36l-h6-ez36d-2120486755787.html), [14165AA090 return pipe photos](https://www.subarupartsdeal.com/parts/subaru-pipe-assembly-water-return~14165aa090.html), the [36D water pump catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/water_pump.html) and [water pipe catalog](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_main/water_pipe.html). These references support the separate branches and four clamp locations. Neither throttle port assignment has been measured.

A036001216 identifies the shorter 8AA28 leg on 14070 and routes 21204 toward Fig. 035. The small upright alongside the upper return bracket in CO-02659 and the separate narrow tube on the loose return pipe support a second takeoff on 14165. The previous return and supply meshes had continuous walls at both proposed junctions. The two larger heater connections remain separate from the small circuit. Label B in CO-02609 points toward the cabin heater.

FU-05047 shows both hose connections after boot removal. The [loose 16112AA320 throttle photos](https://brillbuy.co.uk/product/subaru-legacy-tribeca-outback-mk4-10-14-36-petrol-throttle--TFBHQkEwMDAwMDAzODIzNDM1NjU) show dissimilar fittings. The trial pairs the shorter hose to the straight fitting and the longer hose to the elbow. Verify the assignments on the car, including which way the molded bends face. The 092313102 clip listing and 21204AB130 photos guide the forked band shape. The modeled width, diameter, tongue geometry and clocking are estimates.

## Checks on the exported meshes

Checked 267 surrounding and 404 comparison pairs, eight new seats and eight retained interfaces. The trial route clears the revised purge hose by 1.41 mm. Roll checks gave 2.24 mm to the cabin heater hose and 2.42 mm in a separate fixed E4 wire test. Both 3,640-pose steering and suspension sweeps passed. All 91,596 mapped triangles passed UV checks. Local and Sites checkout tests passed. Chrome checked at 390, 1024 and 1350 px. Blender opened a separate visible scene without the unavailable live MCP connection.

| Measurement | Result |
| --- | --- |
| Stock conflicts | Short hose into the original purge control valve by 18.41 mm³. Long hose into the original downstream vapor hose by 51.42 mm³. |
| Comparison scope | 8 new or revised solids plus the [25-piece throttle](phase06-throttle.md) and [22-piece purge comparison](phase06-purge.md). Maximum residual 0.000871 mm³ at the existing return pipe rear saddle. Reporting threshold 0.001 mm³. |
| A and C hose centerlines | 84.875 and 302.283 mm. Estimated minimum bend radii 11.137 and 13.146 mm. These are fitted model paths. The real loose hose length and allowed bend radius are unknown. |
| Retained interfaces | The two support saddles, jumper, beads, gallery and two cabin hoses retain the original gaps within 0.001 mm. The largest modeled new seat separation is 0.043 mm. Actual band tension and seal compression are unknown. |
| Independent section test | 48 rays around each of 204 bend sections. All 9,792 rays crossed one inner and one outer wall. Minimum sampled rubber wall was 2.300 mm between lands and 1.674 mm over the four beads. All four sampled band profiles have positive nominal gaps where material is present. |
| Bore and negative controls | Radius 1.75 mm. Zero measured common volume along the fitted circuit. The original supply and return walls block 18.10 and 12.38 mm³. A 4 mm vertical offset hits 987.04 mm³ of rubber. |
| Engine motion | Two axes from −3° through +3° at 0.25° increments. Local motion uses the branch regions, hoses and clips against 163 nearby entries. EGR, boot, throttle, purge valve and E4 follow the engine. A separate control holds E4 fixed. The rest of the parent pipes retain their earlier installed audits. |
| Coupled wheel checks | 3,640 positions per axis with the replacement throttle, purge and both complete parent pipes. Closest engine-to-wheel gaps are 94.355 mm about the crank and 84.7503 mm about the mounts. |

The first routing trial put the long hose through the heater supply. A lower bend then crossed the cabin heater hose in roll. The revised path moves the rear turn outboard to clear both that hose and the E4 branch. The 1.408 mm static minimum is between the short hose and the candidate manifold purge hose. This is a cold, rigid estimate.

### Access results

| Clip | 8 mm stem | 85 mm stem | With boot assembly hidden |
| --- | --- | --- | --- |
| A1 straight throttle | Clear | Resonator | Clear at both lengths |
| A2 supply takeoff | Clear | Clear | Clear at both lengths |
| C1 angled throttle | Boot and clamp | Boot and clamp | Clear at both lengths |
| C2 return takeoff | Clear | Clear | Clear at both lengths |

The gauges share a 7.1 × 11 mm stem section and two short jaw tips. The lengths describe the straight stem behind the jaws. No handle sweep, finger clearance or clamp opening force is implied. The C1 interference remains with the short gauge. A1 only obstructs the longer approach. A boot-off result assumes the boot, its clamp and resonator have already cleared the engine.

## Reproduce

1. With the project geometry dependencies and installed system exports available, run `python scripts/preheat_loop.py`, then Blender 4.5 in background mode with `--factory-startup --python-exit-code 1 --python blender/scripts/preheat_loop.py`. The separate authoring scene stays in `.work/loop06/Preheat.blend`.
2. Run `python scripts/check_loop_sweep.py` followed by `python scripts/check_loop.py` and `python scripts/inspect_loop_sections.py`. The [fit report](../dist/preheat-fit.json) records the three GLB hashes. Rebuild the report if any change.
3. Run `npm run build`, `npm test`, then the preheat, purge, throttle and timing browser suites under `scripts/test-*.cjs` with Chrome and the project Playwright setup. Use JOURNAL_SHOTS for scratch timing screenshots. Closing the comparison restores the 2,825 visible pieces in Engine · assembled.
4. The viewer loads three trial GLBs and the inspection context on demand. Reopen online if any comparison asset is missing. No offline or headset validation is claimed for this study.

Phase 06 remains open. The proposed hoses still overlap the original purge valve and vapor line. The 8,442-part installed model remains unchanged. Confirm nipple pairing, pipe shapes and supports, hose lengths, clamp orientation, tool reach and actual engine travel. No flow, seal, heat, hose strain or repair approval follows from the fit checks. Keep these trials separate from installed geometry.

Next in Phase 06, check the intake boot, resonator and connector removal prerequisites against FU-05046 and FU-05047. Test the four throttle bolt approaches and removal path with hoses released. Keep the downstream purge routing, crankshaft acceptance checklist and Phase 03 watchlist open.
