# Phase 06 · Getting the throttle body clear

> Historical comparison from [3476af4](https://github.com/rebeltechoxford/jesses_subaru_outback_3d/commit/3476af4). The live links now open the [collector bracket and vent revision](phase06-collector.md), which updates the boot, support and hose measurements below.

February 2010 US Outback 3.6R Limited · EZ36D · engineering preview · 21 December 2026

[Boot](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release#engine-timing) · [E57 release](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=plug&pose=end#engine-timing) · [Copper and contacts](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=pins&cut=1#engine-timing) · [Original lower RH obstruction](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=bolts&bolt=3&tool=old#engine-timing) · [Straight lift](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=body&route=straight&pose=end#engine-timing) · [Offset lift](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/?layer=release&inspect=body&pose=end#engine-timing) · [Checks](https://outback-h6-steering-2010.jesselsullivan.chatgpt.site/release-fit.json)

The 36-part throttle access preview adds the intake boot, a hollow resonator, six E57 terminals with removable insulation and a moving latch. Compare both lower bolt obstructions with revised tool access. Straight lifts hit the modeled steering return at 29 mm for the boot and 53 mm for the throttle. Both offset paths reach 180 mm with the hood reference hidden. The installed assembly retains all 8,442 original occurrences.

## What to inspect

Select **Throttle access** in the Phase 06 timing viewer. Each tab resets its motion. Drag a slider either way, tap **End** to jump, or rotate the model to see the underside. The comparison keeps the installed engine and the earlier [coolant study](phase06-preheat.md) separate.

| View | What changes | What stays uncertain |
| --- | --- | --- |
| Boot | Compare straight and offset travel. A red ring locates the first sampled contact even when the overlap is smaller than a pixel. | Band and support release, hose flexibility, collector mount and actual hood opening |
| E57 | The spring tab tips through 8° before the connector lifts 18 mm. | Exact hinge shape, catch travel and harness slack |
| Pins | Select one circuit, then toggle Jackets or Copper. The orange terminal surrounds the gold pin. | Wire gauge, seal compression and contact force |
| Bolts | Switch between the revised casting, the boot in place and the earlier casting. Red geometry is the occupied volume of the tool. | Actual socket, ratchet, hand space, thread engagement and removal order |
| Lift | Compare straight and offset paths after the trial fasteners and hoses are clear. | Actual support height, cooling connections, harness clearance and refit alignment |

This is a geometry comparison. The manual calls for cover removal and battery ground disconnection, with intake removal before the throttle connector and coolant hose work. It specifies a new seal on installation. The viewer suppresses prerequisites to isolate geometry and keeps the seal as a reference. A reversed slider cannot verify refit or sealing.

## Evidence and limits

The US 2010 H6 manual shows [collector, resonator, support and vent in IN-02774](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=101), [two bands, a bracket bolt and the blow-by connection in IN-02760/61](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=106) and [the throttle dependencies in FU-05046/47](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/4.%20Engine%20Section%20%28H6DO%29.pdf#page=18). See the [WI-25519 E57 wiring diagram](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/2010/USDM%20Legacy%20FSM%202010%20%28BM-BR%29/8.%20Wiring%20System%20Section.pdf#page=140), [36D duct catalog for 14457AA540](https://www.subarupartsdeal.com/parts-list/2010-subaru-outback/engine_auxiliaries/air_duct.html) and [16112AA320 photos](https://brillbuy.co.uk/product/subaru-legacy-tribeca-outback-mk4-10-14-36-petrol-throttle--TFBHQkEwMDAwMDAzODIzNDM1NjU). The connector face, wire codes, housing shape and mounting pattern inform the trial. Dimensions, local jacket diameters, material finishes and latch travel remain estimates.

E57 is shown from the harness side with the latch as an orientation reference. The wire numbers oppose the throttle-side mesh indices. The local wires end at a cut plane. The diagram supports the following codes. Color appearance changes with light.

| Harness cavity | Wire | Jacket and stripe | Throttle mesh index |
| --- | --- | --- | --- |
| 1 | BL | Black and blue | 5 |
| 2 | BW | Black and white | 4 |
| 3 | YG | Yellow and green | 3 |
| 4 | Or | Orange | 2 |
| 5 | LY | Blue and yellow | 1 |
| 6 | W | White | 0 |

The previous boot would occupy 247.12 mm³ of the proposed connector. The new bend clears the socket and preserves the meter and throttle endpoints. The air duct has seven modeled ribs. A 7 mm radius probe enters the side resonator after hollowing. The same probe overlapped 4,204.80 mm³ in the earlier solid.

The first moving duct contacted the secondary ABS pipe in 21 of 50 roll samples. Raising two middle stations by 20 and 18 mm removed that collision. A separate test using eleven cylinders and ten overlapping spheres detected 5.74 mm³ inside the seventh rib where the inlet starts to turn. Cutting the bore after all ribs were added cleared the 32 mm radius test path through the bend and bell to just before the butterfly. A 4 mm lateral shift still fouls the boot, bell and throttle body. This test excludes the meter, blow-by branch and butterfly.

## Access checks

- Of 845 static candidates, the only overlap above 0.001 mm³ was 0.002975 mm³ at the reused blow-by hose. Its connection is unresolved. Forty selected interface gaps stayed at or below 0.08501 mm. These are mesh gaps. They cannot predict clamping force or leaks.
- A locked tab moved upward 2 mm intersects the motor housing by 7.94 mm³. Sampling the proposed hinge every 0.25° through 8° gives a minimum 0.05783 mm gap. With the tab retracted, all 18 lift samples clear. The original plate and spindle retain at least 0.13551 mm through 91 angular positions.
- Rotating the proposed C1 clip ears 45° clears the new neck with an 8 mm gauge. Both long 85 mm approaches at the throttle still hit the boot assembly. The rigid coolant hoses each intersect a fitting by about 53.34 mm³ after just 4 mm of motion. Real bead release needs compliant geometry.
- The earlier lower RH motor and lower LH casting obstructed the 7.2 mm radius tool by 2,852.76 and 40.56 mm³ respectively. With local relief, all four clear once the intake is removed. A 9.5 mm radius tool still strikes the lower RH motor by 43.90 mm³. These are envelope radii, unrelated to hex sizing. With the boot installed the smaller gauge is blocked everywhere except lower RH. All four bolt and washer pairs travel 65 mm separately with the prerequisite groups removed. Numbers identify locations only.

### Two withdrawal paths

Displacements are engine coordinates in millimeters. Positive Y is forward. Negative X goes toward vehicle RH. The boot withdraws 20 mm, the throttle 30 mm, before the lift. Straight controls retain the hood reference. Both reach the steering return first. For the alternate comparison, the hood skin is omitted and each path interpolates to (−40, 80, 12) over 80 samples before continuing upward. The resulting 180 mm endpoints clear the local obstacles. No hood hinge motion, unmodeled wiring or physical extraction from the vehicle is implied.

| Trial | First straight hit | Alternate samples | Smallest sampled gap | Gap at alternate endpoint |
| --- | --- | --- | --- | --- |
| Boot and bands | 29 mm | 268 | 0.03998 mm | 59.36 mm |
| Throttle group | 53 mm | 278 | 1.00 mm | 26.82 mm |

## Motion and regression checks

An independent 64 mm air-path gauge caught the seventh rib projecting into the bend. After trimming, the gauge clears and a 4 mm offset still hits. The trial includes 845 static candidates, 40 interfaces, 33 latch angles, four bolt pairs, 91 plate angles and 50 roll poses. Both 3,640-pose coupled sweeps had zero wheel contacts. Local and Sites checkout tests checked 28,144 mapped triangles. Chrome tested the preview at 390, 1024 and 1350 px. The corrected scene opened in a separate visible Blender window while live MCP was unavailable.

The local roll screen fixes the meter band and progressively transfers engine movement through the duct. Across ±3° on two axes the closest fixed object was the airflow meter wiring at 5.26 mm. The hood and return line minima were 37.12 and 12.99 mm. The approximation omits elastomer stress and engine translation.

The independent wheel tests carry the trial rigidly. A single lateral projection gives −50.146 and −59.869 mm because the high cuff extends over the wheel region. The report retains those values. For each steering and suspension sample, the sweep compares the highest point of a spinning wheel cylinder to the lowest outboard intake triangle. All 4,569 outboard faces stay at least 58.27 mm above that bound. The remaining faces stay at least 40.07 mm inboard. Every triangle is included whole in one group. Separate direct triangle checks give minimum distances of 94.36 and 84.75 mm. These checks cover the modeled front wheel interactions, with no assertion about every pair in the car.

## Reproduce

1. With the project Python libraries available, run `python scripts/release_fit.py` then Blender 4.5 in background mode with `--factory-startup --python-exit-code 1 --python blender/scripts/release_fit.py`. Open the generated local `.work/release06/Release.blend` separately. Blender reported shared texture sampler selection on export. The final GLB has one linear mipmapped sampler and all 36 meshes carry normal maps.
2. Run `python scripts/inspect_release_bore.py`, `python scripts/check_release_sweep.py` and `python scripts/check_release.py` in that order. The last check requires matching SHA-256 values for all four study GLBs. Review [fit data](../dist/release-fit.json) and [reference geometry](../dist/release-context.json).
3. Run `npm run build`, `npm test`, `node scripts/test-release.cjs` and `node scripts/test-preheat.cjs` with the project browser setup. The access test checks direct links, blocked states, reverse travel, circuit selection and switching back to 2,825 visible assembled pieces. The test widths emulate layouts in Chrome. Physical phone, headset and offline behavior remain unverified.

Phase 06 remains open. The path assumes released bands, bracket and blow-by hose. Both rigid coolant hoses intersect their beads during withdrawal. Verify hose deformation, wire slack, clip and socket reach, real bracket locations, sealing, return line routing and engine travel before promotion. The preview cannot establish safe service access or real clearances.

Next in Phase 06, reconstruct the collector support and bracket bolt from IN-02774 and IN-02760/61. Open and test the blow-by branch. Check the steering return against installed photos and evaluate compliant hose removal. Keep the crankshaft checklist and Phase 03 watchlist open.
