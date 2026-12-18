# Phase 03 watchlist

Jesse authorized Phase 04 on 18 December 2026. Phase 03 remains open for validation. No physical measurements or final sign-off accompanied the transition.

## Checks to carry into braking work

| Open check | Baseline from the linked model | What would resolve it |
| --- | --- | --- |
| Front tire to side frame | 2.52 mm at full outside lock and +50 mm hub travel | Register the rail, wheel offset, tire envelope, steering stops and loaded travel. Check both sides and both locks. Keep hoses and ABS leads out of the swept envelope. |
| Rear tire to sill | 8.17 mm at +50 mm | Confirm the sill section, liner, stops and tire envelope on both sides. Recheck after adding hose brackets and parking cables. |
| Rear toe change | Per wheel, 2.09° outward at −25 mm and 3.53° inward at +50 mm, zero at rest in the model | Compare a measured toe curve with the modeled curve at matched ride heights. Inspect the two upper seats, lower fork, carrier and lateral link pivots before changing geometry. |
| Joint centers and steering | 30 inferred pivot centers, including a 760 mm rack span assumption and fitted ±75 mm stroke | Measure in one body datum. Register the separate hydraulic rack and actual stops. Confirm rubber and ball joint sections. |
| Wheel and brake fit | Previous static pass cleared 584 faulty pairs. The mechanical joints retain intended contacts. | Check casting offsets, pad stack, guide pins, seals, bearing stack and the true wheel barrel before relying on the model. Track hose end motion, twist, bend radius and connector strain separately. |
| Physical behavior | Discrete geometry only | Check bushing compliance, loaded tire deflection, alignment and actual travel limits. Physical mobile and XR checks are still pending. |

## Regression baseline

Use [linked travel](linked.md) at `59e2209` and the [joint register](../dist/joint-register.csv). The older rigid `#clearance` study is historical. Check the [original pair dispositions](phase03-fits.md) when changing wheel hardware. The recorded baseline is 552 corner poses, 1,296 axle combinations, 66,240 valve and sensor samples and 6,624 spoke samples. Assembly probes covered 1,499 parts in 26 directions each. Rerun the affected checks whenever pivots, moving parts or nearby fixed geometry change. Include new hose and lead meshes in the collision tests before claiming routing clearance. Record the measurement source, model revision, worst pose and remaining uncertainty for each closed item.

The [Phase 04 routing study](abs.md) places a copy of the brake controls in the vehicle. Its 552 poses clear the hose and lead surfaces against the tire and rim barrel, with the front lead closest at 8.06 mm. The neutral panel crossings and pump mounts remain estimated. Check hose clocking, bend radius and wire strain on the actual car. The wheel geometry is unchanged. Include parking cables in the next sweep.
