# Phase 03 watchlist

## Digital model milestone · 18 December 2026

Phase 03 is complete for the estimated digital model under Jesse's Phase 16 deferral. Physical acceptance remains open in the [Phase 16 register](phase16.md). Earlier validation notes below are retained as the historical baseline.

[Refined travel](../dist/phase03-refined.csv) covers 4,190 corner poses. Front hub heights run −25 to +50 mm in 5 mm steps at 129 steering wheel settings in 9° steps. Rear heights run in 2.5 mm steps. There were no new contact pairs in the linked group tests. All 30 pivot records agree with their modeled mates within 0.00042 mm using the rounded coordinates and the recorded 26 mm bore-to-ball offset. This verifies internal consistency only. Minimum tire-to-structure gaps remain 2.5151 mm front and 8.1727 mm rear. Minimum wheel to hose and lead gaps at the front were 13.2408 and 8.0594 mm respectively. Front steering at reference height is calibrated to [PS-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=451).

[FS-2](https://jdmfsm.info/Auto/Japan/Subaru/Legacy_Outback/BM%20BR%20Legacy%20Outback%20%282010-2014%29/2010%20Legacy%20Outback%20BM%20BR%20Service%20Manual%20USDM/6.%20Chassis%20Section.pdf#page=1) gives rear camber of −1° ±45′ and Outback total toe-in of 10′ ±15′. The [alignment study](../dist/rear-alignment.csv) applies each combination of low, nominal and high settings to the rear tire envelope, splitting toe evenly across the axle. In 558 cases the nominal minimum was 7.4275 mm and the tightest tested case was 6.6927 mm. Open `#linked`, choose Rear, select the FS-2 case and press Closest. The original linked model retains its zero reference pose. The tire sensitivity overlay keeps the hub path fixed and excludes rim hardware. Its heading includes the estimated linkage change.

Run `scripts/refined_travel.py` separately with LH and RH, then merge. Run `scripts/rear_alignment.py` and rebuild the viewer. Repeat the baseline rotation and brake sweeps after changes.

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
